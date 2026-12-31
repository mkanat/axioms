"""Ask whether independent lexical judgments mark a new article alignment."""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

from ai.training.descriptions.meaning.checks.comparisons import ROOT, edges
from ai.training.descriptions.meaning.checks.ratings import judge
from ai.training.descriptions.meaning.checks.report import Evaluation
from ai.training.descriptions.meaning.checks.sample import rows, table, verify
from ai.training.descriptions.meaning.checks.witness import read_marks

if TYPE_CHECKING:
    from collections.abc import Iterator, Mapping, Sequence

    from ai.training.descriptions.meaning.checks.comparisons import Pair, Test
    from ai.training.descriptions.meaning.checks.ratings import Judgment
    from ai.training.descriptions.meaning.checks.witness import Marks


class Confirmation(NamedTuple):
    """Distinct reserved articles, independent of the observations used for discovery."""

    aligned: int
    unaligned: int
    offered_x: int
    offered_y: int

    @property
    def present(self) -> int:
        """Number of articles with both expressions in their respective rows."""
        return self.aligned + self.unaligned

    def outcomes(self) -> tuple[int, int, int]:
        """Separate any co-occurrence from its two varieties."""
        return int(self.aligned > 0), int(self.present > 0), int(self.unaligned > 0)


def holdout(path: Path, needed: set[Pair]) -> dict[Pair, Confirmation]:
    """Record all candidate outcomes needed for the selected comparisons."""
    result = {}
    with path.open(encoding="utf-8") as f:
        header = next(f).strip().split("\t")
        names = ["source", "target", "aligned", "unaligned", "offered_x", "offered_y"]
        indices = [header.index(key) for key in names]
        for line in f:
            row = line.rstrip("\n").split("\t")
            x, y, *counts = (row[i] for i in indices)
            key = x, y
            if key not in needed:
                continue
            new = Confirmation(*map(int, counts))
            if (
                min(new) < 0
                or new.present > min(new.offered_x, new.offered_y)
                or key in result
            ):
                raise ValueError(f"Bad reserved outcomes for {key}")
            result[key] = new
    if set(result) != needed:
        raise ValueError(
            f"Missing reserved outcomes on {len(needed) - len(result)} pairs"
        )
    return result


def orient(
    c: Test, dictionary: Mapping[Pair, Marks], readings: Mapping[Pair, Judgment]
) -> Iterator[tuple[str, bool]]:
    """Compare choices, then compare exactly one marked expression with its rival."""
    yield "chosen", True
    p, q = c.first.key, c.second.key
    a, b = dictionary[p], dictionary[q]
    if a.witness != b.witness:
        yield "dictionary", bool(a.witness)
    if p in readings:
        r, s = readings[p], readings[q]
        if r.close != s.close:
            yield "close", bool(r.close)
        if r.same != s.same:
            yield "same", bool(r.same)


def panels(
    c: Test, outcomes: Mapping[Pair, Confirmation], *, forward: bool
) -> Iterator[str]:
    """Retain information about support and article availability for both options."""
    x, y = (c.first, c.second) if forward else (c.second, c.first)
    a, b = outcomes[x.key], outcomes[y.key]
    if a.offered_x != b.offered_x:
        raise ValueError("Exposure of X differs between descriptions")
    yield "disjoint"
    yield "chosen_marked" if forward else "rival_marked"
    if x.pages == y.pages:
        yield "equal"
    if x.pages <= y.pages and x.target <= y.target:
        yield "disadvantaged"
    if min(a.offered_x, a.offered_y, b.offered_y):
        yield "available"
    if a.present and b.present:
        yield "cooccurring"


def evaluate(
    tests: Sequence[Test],
    dictionary: Mapping[Pair, Marks],
    readings: Mapping[Pair, Judgment],
    outcomes: Mapping[Pair, Confirmation],
) -> Iterator[tuple[str, ...]]:
    """Each change of direction is determined solely by lexical evidence."""
    results: dict[tuple[str, str, int, str], Evaluation] = {}
    kinds = ("aligned", "present", "unaligned")
    for c in tests:
        p, q = (outcomes[e.key].outcomes() for e in c[1:])
        for label, forward in orient(c, dictionary, readings):
            for panel in panels(c, outcomes, forward=forward):
                if label == "chosen" and panel == "chosen_marked":
                    continue
                for step in (0, c.first.step):
                    for outcome, i, j in zip(kinds, p, q, strict=True):
                        k = (label, panel, step, outcome)
                        x, y = (i, j) if forward else (j, i)
                        results[k] = results.get(k, Evaluation()).add(1, x, y)
    for (label, panel, n, k), a in sorted(results.items()):
        yield (label, panel, str(n), k, *map(str, a))


def score(path: Path, root: Path, ratings: Path) -> None:
    """Use both independent judgments only after all predictions are sealed."""
    verify(root)
    inventory = {e.key: e for e in edges(root / "proposals.tsv")}
    dictionary = read_marks(root)
    trials = list(rows(root, inventory))
    all_read = judge(root, ratings, trials)
    readings = {
        e.key: all_read[e.key]
        for m in trials
        if m.read and m.test.role == "rival"
        for e in m.test[1:]
    }
    eligible = [m.test for m in trials if m.separate and m.test.role == "rival"]
    needed = {edge.key for t in eligible for edge in (t.first, t.second)}
    future = holdout(path, needed)
    header = "label panel pass outcome groups pairs marked unmarked gains losses ties"
    table(
        root / "holdout.tsv", header, evaluate(eligible, dictionary, readings, future)
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("observations", type=Path)
    parser.add_argument("--ratings", type=Path, required=True)
    parser.add_argument("--root", type=Path, default=ROOT)
    args = parser.parse_args()
    score(args.observations, args.root, args.ratings)
