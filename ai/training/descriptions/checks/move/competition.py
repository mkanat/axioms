"""Cross the familiarity of a new occupant with the presence of its predecessor."""

from __future__ import annotations

import argparse
from array import array
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, NamedTuple

from ai.training.descriptions.checks.exposure import Seen
from ai.training.descriptions.checks.ledger import read_pages
from ai.training.descriptions.checks.move.probes import order
from ai.training.descriptions.checks.move.score import questions
from ai.training.descriptions.checks.panels import frequency
from ai.training.descriptions.checks.requests import (
    Request,
    file_digest,
    location,
    verify,
)

if TYPE_CHECKING:
    from collections.abc import Sequence

    from ai.training.descriptions.checks.exposure import Index, Words
    from ai.training.descriptions.checks.ledger import Page
    from ai.training.descriptions.checks.move.probes import Question


MODES = ("xz", "xq", "xw", "qz", "qr", "qx", "wz", "wr", "wx", "zr", "zx")
UNCHANGED = {"xz": "original", "xq": "other_one", "qz": "one", "zx": "swap"}

type Group = tuple[int, int, str]
type Pool = dict[Group, array[int]]


class Edit(NamedTuple):
    """R is matched to X and W to Z."""

    q: Question
    r: str
    w: str

    def occupants(self, source: Words, mode: str) -> tuple[str, str]:
        """Keep X and Z as names of their original, distinct spellings."""
        words = {
            "x": source[self.q.x],
            "z": source[self.q.z],
            "q": self.q.joined,
            "r": self.r,
            "w": self.w,
        }
        if mode not in MODES or len(set(words.values())) != len(words):
            raise ValueError("Ambiguous competition")
        return words[mode[0]], words[mode[1]]

    def prompt(self, source: Words, mode: str) -> Words:
        """Make changes only at two original positions."""
        out = list(source)
        out[self.q.x], out[self.q.z] = self.occupants(source, mode)
        return tuple(out)


def group(word: str, n: int, labels: int) -> Group:
    """Keep the same width, twofold prose interval and label frequency range."""
    if n < 1 or not word.isascii() or not word.isalpha():
        raise ValueError("An ordinary single ASCII word must occur in training prose")
    return len(word), n.bit_length(), frequency(labels)


def spelling(index: Index, i: int) -> bytes:
    """Recover one known spelling without constructing a second vocabulary."""
    return index.spellings[index.offsets[i] : index.offsets[i + 1] - 1]


def uses(index: Index, i: int) -> int:
    """Count every occurrence of the requested word."""
    return index.counts[i + 1] - index.counts[i]


def matching(index: Index, labels: dict[bytes, int], needed: set[Group]) -> Pool:
    """Load only IDs in the requested strata, preserving source order."""
    pool = {k: array("I") for k in needed}
    widths = {(a, b) for a, b, _ in needed}
    for i in range(1, len(index.counts) - 1):
        width = index.offsets[i + 1] - index.offsets[i] - 1
        if width < 8:
            continue
        pair = width, uses(index, i).bit_length()
        if pair not in widths:
            continue
        word = spelling(index, i)
        if word.isalpha():
            site = (*pair, frequency(labels.get(word, 0)))
            if site in pool:
                pool[site].append(i)
    return pool


def pick(
    index: Index,
    ids: Sequence[int],
    article: int,
    site: str,
    forbidden: set[str],
) -> str | None:
    """Draw at a fixed content-independent offset and reject words already visible."""
    if not ids:
        return None
    k = int.from_bytes(order("decoy", site, article))
    for j in range(len(ids)):
        text = spelling(index, ids[(k + j) % len(ids)]).decode("ascii")
        if text not in forbidden:
            return text
    return None


def plan(
    pages: Sequence[Page], initial: Sequence[Question], seen: Seen
) -> tuple[int, list[Edit]]:
    """Choose independent decoys based only on matched training frequencies."""
    short = seen.description
    labels = {
        spelling(short, i): uses(short, i) for i in range(1, len(short.counts) - 1)
    }
    wanted: set[Group] = set()
    eligible = []
    for q in initial:
        page = pages[q.article]
        x, z = page.paragraph[q.x], page.paragraph[q.z]
        if not (q.frequency_x and q.frequency_z and x.isascii() and z.isascii()):
            continue
        a = group(x, q.frequency_x, labels.get(x.encode(), 0))
        b = group(z, q.frequency_z, labels.get(z.encode(), 0))
        wanted.update((a, b))
        eligible.append((q, page, a, b))
    pools = matching(seen.prose, labels, wanted)
    chosen = []
    for q, page, a, b in eligible:
        blocked = set(page.paragraph) | set(page.label) | {q.joined, q.left, q.right}
        r = pick(seen.prose, pools[a], q.article, "R", blocked)
        if r is None:
            continue
        w = pick(seen.prose, pools[b], q.article, "W", blocked | {r})
        if w is None:
            continue
        for value, expected in ((r, a), (w, b)):
            count = uses(seen.prose, seen.prose.identify(value))
            if group(value, count, labels.get(value.encode(), 0)) != expected:
                raise ValueError("Wrong frequency match")
        chosen.append(Edit(q, r, w))
    return len(eligible), chosen


def delivery(items: Sequence[Edit]) -> list[tuple[int, str]]:
    """Hide the correspondence between alternative subjects of the same passage."""
    return sorted(
        ((i, key) for i in range(len(items)) for key in MODES),
        key=lambda t: order("competition", items[t[0]].q.article, t[1]),
    )


def save(
    folder: Path, split: str, pages: Sequence[Page], items: Sequence[Edit]
) -> None:
    """Seal the two separate ledgers, one for the reader and one for scoring."""
    folder.mkdir(parents=True, exist_ok=True)
    inputs = folder / f"{split}.inputs.tsv"
    keys = folder / f"{split}.questions.tsv"
    with TemporaryDirectory(dir=folder) as tmp:
        temp = Path(tmp)
        with (temp / "inputs").open("w", encoding="utf-8") as stream:
            for j, (i, mode) in enumerate(delivery(items)):
                case = items[i]
                sentence = case.prompt(pages[case.q.article].paragraph, mode)
                stream.write(Request(j, " ".join(sentence), ()).line())
        with (temp / "keys").open("w", encoding="ascii") as f:
            for case in items:
                print(case.q.article, case.r, case.w, sep="\t", file=f)
        (temp / "inputs").replace(inputs)
        (temp / "keys").replace(keys)
    inputs.with_suffix(".sha256").write_text(
        "".join(f"{file_digest(path)}  {path}\n" for path in (inputs, keys)),
        encoding="utf-8",
    )


def run(split: str, *, pilot: bool) -> None:
    """Prepare a comparison on the initial set of articles with available controls."""
    base = location(split, pilot=pilot) / "move"
    keys = base / f"{split}.questions.tsv"
    verify(base / f"{split}.inputs.sha256", base / f"{split}.inputs.tsv", keys)
    pages = list(read_pages(split, pilot=pilot))
    initial = questions(keys)
    n, chosen = plan(pages, initial, Seen(pilot=pilot))
    save(base / "competition", split, pages, chosen)
    print(
        len(initial),
        "original,",
        n,
        "eligible,",
        len(chosen),
        "matched,",
        len({x.r for x in chosen}),
        "different R,",
        len({x.w for x in chosen}),
        "different W",
    )


if __name__ == "__main__":
    cmd = argparse.ArgumentParser(description=__doc__)
    cmd.add_argument("split", choices=("dev", "test"))
    cmd.add_argument("--pilot", action="store_true")
    args = cmd.parse_args()
    run(args.split, pilot=args.pilot)
