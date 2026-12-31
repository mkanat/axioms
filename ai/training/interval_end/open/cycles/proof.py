"""Identify a provable periodic future using only the writer's own emitted tokens."""

from __future__ import annotations

from bisect import bisect_right
from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.interval_end.observations import ABSTAIN
from ai.training.interval_end.open.write import LIMIT, word

if TYPE_CHECKING:
    from ai.training.interval_end.open.write import Writer

type Tokens = tuple[int, ...]
RULES = ("local", "join_now", "joint", "combined")
JOINT = RULES.index("joint")
ACTIONS = ("cycle", "before", "inside", "shift", "after")
LENGTH = 64


class Path(NamedTuple):
    """A repeated full input certifies a period even if only one turn was emitted."""

    issued: Tokens
    period: int = 0

    def status(self) -> str:
        """Separate an explicit End from unanswered requests and unresolved futures."""
        if self.period:
            return "cycle"
        if not self.issued or self.issued[-1] < 0:
            return "abstain"
        return "end" if self.issued[-1] == 0 else "open"

    def through(self, k: int) -> Tokens:
        """Read consecutive decisions, extending a proved cycle as far as requested."""
        if len(self.issued) >= k or not self.period:
            return self.issued[:k]
        turns = (k - len(self.issued) + self.period - 1) // self.period
        return (self.issued + self.issued[-self.period :] * turns)[:k]


def rotate(c: Tokens) -> Tokens:
    """Name each periodic sequence once across different starting positions."""
    return min(c[j:] + c[:j] for j in range(len(c)))


class Turn(NamedTuple):
    """The first complete period, including prompt tokens when possible."""

    at: int
    sequence: Tokens
    before: int


def turn(given: Tokens, path: Path) -> Turn:
    """Walk back to the earliest already visible Collection with a cyclic future."""
    whole = given + path.issued
    p = path.period
    if p <= 0 or len(whole) < p + LIMIT or whole[-LIMIT:] != whole[-(LIMIT + p) : -p]:
        raise ValueError("A repeated full state is required")
    start = len(whole) - p
    while start and whole[start - 1] == whole[start - 1 + p]:
        start -= 1
    right = max(len(given), start + p)
    c = whole[right - p : right]
    if right >= len(whole) or whole[right] != c[0]:
        raise ValueError("Inconsistent cycle phase")
    return Turn(right - len(given), c, whole[right - p - 1] if right > p else 0)


class Column(NamedTuple):
    """An End count allows a separate audit of forcing a stop."""

    token: int
    hits: int
    total: int
    ends: int
    supported: bool


EMPTY = Column(ABSTAIN, 0, 0, 0, supported=False)


class Rescue(NamedTuple):
    """One new alignment followed by ordinary writing, including any further cycle."""

    column: Column
    path: Path


class Runner:
    """Share fixed first decisions between paths with the same visible input."""

    def __init__(self, writer: Writer) -> None:
        """Reuse only choices on the same complete observed input."""
        self.writer = writer
        self.cache: dict[Tokens, Tokens] = {}
        self.source: dict[Tokens, tuple[Column, dict[int, Column]]] = {}

    def next(self, state: Tokens) -> Tokens:
        """Cache one token from each unchanged writer."""
        cached = self.cache.get(state)
        if cached:
            return cached
        d = self.writer.step(list(state))
        if d.active():
            choices = d.choices()
            result = tuple(word(d, choices[k]) for k in RULES)
        else:
            result = (d.direct.word,) * len(RULES)
        if len(self.cache) >= 65536:
            self.cache.clear()
        self.cache[state] = result
        return result

    def run(self, given: Tokens, rule: int = JOINT, length: int = LENGTH) -> Path:
        """Stop on the first complete repeated input, End, abstention or length."""
        state = given[-LIMIT:]
        seen = {state: 0}
        issued = []
        for i in range(1, length + 1):
            t = self.next(state)[rule]
            issued.append(t)
            if t <= 0:
                break
            state = (*state[-(LIMIT - 1) :], t)
            if state in seen:
                return Path(tuple(issued), i - seen[state])
            seen[state] = i
        return Path(tuple(issued))

    def column(self, hits: list[int]) -> Column:
        """Summarize a group of matching positions, retaining failures of support."""
        if not hits:
            return EMPTY
        text = self.writer.c.table.text
        counts = Counter(text[p + 1] for p in hits)
        choice = min(counts, key=lambda w: (-counts[w], w))
        starts = self.writer.mem.starts
        books = {bisect_right(starts, p) for p in hits if text[p + 1] == choice}
        return Column(
            choice,
            counts[choice],
            len(hits),
            counts[0],
            len(hits) >= 8 and len(books) >= 2,
        )

    def collect(self, c: Tokens) -> tuple[Column, dict[int, Column]]:
        """Count +1 after C in B, then separate by one additional Mass on the left."""
        if c not in self.source:
            index = self.writer.c.table
            ends = index.witnesses(c, min(3, len(c)))
            t = index.text
            hits = []
            leads: dict[int, list[int]] = defaultdict(list)
            for p in ends:
                if len(c) <= 3 or all(t[p - j] == c[-j - 1] for j in range(3, len(c))):
                    hits.append(p)
                    a = t[p - len(c)]
                    if a > 0:
                        leads[a].append(p)
            self.source[c] = (
                self.column(hits),
                {a: self.column(h) for a, h in leads.items()},
            )
        return self.source[c]

    def repair(self, given: Tokens, path: Path, cycle: Turn) -> dict[str, Rescue]:
        """Reconsider one cyclic decision. Never bar the repeated token."""
        j, c, a = cycle
        base, leads = self.collect(c)
        first = base.token if base.supported else c[0]
        props = (base, leads.get(a, EMPTY), leads.get(c[-1], EMPTY))
        options: dict[tuple[int, int], Path] = {}

        def write(at: int, col: Column, fallback: int) -> Rescue:
            """Use the strongest supported Mass, then resume ordinary writing once."""
            t = col.token if col.supported else fallback
            if t == path.through(at + 1)[at]:
                return Rescue(col, path)
            if (at, t) not in options:
                issued = (*path.through(at), t)
                if t == 0:
                    options[(at, t)] = Path(issued)
                else:
                    tail = self.run(given + issued, JOINT, LENGTH - len(issued))
                    options[(at, t)] = Path(issued + tail.issued, tail.period)
            return Rescue(col, options[(at, t)])

        result = {
            name: write(j, col, first)
            for name, col in zip(ACTIONS[:3], props, strict=True)
        }
        if first == c[0]:
            shifted = (*c[1:], c[0])
            column, earlier = self.collect(shifted)
            result["shift"] = write(j + 1, column, shifted[0])
            result["after"] = write(
                j + 1,
                earlier.get(c[0], EMPTY),
                column.token if column.supported else shifted[0],
            )
        else:
            result["shift"] = result["after"] = Rescue(EMPTY, result["cycle"].path)
        return result
