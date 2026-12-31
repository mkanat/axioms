"""Read ordered occurrences and vote on each newly generated prefix."""

from __future__ import annotations

from bisect import bisect_right
from typing import TYPE_CHECKING, NamedTuple

from ai.training.prose.joint.exchange.check.votes import propose
from ai.training.prose.joint.gap.check.replay import Site, affordable, decide
from ai.training.prose.joint.gap.check.sample import Source, table

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.prose.joint.exchange.check.votes import Record
    from ai.training.prose.joint.gap.check.replay import Decision, Words

SILENCE = (1 << 32) - 1
ABSENT = (SILENCE,) * 6
PILOT_BITS = 6
MOVE_WHOLE = 4


class Reading(NamedTuple):
    """Votes at one supplied opening, including six direct continuations."""

    one: Decision
    pages: int
    gap: Decision
    whole: Record | None
    column: Record | None
    replies: tuple[Words, ...]


class Origin(NamedTuple):
    """A retained opening with its membership and no subsequent positions."""

    number: int
    flags: int
    prompt: Words


def confirmed(candidate: Record | None) -> bool:
    """Require both article variation and spelling variation."""
    return candidate is not None and candidate.varied == 3


class Archive(Source):
    """Use only the training postings and the observed article boundaries."""

    def __init__(self, base: Path) -> None:
        """Map ordered sites and their source articles."""
        index = base / "links" / "index"
        super().__init__(index)
        self.starts = table(index / "starts")
        self.pages = table(base / "prose" / "train" / "pages")

    def hits(self, key: Words) -> memoryview[int]:
        """Supply the training frequency control of the transfer audit."""
        return self.occurrences(key)

    def page(self, address: int) -> int:
        """Return the article containing the given site."""
        return self.pages[bisect_right(self.starts, address) - 1]

    def literal(self, q: Words, *, addresses: bool = True) -> tuple[int, list[int]]:
        """Extend each witnessed final triple backward to its full agreement."""
        if not q or min(q) < 1 or max(q) >= SILENCE:
            raise ValueError("Require a nonempty visible prefix without End")
        for n in range(min(len(q), 3), 0, -1):
            sites = self.occurrences(q[-n:])
            if not sites:
                continue
            if n < 3 or n == len(q):
                return n, sorted(sites) if addresses else []
            best = n
            keep: list[int] = []
            for p in sites:
                w = n
                while w < len(q) and self.text[p - w] == q[-w - 1]:
                    w += 1
                if w > best:
                    keep.clear()
                    best = w
                if addresses and w == best:
                    keep.append(p)
            return best, sorted(keep)
        return 0, []

    def placements(self, q: Words, w: int) -> list[Site]:
        """Retain maximal one-difference witnesses preserving the final Mass."""
        size, _ = affordable(self, q, w)
        eligible = [s for s in self.align(q, size) if s.distance > 1]
        depth = max((s.length for s in eligible), default=0)
        return [s for s in eligible if s.length == depth]

    def literal_ballot(self, q: Words) -> tuple[Decision, int]:
        """Count the ballots after the longest exact ending."""
        width, hits = self.literal(q)
        one = decide(self, [Site(p, width, 0) for p in hits])
        return one, len({self.page(p) for p in hits})

    def ask(self, q: Words) -> Reading:
        """Count literal, single-difference and marked replies independently."""
        one, pages = self.literal_ballot(q)
        sites = self.placements(q, one.length)
        gap = decide(self, sites)
        column, whole = propose(self, 0, q, sites)
        one_whole = self.reply(one.whole) if one.n else ABSENT
        one_column = self.reply(one.column) if one.n else ABSENT
        gap_whole = self.reply(gap.whole) if sites else one_whole
        firm = gap.first_votes >= 2 or gap.length - 1 >= one.length + 2
        gap_column = self.reply(gap.column) if firm else one_column
        replies = (
            one_whole,
            one_column,
            gap_whole,
            gap_column,
            whole.response(self) if whole and confirmed(whole) else gap_whole,
            column.response(self) if column and confirmed(column) else gap_column,
        )
        return Reading(one, pages, gap, whole, column, replies)


def sampled(i: int, bits: int) -> bool:
    """Use the exact modular sampling rule before any vote."""
    return (i * 11400714819323198485) % (1 << 64) < (1 << (64 - bits))


def openings(source: Archive, base: Path) -> list[Origin]:
    """Independently reconstruct all pilot memberships, including omissions."""
    folder = base / "prose" / "dev"
    text = table(folder / "text")
    starts = table(folder / "starts")
    kept: list[Origin] = []
    seen: set[tuple[int, int]] = set()
    for row, page in enumerate(table(folder / "pages")):
        start = starts[row]
        for pos in range(start, starts[row + 1] - 1):
            i = pos - row - 2
            q = tuple(text[start : pos + 1])
            source.cache.clear()
            width, _ = source.literal(q, addresses=False)
            sites = source.placements(q, width)
            column, whole = propose(source, 0, q, sites)
            flag = int(sampled(i, PILOT_BITS))
            for bit, record in ((2, whole), (4, column)):
                key = (page, bit)
                if confirmed(record) and key not in seen:
                    seen.add(key)
                    flag |= bit
            if flag:
                kept.append(Origin(i, flag, q))
    return kept


def path(source: Archive, q: Words, method: int, steps: dict[Words, Reading]) -> Words:
    """Advance this method without sharing votes from any other path."""
    reply: list[int] = []
    for j in range(6):
        given = q + tuple(reply)
        here = source.ask(given)
        if steps.setdefault(given, here) != here:
            raise ValueError("Reading depends on method order")
        y = here.replies[method][0]
        if y in {0, SILENCE}:
            reply.extend([y] * (6 - j))
            break
        reply.append(y)
    first = steps[q].replies[method]
    if reply[0] != first[0] or (method == 1 and tuple(reply) != first):
        raise ValueError("Literal Column or first-position inconsistency")
    return tuple(reply)


def movement(q: Words, reply: Words, steps: dict[Words, Reading]) -> Words:
    """Check for a return to precisely the same visible origin at each step."""
    first = steps[q].whole
    initial = (
        (first.site, first.d, first.mask, first.x)
        if first and confirmed(first)
        else (0, 0, 0, 0)
    )
    current = same = 0
    for j, y in enumerate(reply):
        if y in {0, SILENCE}:
            break
        a = steps[q + reply[:j]].whole
        if a and confirmed(a) and a.mask & 1:
            current |= 1 << j
            if initial[1] and a.d == initial[1] + j:
                same |= 1 << j
                if a.x != initial[3]:
                    raise ValueError("Original varying position has wrong occupant")
    return (*initial, current, same)


def generate(source: Archive, opening: Origin, steps: dict[Words, Reading]) -> Words:
    """Read the visible prompt and follow every rule for up to six positions."""
    q = opening.prompt
    source.cache.clear()
    rows = [path(source, q, k, steps) for k in range(6)]
    marks = movement(q, rows[MOVE_WHOLE], steps)
    direct = tuple(x for row in steps[q].replies for x in row)
    again = tuple(x for row in rows for x in row)
    return (opening.number, opening.flags, *marks, *direct, *again)
