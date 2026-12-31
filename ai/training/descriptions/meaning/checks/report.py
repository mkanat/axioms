"""Compare independent lexical evidence on a proposal and its fixed alternatives."""

from __future__ import annotations

import argparse
from collections import Counter
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

from ai.training.descriptions.meaning.checks.comparisons import ROOT, edges, strict
from ai.training.descriptions.meaning.checks.ratings import Judgment, judge
from ai.training.descriptions.meaning.checks.sample import rows, table, verify
from ai.training.descriptions.meaning.checks.witness import Marks, read_marks

if TYPE_CHECKING:
    from collections.abc import Iterator, Mapping, Sequence

    from ai.training.descriptions.meaning.checks.comparisons import Edge, Pair
    from ai.training.descriptions.meaning.checks.sample import Match


class Evaluation(NamedTuple):
    """Keep group and expression denominators separate."""

    groups: int = 0
    pairs: int = 0
    elected: int = 0
    rival: int = 0
    gains: int = 0
    losses: int = 0
    same: int = 0

    def add(self, n: int, a: int, b: int) -> Evaluation:
        """Update one matched group of one or two proposed expressions."""
        if not (0 <= a <= n and 0 <= b <= n):
            raise ValueError("Missing or out-of-range label")
        return Evaluation(
            self.groups + 1,
            self.pairs + n,
            self.elected + a,
            self.rival + b,
            self.gains + int(a > b),
            self.losses + int(a < b),
            self.same + int(a == b),
        )


def describe(
    chosen: Sequence[Edge], labels: Mapping[Pair, Marks]
) -> Iterator[tuple[str, ...]]:
    """Count raw lexical witnesses even for proposals with no available rival."""
    count: Counter[tuple[str, int]] = Counter()
    tally: Counter[tuple[str, int, str]] = Counter()
    for a in chosen:
        for part in (
            "all",
            "strict" if strict(*a.key) else "similar_or_short",
            "multi" if " " in a.x + a.y else "single",
        ):
            for n in (0, a.step):
                count[(part, n)] += 1
                for field, mark in zip(Marks._fields, labels[a.key], strict=True):
                    tally[(part, n, field)] += mark
    for (key, step), n in sorted(count.items()):
        yield (
            key,
            str(step),
            str(n),
            *(str(tally[(key, step, k)]) for k in Marks._fields),
        )


def subsets(
    m: Match, inventory: Mapping[Pair, Edge], labels: Mapping[Pair, Marks]
) -> Iterator[str]:
    """Partition by the discovery information and external coverage."""
    trial = m.test
    a, b = trial.first, trial.second
    yield "all"
    if m.read:
        yield "reading"
    if m.separate:
        yield "disjoint"
    if trial.apart:
        yield "strict"
    else:
        yield "similar_or_short"
    if not m.separate:
        return
    yield "disjoint_multi" if " " in a.x + a.y else "disjoint_single"
    complete = (*trial.pairs(proposed=True), *trial.pairs(proposed=False))
    if all(labels[p].headed for p in complete):
        yield "disjoint_heads"
    if all(labels[p].headed_exact for p in complete):
        yield "disjoint_exact_heads"
    if trial.role == "cross":
        present = sum(p in inventory for p in trial.pairs(proposed=False))
        yield f"disjoint_seen_{present}"
    else:
        yield from matched_panels(a, b)


def matched_panels(a: Edge, b: Edge) -> Iterator[str]:
    """Report exact joint opportunities separately from aligned witnesses."""
    yield "disjoint_rival_ge" if b.pages >= a.pages else "disjoint_rival_lt"
    if a.pages == b.pages:
        yield "disjoint_tie"
    if b.joint >= a.joint:
        yield "disjoint_joint_ge"
    if a.joint == b.joint:
        yield "disjoint_joint_tie"
    if a.dx == b.dx and a.dy == b.dy:
        yield "disjoint_same_shape"
    if a.origins <= b.origins:
        yield "disjoint_origins_ge"
    if b.former:
        yield "disjoint_former"
    if b.target >= a.target:
        yield "disjoint_target_ge"
    if max(a.target, b.target) <= 2 * min(a.target, b.target):
        yield "disjoint_within_two"


def paired(
    trials: Sequence[Match],
    inventory: Mapping[Pair, Edge],
    labels: Mapping[Pair, Marks],
    outcomes: Mapping[Pair, tuple[int, ...]],
    fields: Sequence[str],
) -> Iterator[tuple[str, ...]]:
    """Score every supplied field on exactly the same two assignments."""
    totals: dict[tuple[str, str, int, str], Evaluation] = {}
    for m in trials:
        c = m.test
        p, q = c.pairs(proposed=True), c.pairs(proposed=False)
        tests = tuple(subsets(m, inventory, labels))
        for i, field in enumerate(fields):
            scores = [sum(outcomes[k][i] for k in side) for side in (p, q)]
            for subset in tests:
                for step in (0, c.first.step):
                    key = c.role, subset, step, field
                    totals[key] = totals.get(key, Evaluation()).add(len(p), *scores)
    for (role, subset, n, field), t in sorted(totals.items()):
        yield (role, subset, str(n), field, *map(str, t))


def compare(
    trials: Sequence[Match],
    labels: Mapping[Pair, Marks],
    readings: Mapping[Pair, Judgment],
) -> Iterator[tuple[str, ...]]:
    """Find lexical evidence and judgments on the very same pairs."""
    count: Counter[tuple[str, str, int, int, int]] = Counter()
    for m in trials:
        c = m.test
        for side in ("P", "R"):
            for key in c.pairs(proposed=side == "P"):
                r = readings[key]
                count[(c.role, side, labels[key].witness, r.close, r.same)] += 1
    for key, n in sorted(count.items()):
        yield (*map(str, key), str(n))


def report(root: Path, ratings: Path | None) -> None:
    """Keep the lexical analysis independent of the optional reading sample."""
    verify(root)
    inventory = {e.key: e for e in edges(root / "proposals.tsv")}
    labels = read_marks(root)
    chosen = [e for e in inventory.values() if e.step]
    trials = list(rows(root, inventory))
    table(
        root / "chosen.tsv",
        " ".join(("set", "pass", "pairs", *Marks._fields)),
        describe(chosen, labels),
    )
    header = " ".join(("comparison", "set", "pass", "mark", *Evaluation._fields))
    table(
        root / "matching.tsv",
        header,
        paired(trials, inventory, labels, labels, Marks._fields),
    )
    if ratings is not None:
        read = [m for m in trials if m.read]
        judgments = judge(root, ratings, read)
        table(
            root / "readings.tsv",
            header,
            paired(read, inventory, labels, judgments, Judgment._fields),
        )
        table(
            root / "joint.tsv",
            "comparison side dictionary close same pairs",
            compare(read, labels, judgments),
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--ratings", type=Path)
    args = parser.parse_args()
    report(args.root, args.ratings)
