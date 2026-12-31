"""Test a proposed repeat without drawing evidence from the generated words."""

from __future__ import annotations

from collections import defaultdict
from functools import cached_property
from typing import TYPE_CHECKING, NamedTuple

from ai.training.prose.live.engine import Console, numbers
from ai.training.prose.run import compile_program

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.prose.free.questions import Prompt
    from ai.training.prose.live.engine import Reader
    from ai.training.prose.live.names import Words


class Evidence(NamedTuple):
    """The six questions for one source."""

    seen: bool
    any: bool
    exact: bool
    near: bool
    halves: bool
    literal: bool

    def check(self, d: int) -> None:
        """Validate implications of witnessing a displacement."""
        if any(
            (
                (self.exact and not (self.any and self.halves)),
                ((self.near or self.any) and not self.seen),
                (self.literal and not self.exact),
                (self.exact and d <= 6 and not self.literal),
                (self.near and d < 30 and not self.any),
            )
        ):
            raise ValueError((d, self))


class Return(NamedTuple):
    """A repeated six counted from the second start in generated text."""

    start: int
    distance: int
    training: Evidence
    supplied: Evidence


def repeats(whole: Words, offset: int = 0) -> Iterator[tuple[int, Words]]:
    """Inspect each pair exactly when its sixth new position is written."""
    for i in range(max(1, offset - 5), len(whole) - 5):
        for j in range(i - 1, -1, -1):
            if whole[i] == whole[j] and whole[i : i + 6] == whole[j : j + 6]:
                yield i, whole[j : i + 6]


class Training:
    """Look up all training occurrences via a long-lived reader of positions."""

    def __init__(self, reader: Reader) -> None:
        """Use only training files for these lookups."""
        self.source = Console(
            reader.stack, compile_program("free/echo/support", reader.base), reader.base
        )
        self.known: dict[Words, Evidence] = {}

    def test(self, span: Words) -> Evidence:
        """Keep results only within this reader and its own spelling assignments."""
        if span not in self.known:
            answer = self.source.ask(numbers(span)).split()
            if len(answer) != 6 or set(answer) - {"0", "1"}:
                raise ValueError(answer)
            result = Evidence(*(item == "1" for item in answer))
            result.check(len(span) - 6)
            self.known[span] = result
        return self.known[span]


class Supplied:
    """Keep occurrences within paragraph boundaries, including the original prefix."""

    def __init__(self, q: Prompt) -> None:
        """Count only previously given text."""
        self.rows = (*q.earlier, q.prefix)
        self.known: dict[Words, Evidence] = {}

    @cached_property
    def triples(self) -> dict[Words, list[tuple[Words, int]]]:
        """Index a supplied article only if the writer proposes a repeat."""
        out: dict[Words, list[tuple[Words, int]]] = defaultdict(list)
        for row in self.rows:
            for p in range(len(row) - 2):
                out[row[p : p + 3]].append((row, p))
        return out

    def _triple(self, t: Words, d: int) -> bool:
        return any(row[p + d : p + d + 3] == t for row, p in self.triples.get(t, ()))

    def _find(self, span: Words) -> Evidence:
        g = span[:6]
        d = len(span) - 6
        seen = literal = False
        shifts: set[int] = set()
        for row, p in self.triples.get(g[:3], ()):
            if row[p : p + 6] != g:
                continue
            seen = True
            if row[p : p + len(span)] == span:
                literal = True
            for h in range(1, min(32, len(row) - p - 5)):
                if row[p + h : p + h + 6] == g:
                    shifts.add(h)
        halves = self._triple(g[:3], d) and self._triple(g[3:], d)
        return Evidence(
            seen,
            any(h <= 30 for h in shifts),
            d in shifts,
            bool({d - 1, d + 1} & shifts),
            halves,
            literal,
        )

    def test(self, span: Words) -> Evidence:
        """A repeated half can be observed when the whole is unknown."""
        if span not in self.known:
            result = self._find(span)
            result.check(len(span) - 6)
            self.known[span] = result
        return self.known[span]


def inspect(t: Training, h: Supplied, whole: Words, offset: int = 0) -> list[Return]:
    """Each source must support an entire test on its own."""
    return [
        Return(i, len(span) - 6, t.test(span), h.test(span))
        for i, span in repeats(whole, offset)
    ]
