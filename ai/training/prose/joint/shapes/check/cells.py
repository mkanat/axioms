"""Count alignments by walking backwards from each possible reply, including End."""

from __future__ import annotations

from typing import TYPE_CHECKING, NamedTuple

if TYPE_CHECKING:
    from collections.abc import Iterable, Sequence

    from ai.training.prose.joint.shapes.check.openings import Words

# Both coordinates are signed from the proposed next position. Write the
# preceding member of the pair first. This order labels the archived cells.
SINGLE = (-1, -2, -3, -4, -5)
JOINT = (
    (-2, -1),
    (-3, -2),
    (-3, -1),
    (-4, -3),
    (-4, -2),
    (-4, -1),
    (-5, -4),
    (-5, -3),
    (-5, -2),
    (-5, -1),
)
type Matrix = dict[tuple[int, ...], list[int]]


class Counts(NamedTuple):
    """The six groups in one option's record, including shifted controls."""

    singles: Words
    joint: Words
    displaced_pairs: Words
    displaced: Words
    loose_pairs: Words
    loose: Words

    def flatten(self) -> Words:
        """Use the direct on-disk order for equality checks."""
        return (
            *self.singles,
            *self.joint,
            *self.displaced_pairs,
            *self.displaced,
            *self.loose_pairs,
            *self.loose,
        )


def prepare(questions: Iterable[tuple[Words, int]]) -> Matrix:
    """Ask only about the exact two- and three-Mass Collections under study."""
    table: Matrix = {}
    for x, y in questions:
        for a in x:
            table[(a, y)] = [0] * 5
        for i, j in JOINT:
            table[(x[i], x[j], y)] = [0] * 10
    return table


def count(rows: Iterable[Words], table: Matrix) -> None:
    """Enumerate occurrences from each answer position in the original paragraphs."""
    for row in rows:
        for stop, y in enumerate((*row, 0)):
            for k, d in enumerate(SINGLE):
                if stop + d < 0:
                    break
                item = table.get((row[stop + d], y))
                if item is not None:
                    item[k] += 1
            for k, (i, j) in enumerate(JOINT):
                if stop + i < 0:
                    break
                item = table.get((row[stop + i], row[stop + j], y))
                if item is not None:
                    item[k] += 1


def project(table: Matrix, x: Words, y: int) -> Counts:
    """Collect counts for the requested, displaced and unconstrained positions."""
    a = [table[(x[i], y)] for i in SINGLE]
    b = [table[(x[i], x[j], y)] for i, j in JOINT]
    return Counts(
        tuple(row[i] for i, row in enumerate(a)),
        tuple(row[i] for i, row in enumerate(b)),
        tuple(row[i] for i, row in zip((2, 3, 4, 0, 1), a, strict=True)),
        tuple(row[i] for i, row in zip((5, 6, 7, 8, 9, 0, 1, 2, 3, 4), b, strict=True)),
        tuple(map(sum, a)),
        tuple(map(sum, b)),
    )


METHODS = (
    "first",
    "frequency",
    "last",
    "adjacent",
    "singles",
    "triples",
    "after_singles",
    "loose",
    "moved",
    "single_votes",
    "triple_votes",
    "loose_votes",
    "moved_votes",
    "single_count",
    "triple_count",
    "touching",
    "separated",
)


def approvals(rows: Sequence[Words]) -> list[Words]:
    """Mark each candidate equal to a positive column maximum."""
    marks: list[list[int]] = [[] for _ in rows]
    for column in zip(*rows, strict=True):
        high = max(column)
        for value, cells in zip(column, marks, strict=True):
            cells.append(int(high > 0 and value == high))
    return [tuple(x) for x in marks]


def choose(evidence: list[Counts], frequency: Words) -> Words:
    """Break remaining ties by original training order at each of the 17 votes."""
    two = approvals([e.singles for e in evidence])
    three = approvals([e.joint for e in evidence])
    loose = approvals([e.loose for e in evidence])
    moved = approvals([e.displaced for e in evidence])
    scores: list[tuple[int | tuple[int, int], ...]] = []
    for i, e in enumerate(evidence):
        single_hits = sum(map(bool, e.singles))
        joint_hits = sum(map(bool, e.joint))
        row = (
            0,
            frequency[i],
            e.singles[0],
            (e.joint[0], e.singles[0]),
            single_hits,
            joint_hits,
            (single_hits, joint_hits),
            sum(map(bool, e.loose)),
            sum(map(bool, e.displaced)),
            sum(two[i]),
            sum(three[i]),
            sum(loose[i]),
            sum(moved[i]),
            sum(e.singles),
            sum(e.joint),
            sum(three[i][k] for k in (0, 2, 5, 9)),
            sum(three[i][k] for k in (4, 7, 8)),
        )
        scores.append(row)
    return tuple(col.index(max(col)) for col in zip(*scores, strict=True))
