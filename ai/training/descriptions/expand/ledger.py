"""Unpack the whole and column answers and their physical witnesses."""

from __future__ import annotations

from struct import Struct
from typing import TYPE_CHECKING, NamedTuple

from ai.training.descriptions.expand.cards import Answer

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.descriptions.expand.inputs import Ids

METHODS = (
    "plain",
    "column",
    "first",
    "description",
    "description_col",
    "aligned",
    "aligned_col",
    "forward",
    "forward_col",
    "reciprocal",
    "reciprocal_col",
    "fixed_forward",
    "fixed_reciprocal",
    "late",
    "confirmed",
    "at_least",
    "near",
    "together",
    "backed",
    "at_least_col",
    "near_col",
)
MISSING = 2**32 - 1
OBS = Struct("<5I")
RESULT = Struct("<19I")


class Entry(NamedTuple):
    """One answer followed back to its source and both exchanged intervals."""

    donor: int
    left: int
    inserted: int
    removed: int
    cut: int
    mode: int
    suffix: int
    sites: int
    votes: int
    tied: int
    position: int
    earlier: int
    varied: int
    response: Ids

    def answer(self, words: list[str], page: str, k: int) -> Answer:
        """Distinguish intentional End, missing reply, and six words exactly."""
        if self.response[0] == MISSING:
            if self.response != (MISSING,) * 6 or self.donor != MISSING:
                raise ValueError("Invalid abstention")
            return Answer(page, k, "pass", ())
        if 0 in self.response:
            j = self.response.index(0)
            if any(self.response[j:]):
                raise ValueError("Words after End")
            how = "end"
        else:
            j = 6
            how = "limit"
        return Answer(page, k, how, tuple(words[i] for i in self.response[:j]))


class Decisions(NamedTuple):
    """Only description matching data and requests are recorded in the first fields."""

    n: int
    k: int
    n_sites: int
    exact: int
    outside: int
    proposals: dict[str, Entry]


def read(path: Path) -> Iterator[Decisions]:
    """Read all ledgers in order and reject partial records."""
    prev = -1
    with path.open("rb") as stream:
        while header := stream.read(OBS.size):
            n, k, hits, exact, outside = OBS.unpack(header)
            if n <= prev or exact > 1 or (exact and not hits):
                raise ValueError("Invalid observations")
            data = stream.read(RESULT.size * len(METHODS))
            proposals = {
                name: Entry(
                    r[0],
                    r[1],
                    r[2],
                    r[3],
                    r[4],
                    r[5],
                    r[6],
                    r[7],
                    r[8],
                    r[9],
                    r[10],
                    r[11],
                    r[12],
                    r[13:],
                )
                for name, r in zip(METHODS, RESULT.iter_unpack(data), strict=True)
            }
            yield Decisions(n, k, hits, exact, outside, proposals)
            prev = n
