"""Measure whether keeping the old spelling changes where a replacement goes."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.descriptions.checks.ledger import Answer, read_pages
from ai.training.descriptions.checks.move.competition import (
    MODES,
    UNCHANGED,
    Edit,
    delivery,
)
from ai.training.descriptions.checks.move.score import (
    BASES,
    methods,
    questions,
    unpack,
)
from ai.training.descriptions.checks.requests import location, verify
from ai.training.descriptions.checks.score import publish
from ai.training.descriptions.write.breadth.selection import methods as selected

if TYPE_CHECKING:
    from collections.abc import Iterator, Sequence
    from pathlib import Path

    from ai.training.descriptions.checks.ledger import Page
    from ai.training.descriptions.checks.move.probes import Question
    from ai.training.descriptions.checks.move.score import Results
    from ai.training.descriptions.checks.score import Row


PAIRS = (
    ("qz", "wz"),
    ("qr", "wr"),
    ("qx", "wx"),
    ("qr", "qx"),
    ("wr", "wx"),
    ("zr", "zx"),
    ("xq", "qx"),
    ("xw", "wx"),
    ("xz", "zx"),
)


class Event(NamedTuple):
    """Keep the intended and previous occupants in separate columns."""

    at: bool
    exact: bool
    anywhere: bool
    old_at: bool
    old_exact: bool
    other_at: bool
    finished: bool


def observe(case: Edit, p: Page, key: str, reply: Answer) -> Event:
    """Change one word of the intended answer, preserving all other positions."""
    y, z = case.occupants(p.paragraph, key)
    j = case.q.j
    x = p.label[j]
    if p.paragraph[case.q.x] != x:
        raise ValueError("Lost original position")
    target = (*p.label[:j], y, *p.label[j + 1 :])
    at = reply.words[j] if j < len(reply.words) else ""
    return Event(
        at == y,
        reply.matches(target),
        y in reply.words,
        at == x,
        reply.matches(p.label),
        at == z,
        reply.state == "end",
    )


def cases(folder: Path, split: str, initial: Sequence[Question]) -> list[Edit]:
    """Recover the identical factored roster without any success-dependent filters."""
    source = folder / f"{split}.questions.tsv"
    verify(folder / f"{split}.inputs.sha256", folder / f"{split}.inputs.tsv", source)
    keep = {q.article: q for q in initial}
    out = []
    with source.open(encoding="ascii") as stream:
        for line in stream:
            i, r, w = line.split()
            out.append(Edit(keep.pop(int(i)), r, w))
    return out


def answers(
    path: Path, original: Path, initial: Sequence[Question], sample: Sequence[Edit]
) -> list[Results]:
    """Recheck four duplicate requests from the earlier independent batch."""
    old = {
        q.article: v for q, v in zip(initial, unpack(original, initial), strict=True)
    }
    out: list[Results] = [{} for _ in sample]
    with path.open(encoding="utf-8") as stream:
        for n, ((i, key), line) in enumerate(
            zip(delivery(sample), stream, strict=True)
        ):
            response = Answer.parse(line, n, 0)
            if key in UNCHANGED:
                expected = old[sample[i].q.article][UNCHANGED[key]]
                if response != expected:
                    raise ValueError(("Earlier decision changed", i, key, path))
            out[i][key] = response
    if any(set(v) != set(MODES) for v in out):
        raise ValueError("Missing comparison")
    return out


def assignments(
    base: Path, split: str, initial: Sequence[Question], sample: Sequence[Edit]
) -> dict[str, list[Results]]:
    """Verify both original and supplementary checksums for all tested rules."""
    out = {}
    for folder, names in (
        ("answers", {k: k for k in BASES}),
        ("breadth", selected("blank")),
    ):
        a, b = base / folder, base / "competition" / folder
        originals = methods(a, split)
        if originals != methods(b, split):
            raise ValueError("Different methods across batches")
        for label, rule in names.items():
            name = f"{split}.{rule}.blank.tsv"
            if name not in originals:
                raise ValueError("Unsealed method")
            out[label] = answers(b / name, a / name, initial, sample)
    return out


def measures(
    values: dict[str, Event],
) -> Iterator[tuple[str, str, Counter[str]]]:
    """Report wins and losses for each declared within-page comparison."""
    for a, b in PAIRS:
        for k in ("at", "exact", "old_at", "old_exact"):
            x, y = getattr(values[a], k), getattr(values[b], k)
            event = Counter(
                n=1,
                a=x,
                b=y,
                both=x and y,
                only_a=x and not y,
                only_b=y and not x,
            )
            yield f"{a}-{b}", k, event


def summarize(
    pages: Sequence[Page],
    sample: Sequence[Edit],
    proposals: dict[str, list[Results]],
    base: Path,
    split: str,
) -> None:
    """Hold the initial success screen constant across writers."""
    positions: list[Row] = []
    pairs: list[Row] = []
    common = {
        i
        for i, item in enumerate(sample)
        if all(
            proposals[m][i]["xz"].matches(pages[item.q.article].label) for m in BASES
        )
    }
    for name, records in proposals.items():
        slots: dict[tuple[str, str], Counter[str]] = defaultdict(Counter)
        results: dict[tuple[str, str, str], Counter[str]] = defaultdict(Counter)
        for i, (item, article) in enumerate(zip(sample, records, strict=True)):
            p = pages[item.q.article]
            stats = {k: observe(item, p, k, article[k]) for k in MODES}
            for group in ("all", "common") if i in common else ("all",):
                for k, event in stats.items():
                    s = slots[(group, k)]
                    s["n"] += 1
                    s.update(event._asdict())
                for mode, score, t in measures(stats):
                    results[(group, mode, score)].update(t)
        for (group, k), n in sorted(slots.items()):
            positions.append({"writer": name, "group": group, "mode": k, **n})
        for (group, key, score), n in sorted(results.items()):
            if n["a"] != n["only_a"] + n["both"] or n["b"] != n["only_b"] + n["both"]:
                raise ValueError("Inconsistent paired changes")
            pairs.append(
                {"writer": name, "group": group, "pair": key, "measure": score, **n}
            )
    publish(base / f"{split}.positions.tsv", positions)
    publish(base / f"{split}.paired.tsv", pairs)
    print(
        len(sample),
        "matched cases,",
        len(common),
        "common initial successes,",
        len(proposals),
        "methods and",
        len(sample) * len(proposals) * len(UNCHANGED),
        "rechecked answers",
    )


def run(split: str, *, pilot: bool) -> None:
    """Require one version of the original and edited answers."""
    base = location(split, pilot=pilot) / "move"
    folder = base / "competition"
    key = base / f"{split}.questions.tsv"
    verify(base / f"{split}.inputs.sha256", base / f"{split}.inputs.tsv", key)
    initial = questions(key)
    sample = cases(folder, split, initial)
    responses = assignments(base, split, initial, sample)
    summarize(list(read_pages(split, pilot=pilot)), sample, responses, folder, split)


if __name__ == "__main__":
    cmd = argparse.ArgumentParser(description=__doc__)
    cmd.add_argument("split", choices=("dev", "test"))
    cmd.add_argument("--pilot", action="store_true")
    args = cmd.parse_args()
    run(args.split, pilot=args.pilot)
