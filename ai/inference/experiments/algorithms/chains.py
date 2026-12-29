"""Two exact indexes for a consistent record of individual Similarity answers.

Vertices are unordered Entity pairs. A path from AB to CD means AB <= CD.
With only individual questions, unrelated pairs admit all three answers.
"""

from __future__ import annotations

type Pair = tuple[int, int]
type Fact = tuple[int, int, int, int]

_FIRST = frozenset({-1})
_TIE = frozenset({0})
_SECOND = frozenset({1})
_ALL = _FIRST | _TIE | _SECOND


def _pair(a: int, b: int) -> Pair:
    return (a, b) if a < b else (b, a)


class Search:
    """Store each comparison and search for paths when a question arrives."""

    def __init__(self, facts: list[Fact]) -> None:
        """Add one edge per preference and both edges per tie."""
        self._edges: dict[Pair, list[Pair]] = {}
        for subject, first, second, answer in facts:
            left = _pair(subject, first)
            right = _pair(subject, second)
            if answer <= 0:
                self._edges.setdefault(left, []).append(right)
            if answer >= 0:
                self._edges.setdefault(right, []).append(left)

    def reachable(self, pair: Pair, other: Pair) -> bool:
        """Check whether a chain implies the first distance is at most the second."""
        start = _pair(*pair)
        goal = _pair(*other)
        if start == goal:
            return True
        pending = [start]
        seen = {start}
        while pending:
            for vertex in self._edges.get(pending.pop(), ()):
                if vertex == goal:
                    return True
                if vertex not in seen:
                    seen.add(vertex)
                    pending.append(vertex)
        return False

    def answer(self, subject: int, first: int, second: int) -> frozenset[int]:
        """Return every possible answer, checking both directions for ties."""
        left = (subject, first)
        right = (subject, second)
        forward = self.reachable(left, right)
        backward = self.reachable(right, left)
        if forward:
            return _TIE if backward else _FIRST
        return _SECOND if backward else _ALL


def _contract_ties(facts: list[Fact]) -> dict[Pair, Pair]:
    """Choose one representative for each component of the tie edges."""
    parent: dict[Pair, Pair] = {}

    def find(pair: Pair) -> Pair:
        parent.setdefault(pair, pair)
        while pair != parent[pair]:
            parent[pair] = parent[parent[pair]]
            pair = parent[pair]
        return pair

    for subject, first, second, answer in facts:
        if answer == 0:
            left = find(_pair(subject, first))
            right = find(_pair(subject, second))
            parent[left] = right
    for pair in parent:
        parent[pair] = find(pair)
    return parent


class Closure:
    """Compute all reachable vertices once, as one bitset per tie class."""

    def __init__(self, facts: list[Fact]) -> None:
        """Visit longer distances first so each successor's bitset is ready."""
        representatives = _contract_ties(facts)
        predecessors: dict[Pair, list[Pair]] = {}
        remaining: dict[Pair, int] = {}
        for subject, first, second, answer in facts:
            if answer == 0:
                continue
            left = _pair(subject, first)
            right = _pair(subject, second)
            if answer > 0:
                left, right = right, left
            shorter = representatives.get(left, left)
            longer = representatives.get(right, right)
            predecessors.setdefault(longer, []).append(shorter)
            remaining[shorter] = remaining.get(shorter, 0) + 1
            remaining.setdefault(longer, 0)

        # Start at sinks. Each bit denotes a strictly longer distance.
        pending = [pair for pair, count in remaining.items() if count == 0]
        self._index: dict[Pair, int] = {}
        self._bits: list[int] = []
        bits: dict[Pair, int] = {}
        while pending:
            pair = pending.pop()
            index = len(self._bits)
            self._index[pair] = index
            mask = bits.pop(pair, 0)
            self._bits.append(mask)
            if pair not in predecessors:
                continue
            mask |= 1 << index
            for shorter in predecessors[pair]:
                bits[shorter] = bits.get(shorter, 0) | mask
                remaining[shorter] -= 1
                if not remaining[shorter]:
                    pending.append(shorter)

        # A class without any strict edges still determines equalities.
        for pair, representative in representatives.items():
            if representative not in self._index:
                self._index[representative] = len(self._bits)
                self._bits.append(0)
            self._index[pair] = self._index[representative]

    def class_id(self, pair: Pair) -> int | None:
        """Return the tie class in reverse topological order, or None if unseen."""
        return self._index.get(_pair(*pair))

    def reachable(self, pair: Pair, other: Pair) -> bool:
        """Check reflexivity, class membership, then the precomputed bit."""
        start = _pair(*pair)
        goal = _pair(*other)
        if start == goal:
            return True
        i = self._index.get(start)
        j = self._index.get(goal)
        if i is None or j is None:
            return False
        return i == j or (i > j and bool((self._bits[i] >> j) & 1))

    def answer(self, subject: int, first: int, second: int) -> frozenset[int]:
        """Use the reverse topological order to check at most one bit."""
        i = self._index.get(_pair(subject, first))
        j = self._index.get(_pair(subject, second))
        if i is None or j is None:
            return _ALL
        if i == j:
            return _TIE
        if i > j:
            return _FIRST if (self._bits[i] >> j) & 1 else _ALL
        return _SECOND if (self._bits[j] >> i) & 1 else _ALL
