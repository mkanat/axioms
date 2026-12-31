"""Combine two observations of Mobility while retaining their crossed controls."""

from __future__ import annotations

from fractions import Fraction
from struct import Struct
from typing import TYPE_CHECKING, NamedTuple

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path
    from typing import BinaryIO

type Ballot = tuple[int, ...]
type Firsts = tuple[int, ...]
type Answer = tuple[int, int]
type Support = tuple[Firsts, Firsts]
type Decisions = dict[str, Answer]

SIZE = 4
SECOND = 3
NAMES = ("head", "end", "inside", "prose", "joint")
BASIC = Struct("<40I")
RECORD = Struct("<141I")


class Observed(NamedTuple):
    """Keep the selected Collection and all twelve observed combinations."""

    width: int
    offset: int
    answers: Ballot


class Set(NamedTuple):
    """Retain positional ballots under both training apertures."""

    number: int
    overall: dict[str, Observed]
    fixed: dict[str, Observed]


class Cohort(NamedTuple):
    """Use an overall table and a separate count at exactly two earlier words."""

    overall: Ballot
    fixed: Ballot
    later: Ballot


def header(stream: BinaryIO) -> Cohort:
    """Read positions shared by all requests."""
    data = BASIC.unpack(stream.read(BASIC.size))
    return Cohort(data[:12], data[12:24], data[24:])


def records(stream: BinaryIO) -> Iterator[Set]:
    """Visit every precomputed observation of the requests in order."""
    while line := stream.read(RECORD.size):
        data = RECORD.unpack(line)
        n = data[0]
        tables = []
        at = 1
        for _ in range(2):
            evidence = {}
            for name in NAMES:
                evidence[name] = Observed(
                    data[at], data[at + 1], data[at + 2 : at + 14]
                )
                at += 14
            tables.append(evidence)
        yield Set(n, tables[0], tables[1])


def support(a: Ballot, firsts: Firsts) -> int:
    """Count these first positions, regardless of the second."""
    return sum(a[i * SECOND] + a[i * SECOND + 1] + a[i * SECOND + 2] for i in firsts)


def score(pairs: Support, later: Ballot) -> int:
    """Count co-occurrences one to 32 positions away, in either order."""
    return sum(later[SIZE * a + b] + later[SIZE * b + a] for a, b in pairs)


class Grid:
    """Arrange four alternatives according to the two observed Mobility relationships."""

    def __init__(self, evidence: Cohort) -> None:
        """Split at the middle by observed second-position occupancy."""
        self.source = evidence
        counts = evidence.overall
        present = [support(counts, (k,)) for k in range(SIZE)]
        self.filled = tuple(
            Fraction(n - counts[SECOND * i], n) for i, n in enumerate(present)
        )
        self.groups, self.pairs, self.other = arrange(self.filled, evidence.later)

    def report(self, path: Path, words: tuple[str, ...]) -> None:
        """Write a table explaining the empirical grouping and both possible pairings."""
        with path.open("w", encoding="utf-8") as f:
            print(
                "word",
                "empty",
                "one",
                "two",
                "fraction",
                "group",
                "partner",
                "other",
                *words,
                sep="\t",
                file=f,
            )
            for i, word in enumerate(words):
                group = int(i in self.groups[1])
                x = next(k for k in range(2) if i in self.pairs[k])
                print(
                    word,
                    *self.source.overall[3 * i : 3 * i + 3],
                    float(self.filled[i]),
                    group,
                    words[self.pairs[x][1 - group]],
                    words[self.pairs[1 - x][1 - group]],
                    *self.source.later[4 * i : 4 * i + 4],
                    sep="\t",
                    file=f,
                )


def arrange(
    filled: tuple[Fraction, ...], later: Ballot
) -> tuple[Support, Support, Support]:
    """Choose the best of two possible pairings across the observed groups."""
    i, j, k, m = sorted(range(SIZE), key=filled.__getitem__)
    sections: Support = ((i, j), (k, m))
    a: Support = ((i, k), (j, m))
    b: Support = ((i, m), (j, k))
    if score(b, later) > score(a, later):
        a, b = b, a
    return sections, a, b


def winning(ballot: Ballot, basis: Ballot, choices: Support) -> Firsts:
    """Use observed count, then background count, then the earlier alternatives."""
    a, b = choices
    left = support(ballot, a), support(basis, a), -min(a)
    right = support(ballot, b), support(basis, b), -min(b)
    return a if left >= right else b


def column(ballot: Ballot, basis: Ballot, firsts: Firsts) -> int:
    """Use one first position, or a whole selected group, to choose the next one."""
    return max(
        range(SECOND),
        key=lambda j: (
            sum(ballot[SECOND * i + j] for i in firsts),
            sum(basis[SECOND * i + j] for i in firsts),
        ),
    )


def single(ballot: Ballot, basis: Ballot) -> Answer:
    """Choose each position directly from the same observations."""
    i = max(range(SIZE), key=lambda k: (support(ballot, (k,)), support(basis, (k,))))
    return (i, column(ballot, basis, (i,)))


def crossed(
    grid: Grid,
    ballots: tuple[Ballot, Ballot, Ballot],
    basis: Ballot,
    *,
    opposite: bool = False,
) -> Answer:
    """Use x for the group, y for the pair and z for the following position."""
    x, y, z = ballots
    group = winning(x, basis, grid.groups)
    pair = winning(y, basis, grid.other if opposite else grid.pairs)
    (first,) = set(group).intersection(pair)
    return (first, column(z, basis, group))


def choose(grid: Grid, row: Set) -> Decisions:
    """Keep every condition separate until scoring."""
    decisions = {}
    for flag, table, basis in (
        ("", row.overall, grid.source.overall),
        ("_fixed", row.fixed, grid.source.fixed),
    ):
        results = {"common": single(basis, basis)}
        for name, e in table.items():
            results[name] = single(e.answers, basis)
        p = table["prose"].answers
        for name in ("head", "end", "inside"):
            d = table[name].answers
            stem = "cross" if name == "inside" else "cross_" + name
            results[stem] = crossed(grid, (p, d, p), basis)
            if name == "inside":
                results["opposite"] = crossed(grid, (p, d, p), basis, opposite=True)
                results["reverse"] = crossed(grid, (d, p, p), basis)
                results["prose_axes"] = crossed(grid, (p, p, p), basis)
        decisions.update((k + flag, v) for k, v in results.items())
    return decisions
