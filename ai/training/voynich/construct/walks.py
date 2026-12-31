"""Enumerate complete lines with explicit Start and End witnesses."""

from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass, field
from fractions import Fraction
from heapq import heapify, heappop, heappush
from typing import TYPE_CHECKING

from .data import LIMIT, START

if TYPE_CHECKING:
    from .data import Edge, Line, Ranking, Text

type State = tuple[str, int, bool]
type Path = tuple[int, Line]
type Choice = tuple[int, str, int, bool]
type Arcs = dict[str, dict[str, int]]


def edges(ranked: Ranking) -> set[Edge]:
    """Recover pairs of whole words."""
    result = set()
    for _, out in ranked:
        x, y = out.split()
        result.add((x, y))
    return result


@dataclass
class Stream:
    """One heap per suffix question. Its children can be shared across starts."""

    heap: list[Choice] = field(default_factory=list)
    paths: list[Path] = field(default_factory=list)
    previous: Choice | None = None


class Walks:
    """A finite collection of line lengths and a recursive directed join."""

    def __init__(self, text: Text, links: set[Edge], require: set[Edge]) -> None:
        """Treat a proposed link as one permission, never as multiple observations."""
        self.text = text
        if not require <= links or links & text.pairs.keys():
            raise ValueError("New links must be absent from observations")
        self.required = require
        self.arcs: Arcs = defaultdict(dict)
        for (x, y), count in text.pairs.items():
            self.arcs[x][y] = count
        for x, y in links:
            self.arcs[x][y] = 1
        self.arcs[START] = dict(text.begins)
        self.bounds: list[tuple[dict[str, int], dict[str, int]]] = [
            (dict(text.ends), {})
        ]
        self.streams: dict[State, Stream] = {}

    def extend(self, n: int) -> None:
        """Exact best completion at each remaining length with and without a required join."""
        while len(self.bounds) <= n:
            best, needed = self.bounds[-1]
            free: dict[str, int] = {}
            constrained: dict[str, int] = {}
            for x, links in self.arcs.items():
                a = b = 0
                for y, count in links.items():
                    possible = count * best.get(y, 0)
                    a = max(a, possible)
                    if self.required:
                        b = max(
                            b,
                            possible
                            if (x, y) in self.required
                            else count * needed.get(y, 0),
                        )
                if a:
                    free[x] = a
                if b:
                    constrained[x] = b
            self.bounds.append((free, constrained))

    def _new(self, state: State) -> Stream:
        """Merge one stream per possible first word in the suffix."""
        word, n, need = state
        heap: list[Choice] = []
        for y, count in self.arcs[word].items():
            rest = need and (word, y) not in self.required
            score = self.bounds[n - 1][rest].get(y, 0)
            if score:
                heap.append((-count * score, y, 0, rest))
        heapify(heap)
        return Stream(heap)

    def _path(self, state: State, rank: int) -> Path | None:
        """Return a zero-based ranked completion. All lengths strictly decrease."""
        word, n, need = state
        if not n:
            return (
                (self.text.ends[word], ())
                if not rank and not need and word in self.text.ends
                else None
            )
        if state not in self.streams:
            self.streams[state] = self._new(state)
        stream = self.streams[state]
        while rank >= len(stream.paths):
            if stream.previous is not None:
                _, y, i, rest = stream.previous
                stream.previous = None
                further = self._path((y, n - 1, rest), i + 1)
                if further:
                    heappush(
                        stream.heap, (-self.arcs[word][y] * further[0], y, i + 1, rest)
                    )
            if not stream.heap:
                return None
            stream.previous = heappop(stream.heap)
            negative, y, i, rest = stream.previous
            child = self._path((y, n - 1, rest), i)
            if not child or -negative != self.arcs[word][y] * child[0]:
                raise ValueError("Missing witness for a ranked suffix")
            stream.paths.append((-negative, (y, *child[1])))
        return stream.paths[rank]

    def ranked(self, limit: int = LIMIT) -> Ranking:
        """Interleave lengths by their training frequencies, excluding known lines."""
        lengths = self.text.lengths
        self.extend(max(lengths, default=0))
        known = set(self.text.rows)
        heap = [(Fraction(-n), k) for k, n in lengths.items() if k >= 3]
        heapify(heap)
        offered: Counter[int] = Counter()
        indices: Counter[int] = Counter()
        chosen: Ranking = []
        while heap and len(chosen) < limit:
            _, size = heappop(heap)
            while (
                item := self._path((START, size, bool(self.required)), indices[size])
            ) is not None:
                indices[size] += 1
                strength, row = item
                if row not in known:
                    chosen.append((strength, " ".join(row)))
                    offered[size] += 1
                    heappush(heap, (Fraction(-lengths[size], offered[size] + 1), size))
                    break
        return chosen

    def sizes(self, *, placed: bool) -> dict[int, int]:
        """Count distinct lines including training, regardless of ranking requirements."""
        result: dict[int, int] = {}
        for length in sorted(self.text.lengths):
            if length < 3:
                continue
            current: dict[str, int] = {START: 1}
            for i in range(length):
                nxt: dict[str, int] = defaultdict(int)
                for x, n in current.items():
                    for y in self.arcs.get(x, {}):
                        if not placed or (
                            (i, y) in self.text.before
                            and (length - i - 1, y) in self.text.after
                        ):
                            nxt[y] += n
                current = nxt
            result[length] = sum(n for x, n in current.items() if x in self.text.ends)
        return result

    def accepts(self, row: Line, *, placed: bool) -> bool:
        """Check the same language counted by sizes."""
        if (
            len(row) < 3
            or len(row) not in self.text.lengths
            or row[-1] not in self.text.ends
        ):
            return False
        x = START
        for i, y in enumerate(row):
            if y not in self.arcs.get(x, {}):
                return False
            if placed and (
                (i, y) not in self.text.before
                or (len(row) - i - 1, y) not in self.text.after
            ):
                return False
            x = y
        return True
