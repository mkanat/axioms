"""Mask entire continuations for a paired, unmarked reading of the same openings."""

from __future__ import annotations

import argparse
from collections import defaultdict
from itertools import groupby
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

from ai.training.recurrence.ledger import SOURCE
from ai.training.recurrence.reading.deal import Display, assign, phrase, render
from ai.training.recurrence.reading.panel import digest
from ai.training.recurrence.reading.ratings import Judgment
from ai.training.recurrence.reopen.chain import OUT
from ai.training.recurrence.reopen.verify import BUDGET, panels, trails, visible_vocab

if TYPE_CHECKING:
    from ai.training.recurrence.ledger import Seq

HERE = Path(__file__).parent
WORK = OUT / "reading"
RULES = HERE.parents[1] / "reading" / "fit.md"
METHODS = ("Whole", "Prefer", "Near", "Author")
N = 256
READERS = 32


class Sample(NamedTuple):
    """Keep one opening per page. A missing display is an abstention."""

    group: str
    long: bool
    displays: tuple[Display | None, ...]


def enough(words: Seq) -> bool:
    """Test for twelve real tokens before any End."""
    return len(words) >= 12 and 0 not in words[:12]


def pick(split: str) -> dict[int, tuple[str, Seq, tuple[Seq, ...]]]:
    """Choose pages by a fresh hash, using only generated text for the changed panel."""
    labels = panels(split)
    ids = (SOURCE / f"{split}.ids").read_text(encoding="ascii").splitlines()
    options: dict[str, list[tuple[int, Seq, tuple[Seq, ...]]]] = defaultdict(list)
    for row, batch in groupby(trails(split), key=lambda t: t.row):
        writers = [t for t in batch if t.arm in {0, 1, 5}]
        visible = writers[0].steps[0].visible
        if len(writers) != 3 or any(t.steps[0].visible != visible for t in writers):
            raise ValueError("Different openings")
        if labels[row] == "broad":
            words = tuple(t.written if t.steps[-1].reply else () for t in writers)
            options["broad"].append((row, visible, words))
        else:
            words = tuple(t.written[:12] for t in writers)
            if all(map(enough, words)) and len(set(words)) > 1:
                options["changed"].append((row, visible, words))
    selected = {}
    for group, choices in options.items():
        print(group, len(choices), "available")
        choices.sort(key=lambda p, g=group: digest(f"long/{g}/{ids[p[0]]}"))
        for r, p, words in choices[:N]:
            selected[r] = group, p, words
    if len(selected) != N * 2:
        raise ValueError("Insufficient distinct pages")
    return selected


def sample(split: str) -> list[Sample]:
    """Attach the reference after selection and give End the same spelling in all arms."""
    selected = pick(split)
    v = visible_vocab(split)
    result = []
    with (SOURCE / f"{split}.txt").open(encoding="utf-8") as source:
        for row, text in enumerate(source):
            if row not in selected:
                continue
            group, p, generated = selected[row]
            line = tuple(v.encode(text))
            if line[: len(p)] != p:
                raise ValueError("Mismatched prompt")
            limit = BUDGET if group == "broad" else 12
            replies = (*generated, (*line[len(p) :], 0)[:limit])
            opening = phrase(v.words, p)
            views = tuple(
                Display(opening, phrase(v.words, a)) if a else None for a in replies
            )
            result.append(Sample(group, all(map(enough, replies)), views))
    return result


def deal(rows: list[Sample]) -> dict[str, list[Display]]:
    """Give each distinct display two readings in separate sessions."""
    displays = {d for t in rows for d in t.displays if d}
    return assign(displays, "u", READERS) | assign(displays, "v", READERS)


def prepare(rows: list[Sample]) -> None:
    """Make anonymous sheets, one per fresh reader."""
    packets = deal(rows)
    WORK.mkdir(exist_ok=True, parents=True)
    (WORK / "rules.md").write_bytes(RULES.read_bytes())
    for name, displays in packets.items():
        (WORK / f"{name}.tsv").write_text(render(displays), encoding="utf-8")
    sizes = list(map(len, packets.values()))
    print(
        len(sizes),
        "sheets",
        min(sizes),
        max(sizes),
        "items per sheet",
        sum(sizes),
        "readings",
    )


def collect(rows: list[Sample]) -> str:
    """Join each original packet, graded by a separate reader, to display IDs."""
    if (WORK / "rules.md").read_bytes() != RULES.read_bytes():
        raise ValueError("Rubric changed")
    lines = []
    for name, displays in deal(rows).items():
        if (WORK / f"{name}.tsv").read_text(encoding="utf-8") != render(displays):
            raise ValueError("Sheet changed")
        votes = (WORK / f"{name}.votes").read_text(encoding="ascii").splitlines()
        for d, s in zip(displays, votes, strict=True):
            n, grade = s.split("\t")
            lines.append(f"{name}\t{n}\t{d.key()}\t{grade}\n")
    return "".join(lines)


def replay(rows: list[Sample], ledger: str) -> dict[Display, Judgment]:
    """Recover assignments, checking each order, digest and response."""
    lines = iter(ledger.splitlines())
    results: dict[Display, Judgment] = {}
    first: dict[Display, tuple[str, str]] = {}
    for name, displays in deal(rows).items():
        for i, d in enumerate(displays, 1):
            packet, n, key, g = next(lines, "").split("\t")
            if (packet, n, key) != (name, f"{i:03}", d.key()) or g not in {
                "A",
                "M",
                "B",
                "X",
            }:
                raise ValueError(f"Incorrect assignment at {name} {i}")
            if name.startswith("u"):
                first[d] = (name, g)
            else:
                a, previous = first.pop(d)
                results[d] = Judgment((a, name), previous + g)
    if first or next(lines, None):
        raise ValueError("Unpaired or unused judgments")
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["prepare", "collect"])
    args = parser.parse_args()
    data = sample("test")
    if args.action == "prepare":
        prepare(data)
    else:
        text = collect(data)
        replay(data, text)
        with (HERE / "ratings.tsv").open("x", encoding="ascii") as f:
            f.write(text)
