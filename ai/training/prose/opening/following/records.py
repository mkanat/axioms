"""Read each generated block, verify the live input, and recover all continuations."""

from __future__ import annotations

from struct import Struct
from typing import TYPE_CHECKING, NamedTuple

from ai.training.prose.opening.compare import UNAVAILABLE, trim
from ai.training.prose.opening.ledger import mapped

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.prose.opening.ledger import Tokens

RECORD = Struct("<70I")
BASE = ("fixed", "edge", "pool_fixed", "pool", "one", "placeholder", "short")
RULES = (*BASE, "again")
type Replies = dict[str, tuple[int, ...]]


class Start(NamedTuple):
    """A request, the original first contributor and the intended block length."""

    number: int
    row: int
    cut: int
    width: int
    h: int
    site: int
    y: int
    support: int
    tie: int
    same: int
    g: int
    terminal: int
    literal: int
    placeholder: int
    shortened: int
    votes: int
    fixed_votes: int
    both_full: int

    def anchor(self) -> int:
        """Return the first position after the proposed X."""
        return self.h + self.width


class Case(NamedTuple):
    """All replies saved before opening any author-supplied continuation."""

    d: Start
    block: Tokens
    replies: Replies
    active: bool


def answer(v: Tokens) -> Tokens:
    """Distinguish a literal abstention from an explicit End."""
    if v == (UNAVAILABLE,) * 6:
        return ()
    result = trim(v)
    if result + (0,) * (6 - len(result)) != v:
        raise ValueError("Mass after End")
    return result


def restart(line: str, one: Tokens) -> tuple[Tokens, bool]:
    """Select the whole reply from the original live writer."""
    fields = tuple(map(int, line.split()))
    if fields == (0,):
        return one, False
    if len(fields) != 28 or fields[0] not in {0, 1}:
        raise ValueError("Invalid opening decision")
    return (answer(fields[10:16]), True) if fields[0] else (one, False)


def generated(folder: Path, view: str) -> Iterator[Case]:
    """Check the exact live call, unchanged first block and equal-width identity."""
    with (
        (folder / f"{view}.requests").open(encoding="ascii") as requests,
        (folder / f"{view}.live").open(encoding="ascii") as results,
    ):
        for raw in RECORD.iter_unpack(mapped(folder / f"{view}.records")):
            d = Start._make(raw[:18])
            block: Tokens = raw[18 : 18 + d.g]
            if d.g != (d.anchor() if view == "edge" else max(6, d.anchor())):
                raise ValueError("Wrong block length")
            if d.terminal:
                if 0 not in block:
                    raise ValueError("Missing terminal position")
                yield Case(d, block[: block.index(0) + 1], {}, active=False)
                continue
            w, n, _, *ids = map(int, next(requests).split())
            if (
                0 in block
                or w != d.literal
                or n != d.cut + d.g
                or len(ids) != n
                or tuple(ids[d.cut :]) != block
            ):
                raise ValueError("Bad restart request")
            replies = {
                name: answer(raw[i : i + 6])
                for i, name in zip(range(28, 70, 6), BASE, strict=True)
            }
            replies["again"], active = restart(next(results), replies["one"])
            if d.width == d.y and replies["fixed"] != replies["edge"]:
                raise ValueError("Equal widths moved the following positions")
            if d.support == 1 and (
                replies["pool"] != replies["edge"]
                or replies["pool_fixed"] != replies["fixed"]
            ):
                raise ValueError("Single voter changed its proposal")
            yield Case(d, block, replies, active)
        if next(requests, None) is not None or next(results, None) is not None:
            raise ValueError("Leftover restart data")
