"""Compare the other places that each Mass occupies with two origins fixed."""

from __future__ import annotations

import argparse
from collections import defaultdict
from itertools import combinations
from typing import TYPE_CHECKING, NamedTuple

from ai.training.completion.index import ROOT
from ai.training.prose.overlap.collections.audit import OFFSETS
from ai.training.prose.overlap.collections.report import ACROSS
from ai.training.prose.overlap.collections.run import CROSS, WITNESS
from ai.training.prose.overlap.pairs.audit import read
from ai.training.prose.overlap.replies.joint.report import assignments
from ai.training.prose.overlap.replies.joint.run import FIRST, sources

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.prose.overlap.pairs.audit import Answer
    from ai.training.prose.overlap.replies.exposure import Ledger
    from ai.training.prose.overlap.replies.joint.run import Case


PAIRS = tuple(combinations(range(5), 2))
NAMES = ("C", "Y", "X")
type Alternatives = tuple[int, int, int]


def offsets(m: int, d: int) -> Alternatives:
    """Keep XY, XC or YC at the observed relative displacement."""
    c = y = x = 0
    for i, (a, b) in enumerate(OFFSETS):
        if (a, b) == (m, d):
            continue
        if a == m:
            c |= 1 << i
        if b == d:
            y |= 1 << i
        if b - a == d - m:
            x |= 1 << i
    return c, y, x


MOVE = tuple(offsets(b - a, 5 - a) for a, b in PAIRS)
REQUEST = tuple(1 << OFFSETS.index((b - a, 5 - a)) for a, b in PAIRS)
CROSSINGS = tuple(1 << ACROSS.triples.index((a, b, 5)) for a, b in PAIRS)


class Trial(NamedTuple):
    """The two proposals and earlier crossing evidence, in their original order."""

    question: Case
    issued: Answer
    rival: Answer
    a: int
    b: int


def trials(folder: Path) -> Iterator[Trial]:
    """Read only eligible first-position tests, checking the observations' order."""
    words = iter(read(CROSS, folder / "cross"))
    for q, replies in assignments(folder):
        a, b = next(words), next(words)
        if q.comparison:
            next(words)
        if q.first:
            if a[:5] != b[:5] or a[5] == b[5]:
                raise ValueError("Unpaired initial proposals")
            yield Trial(q, a[:6], b[:6], replies[0].crossing, replies[1].crossing)
    if next(words, None) is not None:
        raise ValueError("Unused proposal")


def key(x: int, y: int, z: int) -> int:
    """Retain every bit of the three Masses for an exact identity check."""
    return (x << 64) | (y << 32) | z


def collect(folder: Path) -> dict[int, int]:
    """Read all ten spans from each ordered triple required by a first proposal."""
    table = {}
    for trial in trials(folder):
        for row in trial.issued, trial.rival:
            for a, b in PAIRS:
                table[key(row[a], row[b], row[5])] = -1
    for fields in read(WITNESS, folder / "witnesses"):
        k = key(fields[0], fields[1], fields[2])
        if k in table:
            if table[k] >= 0:
                raise ValueError("Duplicate ordered triple")
            table[k] = sum(1 << i for i, x in enumerate(fields[3:]) if x)
    if -1 in table.values():
        raise ValueError("Missing positions")
    return table


def signed(table: memoryview[int], idx: int) -> Answer:
    """Read each of the five full signed cells from the earlier sample."""
    return tuple(table[idx * 30 + 15 + i] for i, _ in FIRST)


def joint(table: dict[int, int], row: Answer, cross: int, signs: Answer) -> Answer:
    """Verify every requested position and the two possible precursor pairs."""
    answer = []
    for i, (a, b) in enumerate(PAIRS):
        mask = table[key(row[a], row[b], row[5])]
        if bool(mask & REQUEST[i]) != bool(cross & CROSSINGS[i]):
            raise ValueError("A requested reading changed")
        for j, (m, d) in enumerate(OFFSETS):
            if (mask >> j) & 1 and not (
                signs[a] & (1 << (d - 1)) and signs[b] & (1 << (d - m - 1))
            ):
                raise ValueError("Signed pair absent from a joint occurrence")
        answer.append(mask)
    return tuple(answer)


class Comparison(NamedTuple):
    """Exposure of the two candidates for one choice of fixed origins."""

    opportunities: int
    issued: int
    rival: int
    fixed_a: int
    fixed_b: int

    def size(self) -> int:
        """Prefer the candidate with more positions, or retain a tie."""
        return compare(self.issued.bit_count(), self.rival.bit_count())

    def fixed(self) -> int:
        """Prefer the candidate with more shared triples observed in only one place."""
        return compare(self.fixed_a, self.fixed_b)

    def relation(self) -> int:
        """Classify issued subset, equal, superset or incomparable."""
        if self.issued == self.rival:
            return 1
        if not self.issued & ~self.rival:
            return 0
        if not self.rival & ~self.issued:
            return 2
        return 3


def compare(a: int, b: int) -> int:
    """Use issued, tied and rival column order."""
    return 0 if a > b else 2 if b > a else 1


def alternative(shared: Answer, a: Answer, b: Answer, move: int) -> Comparison:
    """Count distinct positions per shared triple, preserving their identities."""
    n = x = y = f = g = 0
    for i in shared:
        positions = MOVE[i][move]
        n += positions.bit_count()
        x |= (a[i] & positions) << (10 * i)
        y |= (b[i] & positions) << (10 * i)
        f += not (a[i] & positions)
        g += not (b[i] & positions)
    return Comparison(n, x, y, f, g)


def panels(trial: Trial, count: int, *, equal: bool) -> Iterator[str]:
    """Retain the fixed comparisons specified before the first analysis."""
    yield "shared"
    if equal:
        yield "shared_equal"
    if (trial.a ^ trial.b) & ACROSS.first:
        return
    yield "same"
    if count == 10:
        yield "all"
    if not equal:
        return
    yield "strict"
    if count == 10:
        yield "all_equal"
    if trial.a & ACROSS.first & ACROSS.tight:
        yield "strict_tight"
    if trial.question.lexical:
        yield "strict_lexical"
    if trial.question.sparse:
        yield "strict_sparse"
    if trial.question.short:
        yield "strict_short"


class Count:
    """Keep the paired set-size comparisons and partial order of the sets."""

    def __init__(self) -> None:
        """Separate observed sets and geometry, plus both directions of preference."""
        self.sites = self.a = self.b = 0
        self.size = [0] * 3
        self.fixed = [0] * 3
        self.relation = [0] * 4

    def add(self, pair: Comparison) -> None:
        """Accumulate one pair of recorded answers."""
        self.sites += pair.opportunities
        self.a += pair.issued.bit_count()
        self.b += pair.rival.bit_count()
        self.size[pair.size()] += 1
        self.fixed[pair.fixed()] += 1
        self.relation[pair.relation()] += 1

    def fields(self) -> Iterator[str]:
        """Give geometry, coverage, size, fixed positions and set inclusion."""
        for group in (
            (self.sites, self.a, self.b),
            self.size,
            self.fixed,
            self.relation,
        ):
            yield "/".join(map(str, group))


class Accumulate:
    """Keep the three origin choices on exactly the same openings."""

    def __init__(self) -> None:
        """Count every shared triple once in its own opening."""
        self.n = self.shared = 0
        self.rows = [Count() for _ in NAMES]

    def add(self, n: int, values: list[Comparison]) -> None:
        """Use the same eligible placements for all three tests."""
        self.n += 1
        self.shared += n
        for group, item in zip(self.rows, values, strict=True):
            group.add(item)

    def fields(self) -> Iterator[str]:
        """Keep the full denominator and number of shared placements."""
        yield str(self.n)
        yield str(self.shared)
        for group in self.rows:
            yield from group.fields()


class Experiment:
    """Compare each ordered triple with its alternative, without re-reading training."""

    def __init__(self, methods: list[tuple[Ledger, Path]], folder: Path) -> None:
        """Use previous individual and joint positions, with no additional tokens."""
        self.joint = collect(folder)
        self.names = [source.name for source, _ in methods]
        self.original = [
            (
                memoryview((path / "emitted.cells").read_bytes()).cast("H"),
                memoryview((path / (source.fallback + ".cells")).read_bytes()).cast(
                    "H"
                ),
            )
            for source, path in methods
        ]
        self.rows: dict[tuple[str, str, str], Accumulate] = defaultdict(Accumulate)

    def add(self, trial: Trial) -> None:
        """Apply the shared placement rule before asking about other positions."""
        q = trial.question
        a, b = (signed(table, q.index) for table in self.original[q.method])
        x = joint(self.joint, trial.issued, trial.a, a)
        y = joint(self.joint, trial.rival, trial.b, b)
        shared = tuple(i for i, m in enumerate(REQUEST) if x[i] & y[i] & m)
        if not shared:
            return
        values = [alternative(shared, x, y, move) for move in range(3)]
        outcome = "issued" if q.own else "rival" if q.other else "neither"
        for panel in panels(trial, len(shared), equal=a == b):
            for result in ("all", outcome):
                self.rows[(self.names[q.method], panel, result)].add(
                    len(shared), values
                )

    def show(self) -> None:
        """Print each panel and both directions of exact agreement."""
        suffixes = ("coverage", "more", "fixed", "sets")
        print(
            "writer panel correct n shared",
            *(f"{x}_{s}" for x in NAMES for s in suffixes),
        )
        for group, values in sorted(self.rows.items()):
            print(*group, *values.fields())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    args = parser.parse_args()
    base = ROOT / "prose"
    directory = base / "overlap" / "replies" / "joint" / args.split
    study = Experiment(sources(base, args.split), directory)
    for item in trials(directory):
        study.add(item)
    study.show()
