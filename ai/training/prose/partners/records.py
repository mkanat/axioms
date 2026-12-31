"""Read panels and voter choices without opening the held-out text."""

from __future__ import annotations

import mmap
from bisect import bisect_left
from struct import Struct
from typing import TYPE_CHECKING, NamedTuple

from ai.training.prose.literal.audit import Reply

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.prose.literal.audit import Words

PROMPT = Struct("<45I")
SITE = Struct("<9I")
HEADER = Struct("<3I")
DECISION = Struct("<8H")
MEMBER = Struct("<QQ")
LEDGER = Struct("<7I")
MISSING = (2**32 - 1,) * 6
DIRECT = ("one", "three")


def integers(path: Path) -> memoryview[int]:
    """Read four-byte little-endian values on the same system as the index."""
    with path.open("rb") as stream:
        if not path.stat().st_size:
            return memoryview(b"").cast("I")
        return memoryview(mmap.mmap(stream.fileno(), 0, access=mmap.ACCESS_READ)).cast(
            "I"
        )


class Followers:
    """Exact training +1 columns, including End, for the rare origins."""

    def __init__(self, work: Path) -> None:
        """Open the sorted followers from all training occurrences of each x."""
        self.starts = integers(work / "next.starts")
        self.words = integers(work / "next.words")
        if self.starts[-1] != len(self.words):
            raise ValueError("Missing next positions")

    def has(self, x: int, follower: int) -> bool:
        """Check whether this immediate follower occurred after x anywhere."""
        stop = self.starts[x + 1]
        i = bisect_left(self.words, follower, self.starts[x], stop)
        return i < stop and self.words[i] == follower


class Donor(NamedTuple):
    """One position of the earlier ending with a possible substitute y."""

    position: int
    page: int
    y: int
    words: Words


class Winner(NamedTuple):
    """One-based donor indices, support and tie indicators for one rule."""

    whole: int
    column: int
    size: int
    first_votes: int
    pages: int
    forms: int
    whole_votes: int
    flags: int


class Panel(NamedTuple):
    """The earlier suffix, its witnesses, the literal replies and all ballots."""

    number: int
    x: int
    left: int
    width: int
    one: Reply
    three: Reply
    direct: tuple[Words, ...]
    donors: tuple[Donor, ...]
    new_sites: int
    alternatives: int
    votes: dict[str, Winner]
    members: Words

    def choice(self, name: str, *, whole: bool = False) -> Words:
        """Return the winning continuation, including End, up to six positions."""
        if name in DIRECT:
            return self.direct[2 * DIRECT.index(name) + int(not whole)]
        vote = self.votes[name]
        chosen = vote.whole if whole else vote.column
        return self.donors[chosen - 1].words if chosen else MISSING


def rules(work: Path) -> tuple[str, ...]:
    """Recover the order of the ballot records."""
    return tuple((work / "rules").read_text(encoding="ascii").splitlines())


def panels(work: Path, split: str, cap: int = 32) -> Iterator[Panel]:
    """Pair the compact ballots with their independent, untallied donor lists."""
    names = rules(work)
    suffix = "" if cap == 32 else f".{cap}"
    with (
        (work / f"{split}.panels").open("rb") as prompts,
        (work / f"{split}.decisions{suffix}").open("rb") as choices,
        (work / f"{split}.members{suffix}").open("rb") as voters,
    ):
        last = -1
        while buf := prompts.read(PROMPT.size):
            raw = PROMPT.unpack(buf)
            number, sites = raw[0], raw[4]
            donors = tuple(
                Donor(row[0], row[1], row[2], row[3:])
                for row in SITE.iter_unpack(prompts.read(sites * SITE.size))
            )
            match, new, alternatives = HEADER.unpack(choices.read(HEADER.size))
            if match != number or number <= last or len(donors) != sites:
                raise ValueError("Missing, unordered or mismatched donor records")
            last = number
            buf = choices.read(len(names) * DECISION.size)
            values = (Winner._make(row) for row in DECISION.iter_unpack(buf))
            masks = voters.read(sites * MEMBER.size)
            if len(masks) != sites * MEMBER.size:
                raise ValueError("Truncated membership list")
            yield Panel(
                number,
                raw[1],
                raw[2],
                raw[3],
                Reply._make(raw[5:13]),
                Reply._make(raw[13:21]),
                tuple(raw[i : i + 6] for i in range(21, 45, 6)),
                donors,
                new,
                alternatives,
                dict(zip(names, values, strict=True)),
                tuple(lo | (hi << 64) for lo, hi in MEMBER.iter_unpack(masks)),
            )
        if choices.read(1) or voters.read(1):
            raise ValueError("Extra ballots")
