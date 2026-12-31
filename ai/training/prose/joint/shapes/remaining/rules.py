"""Choose only among first replies still tied at every narrower ending."""

from __future__ import annotations

from typing import TYPE_CHECKING, NamedTuple, Self

from ai.training.prose.joint.shapes.check.cells import METHODS, approvals, choose

if TYPE_CHECKING:
    from ai.training.prose.joint.shapes.check.cells import Counts
    from ai.training.prose.joint.shapes.check.openings import Words
    from ai.training.prose.joint.shapes.check.sample import Tie

PRIMARY = METHODS.index("triple_votes")
NAMES = (*METHODS, "late_vote")
ABSENT = -1


def survivors(width: int, cells: list[Counts], votes: int) -> Words:
    """Retain every maximum at successively shorter consecutive positions."""
    if not 1 <= width <= 3 or votes < 1:
        raise ValueError("Missing width or first count")
    keys = []
    for e in cells:
        final, adjacent = e.singles[0], e.joint[0]
        if width == 1 and (final != votes or adjacent != 0):
            raise ValueError("Expected an unseen two-word ending")
        if width == 2 and adjacent != votes:
            raise ValueError("Expected the tied two-word count")
        if width >= 2 and not final >= adjacent >= votes:
            raise ValueError("Longer ending has more support")
        keys.append((adjacent, final))
    # At width one both counts already tie. At width two the first ties.
    highest = max(keys)
    return tuple(i for i, key in enumerate(keys) if key == highest)


class Forecast(NamedTuple):
    """Keep the candidates and vote details before exposure or outcome checks."""

    request: int
    width: int
    offered: int
    strong: int
    original: int
    pairs: int
    leaders: int
    early: int
    late: int
    visible: Words
    answers: Words
    retained: Words

    def encode(self) -> str:
        """Use one line of integers per decision."""
        return " ".join(
            map(str, (*self[:9], *self.visible, *self.answers, *self.retained))
        )

    @classmethod
    def decode(cls, line: str) -> Self:
        """Read fixed fields followed by the variable number of survivors."""
        data = tuple(map(int, line.split()))
        end = 14 + len(NAMES)
        return cls(
            data[0],
            data[1],
            data[2],
            data[3],
            data[4],
            data[5],
            data[6],
            data[7],
            data[8],
            data[9:14],
            data[14:end],
            data[end:],
        )


def elect(t: Tie, width: int, kept: Words, strong: int) -> Forecast:
    """Recompute every column maximum on the retained answers in original order."""
    if len(kept) < 2:
        raise ValueError("Already resolved")
    cells = [t.cells[i] for i in kept]
    masses = tuple(t.masses[i] for i in kept)
    frequencies = tuple(t.frequencies[i] for i in kept)
    indices = choose(cells, frequencies)
    if indices[0] or indices[2] or indices[3]:
        raise ValueError("A direct count still distinguishes the survivors")
    marks = list(map(sum, approvals([e.joint for e in cells])))
    high = max(marks)
    if marks.index(high) != indices[PRIMARY]:
        raise ValueError("Unexpected joint winner")
    last = len(marks) - 1 - marks[::-1].index(high)
    return Forecast(
        t.request,
        width,
        len(t.masses),
        strong,
        t.masses[t.decisions[PRIMARY]],
        int(all(all(e.singles) for e in cells)),
        marks.count(high),
        marks[0],
        marks[-1],
        t.visible,
        tuple(masses[i] for i in (*indices, last)),
        masses,
    )
