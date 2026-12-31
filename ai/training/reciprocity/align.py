"""Align witnessed rows recursively without adding predictions to the observations."""

from __future__ import annotations

from collections import Counter, defaultdict
from itertools import combinations, pairwise, product
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

type Pair = tuple[str, str]
type Index = defaultdict[str, dict[str, Counter[str]]]
type Shared = defaultdict[Pair, list[Pair]]
# A literal frame shared by both Masses, then their respective second frames.
type Proofs = dict[Pair, tuple[Pair, Pair, Pair]]
type Links = defaultdict[str, set[str]]


def ordered(x: str, y: str) -> Pair:
    """Use a canonical orientation for a symmetric Similarity hypothesis."""
    return (x, y) if x < y else (y, x)


class Matrix:
    """Occupants of the columns at ±1 and of the joint slot in L _ R."""

    def __init__(self, sentences: Iterable[str]) -> None:
        """Count each observed position, retaining punctuation and direction."""
        self.uses: Counter[str] = Counter()
        self.after: defaultdict[str, Counter[str]] = defaultdict(Counter)
        self.before: defaultdict[str, Counter[str]] = defaultdict(Counter)
        self.frames: defaultdict[Pair, Counter[str]] = defaultdict(Counter)
        for line in sentences:
            words = line.casefold().split()
            self.uses.update(words)
            for x, y in pairwise(words):
                self.after[x][y] += 1
                self.before[y][x] += 1
            for left, middle, right in zip(words, words[1:], words[2:], strict=False):
                self.frames[(left, right)][middle] += 1

    def common(self, x: str, y: str) -> tuple[int, int]:
        """Count origins shared on the left and on the right separately."""
        return len(self.before[x].keys() & self.before[y].keys()), len(
            self.after[x].keys() & self.after[y].keys()
        )

    def overlap(self, x: str, y: str) -> bool:
        """Require one eighth of each Mass's signed columns to coincide."""
        left, right = self.before, self.after
        shared = sum(self.common(x, y))
        return 8 * shared >= max(
            len(left[x]) + len(right[x]), len(left[y]) + len(right[y])
        )


def narrow(matrix: Matrix, *, guarded: bool) -> tuple[Shared, Index, Index]:
    """Index narrow frames in both directions and find literal shared slots."""
    by_left: Index = defaultdict(dict)
    by_right: Index = defaultdict(dict)
    shared: Shared = defaultdict(list)
    for (left, right), occupants in matrix.frames.items():
        if left == right or len(occupants) > 5:
            continue
        by_left[left][right] = by_right[right][left] = occupants
        for x, y in combinations(filter(str.isalpha, occupants), 2):
            if not guarded or matrix.overlap(x, y):
                shared[ordered(x, y)].append((left, right))
    return shared, by_left, by_right


def realign(
    index: Index, layer: Proofs, *, left: bool
) -> Iterator[tuple[Pair, Pair, Pair]]:
    """Match two narrow frames at the unchanged endpoint and align the other."""
    for a, b in sorted(layer):
        for c in sorted(index[a].keys() & index[b].keys()):
            frames = ((a, c), (b, c)) if left else ((c, a), (c, b))
            yield from (
                (occupants, *frames) for occupants in product(index[a][c], index[b][c])
            )


def derive(shared: Shared, by_left: Index, by_right: Index) -> Iterator[Proofs]:
    """Each proof needs two disjoint frames. Only the second may use a prior link."""
    layer: Proofs = {}
    for link, frames in shared.items():
        for first, second in combinations(frames, 2):
            if set(first).isdisjoint(second):
                layer[link] = (first, second, second)
                break

    known: set[Pair] = set()
    while layer:
        yield layer
        known.update(layer)
        added: Proofs = {}
        for index in (by_left, by_right):
            for (x, y), fx, fy in realign(index, layer, left=index is by_left):
                link = ordered(x, y)
                if link not in shared or link in known or link in added:
                    continue
                for first in shared[link]:
                    if set(first).isdisjoint((*fx, *fy)):
                        added[link] = (first, fx, fy) if x < y else (first, fy, fx)
                        break
        layer = added


def neighbors(pairs: Iterable[Pair]) -> Links:
    """Permit alignment in either direction, without assuming transitivity."""
    links: Links = defaultdict(set)
    for x, y in pairs:
        links[x].add(y)
        links[y].add(x)
    return links


def origins(matrix: Matrix, frame: Pair, links: Links) -> Iterator[Counter[str]]:
    """Each set of fills comes from one substitution in one observed row."""
    left, right = frame
    for alt in links.get(left, ()):
        if (alt, right) in matrix.frames:
            yield matrix.frames[(alt, right)]
    for alt in links.get(right, ()):
        if (left, alt) in matrix.frames:
            yield matrix.frames[(left, alt)]


def centers(matrix: Matrix, frame: Pair, links: Links) -> Iterator[set[str]]:
    """Substitute a partner of a filler observed between these exact origins."""
    for alt in matrix.frames.get(frame, ()):
        if alt in links:
            yield links[alt]
