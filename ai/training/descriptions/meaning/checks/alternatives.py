"""Compare lexical evidence for equal-threshold elections on fixed questions."""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

from ai.training.descriptions.meaning.checks import variants
from ai.training.descriptions.meaning.checks.comparisons import ROOT, strict, words
from ai.training.descriptions.meaning.checks.report import Evaluation
from ai.training.descriptions.meaning.checks.sample import table, verify
from ai.training.descriptions.meaning.checks.witness import read_marks

if TYPE_CHECKING:
    from collections.abc import Iterator, Mapping, Sequence

    from ai.training.descriptions.meaning.checks.comparisons import Pair
    from ai.training.descriptions.meaning.checks.variants import Ballots
    from ai.training.descriptions.meaning.checks.witness import Marks


class Limits(NamedTuple):
    """Availability before requiring strict spelling or differing answers."""

    common: int
    unchanged: int
    first_only: int
    other_only: int
    added_marks: int
    lost_marks: int


def contrasts() -> Iterator[tuple[str, str]]:
    """Compare the main rule with the other rules and its own first pass."""
    for stage in ("p1", "p3"):
        for rule in variants.RULES[1:]:
            yield stage + ".fraction", stage + "." + rule
    yield "p3.fraction", "p1.fraction"


def summary(
    ballots: Ballots, labels: Mapping[Pair, Marks]
) -> Iterator[tuple[str, ...]]:
    """Count raw and strictly spelled pairs even when no rival was supplied."""
    for name in variants.NAMES:
        items = ballots[name]
        for group, use in (
            ("all", items),
            ("strict", [k for k in items if strict(*k)]),
        ):
            count = sum(labels[k].witness for k in use)
            covered = sum(labels[k].headed for k in use)
            synonym = sum(labels[k].synonym for k in use)
            yield name, group, str(len(use)), str(count), str(covered), str(synonym)


def compare(
    first: Sequence[Pair],
    other: Sequence[Pair],
    role: str,
    labels: Mapping[Pair, Marks],
) -> tuple[Limits, dict[str, Evaluation]]:
    """Fix the input and requested width, even for new words."""
    a = variants.keyed(first, role)
    b = variants.keyed(other, role)
    overlap = a.keys() & b.keys()
    changed = [k for k in overlap if a[k] != b[k]]
    stats = Limits(
        len(overlap),
        len(overlap) - len(changed),
        len(a) - len(overlap),
        len(b) - len(overlap),
        sum(labels[a[k]].witness for k in a.keys() - b.keys()),
        sum(labels[b[k]].witness for k in b.keys() - a.keys()),
    )
    totals = {s: Evaluation() for s in ("changed", "strict", "disjoint_heads")}
    position = 1 if role == "X" else 0
    for k in changed:
        left, right = a[k], b[k]
        p, q = labels[left], labels[right]
        both = strict(*left) and strict(*right)
        covered = (
            both
            and p.headed
            and q.headed
            and words(left[position]).isdisjoint(words(right[position]))
        )
        for s, ok in (("changed", True), ("strict", both), ("disjoint_heads", covered)):
            if ok:
                totals[s] = totals[s].add(1, p.witness, q.witness)
    return stats, totals


def score(root: Path) -> None:
    """Check comparison arithmetic by restoring shared winners and all omissions."""
    verify(root)
    ballots = variants.load(root / "variants.tsv")
    labels = read_marks(root)
    table(
        root / "methods.tsv",
        "name set pairs witness both_heads synonym",
        summary(ballots, labels),
    )
    paired = []
    coverage = []
    for first, other in contrasts():
        a, b = ballots[first], ballots[other]
        gap = sum(labels[k].witness for k in a) - sum(labels[k].witness for k in b)
        for role in ("X", "Y"):
            s, results = compare(a, b, role, labels)
            coverage.append((first, other, role, *map(str, s)))
            all_changed = results["changed"]
            if (
                gap
                != all_changed.elected
                - all_changed.rival
                + s.added_marks
                - s.lost_marks
            ):
                raise ValueError("Unbalanced response totals")
            paired.extend(
                (first, other, role, key, *map(str, row))
                for key, row in results.items()
            )
    table(
        root / "disagreements.tsv",
        " ".join(("first", "other", "held", "set", *Evaluation._fields)),
        paired,
    )
    table(
        root / "overlap.tsv",
        " ".join(("first", "other", "held", *Limits._fields)),
        coverage,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    score(parser.parse_args().root)
