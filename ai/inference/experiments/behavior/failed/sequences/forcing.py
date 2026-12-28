"""Decide a Collection question using only comparisons of individual differences."""

from __future__ import annotations

from collections import deque
from itertools import batched, combinations, pairwise, product
from math import gcd
from typing import TYPE_CHECKING, NamedTuple

from ai.inference.experiments.compression.tokens.basis import Fact

if TYPE_CHECKING:
    from collections.abc import Iterator, Sequence

    from ai.inference.experiments.compression.tokens.basis import Basis


class Form(NamedTuple):
    """Equal numbers of positive and negative squared distances, with repetitions."""

    plus: tuple[int, ...]
    minus: tuple[int, ...]

    def value(self, squared: Sequence[int]) -> int:
        """Return a positive value if the anchor favors the left alternative."""
        return sum(squared[i] for i in self.plus) - sum(squared[i] for i in self.minus)

    def reversed(self) -> Form:
        """Exchange the alternatives."""
        return Form(self.minus, self.plus)

    def from_order(self, squared: Sequence[int]) -> int | None:
        """Use the entire Ordering, including comparisons of disjoint differences."""
        left, right = (sorted(squared[i] for i in side) for side in self)
        signs = {(a > b) - (a < b) for a, b in zip(left, right, strict=True)}
        signs.discard(0)
        if len(signs) > 1:
            return None
        return next(iter(signs), 0)


def _edge(n: int, i: int, j: int) -> int:
    # Pairs in lexicographic order, as in tokens.basis.
    a, b = min(i, j), max(i, j)
    return a * (2 * n - a - 1) // 2 + b - a - 1


def comparison(
    n: int,
    anchor: tuple[int, ...],
    left: tuple[int, ...],
    right: tuple[int, ...],
    *,
    raw_gain: bool = False,
) -> Form:
    """Expand the squared distance comparison or the unadjusted phrase gain."""
    members = anchor + left + right
    h, k = len(anchor), len(left)
    if h.bit_count() != 1 or k.bit_count() != 1 or k != len(right):
        raise ValueError("Expected balanced binary trees and equal-sized alternatives")
    if len(set(members)) != len(members) or min(members) < 0 or max(members) >= n:
        raise ValueError("Expected disjoint participants from the given universe")

    def terms(far: tuple[int, ...], near: tuple[int, ...]) -> tuple[int, ...]:
        cross = tuple(_edge(n, i, j) for i, j in product(anchor, far))
        if raw_gain or k == 1:
            return cross
        within = tuple(_edge(n, i, j) for i, j in combinations(near, 2))
        return cross * (k // gcd(h, k)) + within * (h // gcd(h, k))

    return Form(terms(right, left), terms(left, right))


type Edge = tuple[int, int]


def _bundles(h: int, k: int) -> Iterator[tuple[Edge, tuple[Edge, ...]]]:
    """Associate one cross distance with k/h connected internal distances."""
    if h > k:
        return
    if h >= 2:
        # Orient the complete graph on k-1 vertices cyclically. Everyone
        # also points to the last vertex, giving k/2 outgoing edges each.
        for j in range(k - 1):
            edges = [(j, k - 1)]
            edges.extend((j, (j + r) % (k - 1)) for r in range(1, k // 2))
            for i, group in enumerate(batched(edges, k // h)):
                yield (i, j), group
        return

    def path(start: int) -> tuple[Edge, ...]:
        # Neighbor sums mod k alternate between 2*start-1 and 2*start.
        vertices = [start]
        for r in range(1, k // 2):
            vertices.extend(((start - r) % k, (start + r) % k))
        vertices.append((start - k // 2) % k)
        return tuple(pairwise(vertices))

    # Take one spare edge per path. Every path visits every vertex.
    spares = path(k // 2 - 1)
    for j in range(k // 2 - 1):
        yield (0, j), (*path(j), spares[j])


def shortest(h: int, k: int, answer: int) -> list[Fact]:
    """Force a chosen answer for a group of h choosing between two groups of k."""
    if (
        min(h, k) < 1
        or h.bit_count() != 1
        or k.bit_count() != 1
        or h == k == 1
        or answer not in {-1, 0, 1}
    ):
        raise ValueError("Expected balanced groups, a Collection and a ternary answer")
    n = h + 2 * k
    facts = []

    def link(positive: Edge, negative: Edge) -> None:
        a, b = _edge(n, *positive), _edge(n, *negative)
        facts.append(Fact(a, b) if answer < 0 else Fact(b, a, equal=answer == 0))

    def inside(edge: Edge, start: int) -> Edge:
        return start + edge[0], start + edge[1]

    cross = set(product(range(h), range(k)))
    within = set(combinations(range(k), 2))
    for (i, j), group in _bundles(h, k):
        cross.remove((i, j))
        # Hold on to one earlier term incident to each vertex visited.
        parents = {j: ((i, h + j), (i, h + k + j))}
        for a, b in group:
            within.remove((min(a, b), max(a, b)))
            y, z = inside((a, b), h), inside((a, b), h + k)
            py, pz = parents[a] if a in parents else parents[b]
            link(y, py)
            link(pz, z)
            parents.setdefault(a, (y, z))
            parents.setdefault(b, (y, z))

    for i, j in sorted(cross):
        link((i, h + k + j), (i, h + j))
    for a, b in sorted(within):
        bridge = (h + a, h + k + b)
        link(inside((a, b), h), bridge)
        link(bridge, inside((a, b), h + k))
    return facts


class Search(NamedTuple):
    """Either a proof by pairing, or a set of terms with too few partners."""

    pairs: tuple[tuple[int, int], ...] | None
    deficient: tuple[int, ...]


def search(basis: Basis, form: Form) -> Search:
    """Pair each negative term with a provably no smaller positive term."""
    if len(form.plus) != len(form.minus):
        raise ValueError("The two sides must have equal weight")
    owner = [-1] * len(form.plus)

    def augment(start: int) -> tuple[int, ...]:
        pending = deque([start])
        parent = {start: (-1, -1)}
        while pending:
            i = pending.popleft()
            for j, b in enumerate(form.plus):
                old = owner[j]
                if old in parent or basis.compare(form.minus[i], b) not in {-1, 0}:
                    continue
                if old < 0:
                    # Rotate partners backwards along the alternating path.
                    slot = j
                    while i >= 0:
                        owner[slot] = i
                        i, slot = parent[i]
                    return ()
                parent[old] = (i, j)
                pending.append(old)
        # Every possible partner belongs to another visited term.
        # The initial term has no partner, so this set is deficient.
        return tuple(form.minus[k] for k in parent)

    for start in range(len(form.minus)):
        missing = augment(start)
        if missing:
            return Search(None, missing)
    pairs = tuple((form.minus[i], b) for i, b in zip(owner, form.plus, strict=True))
    return Search(pairs, ())


def forced(basis: Basis, form: Form) -> int | None:
    """Return the only possible answer, or None if all three remain possible."""
    pairs = search(basis, form).pairs
    if pairs is not None:
        return int(any(basis.compare(a, b) == -1 for a, b in pairs))
    if search(basis, form.reversed()).pairs is not None:
        return -1
    return None


def _negative(basis: Basis, form: Form) -> list[int]:
    """Turn a failed matching into a Euclidean drawing with negative value."""
    ranks = basis.ranks()
    m, t = len(ranks), len(form.minus)
    offset = min(ranks)
    jump = t * m + 1
    base = (basis.n - 1) * (jump + m)
    subset = search(basis, form).deficient

    def upper(i: int) -> bool:
        return any(basis.compare(j, i) in {-1, 0} for j in subset)

    if sum(upper(i) for i in form.plus) >= len(subset):
        raise ValueError("No negative completion exists")
    return [base + r - offset + jump * upper(i) for i, r in enumerate(ranks)]


def drawings(basis: Basis, form: Form) -> tuple[list[int], list[int], list[int]]:
    """Exhibit left, tied and right completions of an open question."""
    if forced(basis, form) is not None:
        raise ValueError("The answer is forced")
    left = _negative(basis, form.reversed())
    right = _negative(basis, form)
    a, b = form.value(left), -form.value(right)
    tie = [b * x + a * y for x, y in zip(left, right, strict=True)]
    return left, tie, right
