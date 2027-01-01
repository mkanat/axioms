"""Align supplied tokens at zero and compare observed sets of positions."""

from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
from typing import TYPE_CHECKING

from ai.training.voynich.construct.columns import part

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.voynich.construct.conditional.corpus import Docs

OFFSETS = (-2, -1, 1, 2)
METHODS = ("immediate", "literal", "cartesian", "shuffled", "joint")
type Position = tuple[int, str]
type Pairs = set[tuple[int, str, str]]
type Columns = tuple[list[str | None], ...]
type Scores = tuple[Fraction, ...]


def order(name: str) -> bytes:
    """Set a reproducible order without looking at scores or grades."""
    return sha256(name.encode()).digest()


def contexts(docs: Docs, eligible: set[str]) -> dict[str, Columns]:
    """Keep one aligned row per occurrence, marking gaps beyond either boundary."""
    result: dict[str, Columns] = defaultdict(lambda: tuple([] for _ in OFFSETS))
    for doc in docs.values():
        for row in doc:
            for i, word in enumerate(row):
                if word in eligible:
                    for d, col in zip(OFFSETS, result[word], strict=True):
                        col.append(row[i + d] if 0 <= i + d < len(row) else None)
    return result


def witnessed(columns: Columns) -> Pairs:
    """Use the offset pair index to keep the order and separation of the two origins."""
    return {
        (index, x, y)
        for index, (left, right) in enumerate(combinations(columns, 2))
        for x, y in zip(left, right, strict=True)
        if x is not None and y is not None
    }


def shuffled(word: str, columns: Columns) -> Columns:
    """Break only which positions were observed together, preserving every column."""
    return tuple(
        [
            col[i]
            for i in sorted(range(len(col)), key=lambda i: order(f"{word}/{j}/{i}"))
        ]
        for j, col in enumerate(columns)
    )


def products(counts: list[int]) -> int:
    """Count pairs from distinct columns without constructing the Cartesian sets."""
    return sum(a * b for a, b in combinations(counts, 2))


def overlap(common: int, total: int) -> Fraction:
    """Compare distinct sets by intersection over union, with zero for no evidence."""
    return Fraction(common, total - common) if common else Fraction(0)


@dataclass(slots=True)
class Positions:
    """Observed columns and their pairings with and without occurrence identity."""

    columns: tuple[set[str], ...]
    immediate: set[Position]
    size: int
    cartesian: int
    pairs: tuple[Pairs, ...]
    count: int

    @classmethod
    def learn(cls, word: str, a: Columns, b: Columns) -> Positions:
        """Keep separate joint sets for the disjoint document halves as well."""
        both = tuple(x + y for x, y in zip(a, b, strict=True))
        columns = tuple({w for w in col if w is not None} for col in both)
        immediate = {
            (d, w)
            for d, col in zip(OFFSETS, columns, strict=True)
            if abs(d) == 1
            for w in col
        }
        lengths = list(map(len, columns))
        left, right = witnessed(a), witnessed(b)
        return cls(
            columns,
            immediate,
            sum(lengths),
            products(lengths),
            (witnessed(shuffled(word, both)), left | right, left, right),
            len(both[0]),
        )

    def compare(self, other: Positions, immediate: Fraction) -> Scores:
        """Keep every score exact, including both reduced comparisons."""
        common = [len(x & y) for x, y in zip(self.columns, other.columns, strict=True)]
        return (
            immediate,
            overlap(sum(common), self.size + other.size),
            overlap(products(common), self.cartesian + other.cartesian),
            *(
                overlap(len(x & y), len(x) + len(y))
                for x, y in zip(self.pairs, other.pairs, strict=True)
            ),
        )


def learn(docs: Docs, minimum: int) -> dict[str, Positions]:
    """Choose the vocabulary on all training documents before splitting."""
    counts = Counter(w for doc in docs.values() for row in doc for w in row)
    # The foldout has three names in the transcription. Keep those pages together.
    groups: dict[str, list[str]] = defaultdict(list)
    for name in docs:
        groups["f85" if name in {"f85", "fRos", "f86"} else name].append(name)
    names = sorted(groups, key=order)
    eligible = {w for w, n in counts.items() if n >= minimum}
    a, b = (
        contexts(
            {name: docs[name] for group in names[i::2] for name in groups[group]},
            eligible,
        )
        for i in range(2)
    )
    return {w: Positions.learn(w, a[w], b[w]) for w in sorted(eligible, key=order)}


def levels(x: str, y: str, immediate: Fraction, count: int) -> tuple[int, int, int]:
    """Match alternatives on overlap, number of matching ends and count band."""
    return (
        int(immediate * 20),
        sum(part(x, d) == part(y, d) for d in (-1, 1)),
        count.bit_length(),
    )


def comparisons(
    model: dict[str, Positions], limit: int | None
) -> Iterator[tuple[str, dict[str, Scores]]]:
    """Choose a shared column per target, then score all its eligible alternatives."""
    inverse: dict[Position, list[str]] = defaultdict(list)
    for w, r in model.items():
        for p in r.immediate:
            inverse[p].append(w)
    for x, row in model.items():
        if not row.immediate:
            continue
        anchor = min(row.immediate, key=lambda p: (-len(inverse[p]), p))
        candidates = {}
        for y in inverse[anchor]:
            if x != y:
                other = model[y].immediate
                common = len(row.immediate & other)
                if common >= 2:
                    candidates[y] = overlap(common, len(row.immediate) + len(other))
        if limit and len(candidates) > limit:
            cutoff = sorted(candidates.values(), reverse=True)[limit - 1]
            candidates = {y: v for y, v in candidates.items() if v >= cutoff}
        yield x, {y: row.compare(model[y], v) for y, v in candidates.items()}
