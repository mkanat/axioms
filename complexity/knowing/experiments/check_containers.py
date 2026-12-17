"""Exercise the effective container argument and its k-SAT obstructions.

These are finite replay checks. The examples deliberately use small
degree scales so the search actually encounters nonempty links.
"""

from __future__ import annotations

from collections import Counter
from fractions import Fraction
from functools import lru_cache
from itertools import combinations
from typing import TYPE_CHECKING

from .check import equal, require
from .check_sat_bits import signs, violations

if TYPE_CHECKING:
    from collections.abc import Iterator

    from .check_sat_bits import Support


type Edges = list[frozenset[int]]


def degrees(edges: Edges) -> Counter[int]:
    """Count multiplicities in the current multihypergraph."""
    return Counter(x for e in edges for x in e)


def container(
    m: int, edges: Edges, answer: set[int], b: int
) -> tuple[set[int], set[int]]:
    """Use a single set of recorded vertices for all phases and levels."""
    live = set(range(m))
    record: set[int] = set()
    degree = max(degrees(edges).values())
    r = len(edges[0])

    def shrink(graph: Edges, degree: Fraction, a: Fraction) -> set[int]:
        """Return a nonempty set of vertices to discard from the current set."""
        require(graph)
        if len(graph[0]) == 1:
            return set(degrees(graph))
        cap = degree / b**4
        limit = a * m / (8 * b)
        queries: set[int] = set()
        saturated: set[int] = set()
        links: Edges = []
        while len(queries) < limit and len(saturated) < limit:
            left = [e for e in graph if e.isdisjoint(queries | saturated)]
            require(left)
            score = degrees(left)
            x = min(live, key=lambda v: (-score[v], v))
            queries.add(x)
            if x in answer:
                record.add(x)
                links.extend(e - {x} for e in left if x in e)
                saturated = {v for v, w in degrees(links).items() if w >= cap}
        if len(queries) >= limit and queries - answer:
            return queries - answer
        return shrink(links, cap, a / (8 * r))

    remaining = edges
    while len(remaining) * b >= m * degree:
        remove = shrink(remaining, Fraction(degree), Fraction(1))
        require(remove <= live and remove and not remove & answer)
        live -= remove
        remaining = [e for e in remaining if e <= live]
    return live, record


def subsets(m: int) -> Iterator[set[int]]:
    """Enumerate independent-set candidates."""
    for a in range(1 << m):
        yield {i for i in range(m) if a >> i & 1}


def check_replay() -> None:
    """Compare the entire result on I to the result on its recorded subset."""
    residues = 3
    trials = reduced = marked = 0
    for r in (2, 3, 4):
        m = 9
        for variant in range(5):
            edges = [
                frozenset(t)
                for t in combinations(range(m), r)
                for _ in range((sum(t) + variant) % 4)
                if (variant + 1) * sum(t) % 5 < residues
            ]
            for independent in subsets(m):
                if any(e <= independent for e in edges):
                    continue
                for b in (2 * r, 8 * r, 128 * r):
                    c, s = container(m, edges, independent, b)
                    require(s <= independent <= c)
                    equal(container(m, edges, s, b), (c, s))
                    trials += 1
                    reduced += int(len(c) < m)
                    marked += int(bool(s))
    require(reduced and marked)
    print(f"{trials} replays, {reduced} shrinkages, {marked} nonempty records")


def clone(c: Support, at: set[int], variables: int) -> Support:
    """Use primed copies of the indicated variables."""
    return tuple(
        i + (variables if i > 0 else -variables) if abs(i) in at else i for i in c
    )


def differs(c: Support, d: Support) -> set[int]:
    """Find shared variables with opposite signs."""
    return {abs(i) for i in c if -i in d}


@lru_cache(maxsize=8192)
def mask(c: Support, variables: int) -> int:
    """Cache assignment masks for repeated comparisons."""
    return violations(c, variables)


def redundant(
    c: Support, others: list[Support], variables: int, *, simple: bool
) -> None:
    """Check that forbidding c changes no assignment after the other exclusions."""
    if simple:
        require(len({frozenset(map(abs, d)) for d in (c, *others)}) == 1 + len(others))
    exclude = 0
    for d in others:
        exclude |= mask(d, 2 * variables)
    equal(mask(c, 2 * variables) & ~exclude, 0)


def check_doubling() -> None:
    """Check the small nonminimal subfamilies in the two blowups."""
    pairs = triangles = 0
    for k in (2, 3, 4):
        x = tuple(range(1, k + 1))
        for f, g in combinations(signs(x), 2):
            swap = differs(f, g)
            redundant(
                f,
                [clone(f, {i}, k) for i in swap] + [clone(g, swap, k)],
                k,
                simple=len(swap) > 1,
            )
            pairs += 1
        for center in signs(x):
            for side in signs((*x[1:], k + 1)):
                for tail in signs(x[:-1]):
                    head = (*tail, -side[-1])
                    others = [clone(center, {i}, k + 1) for i in x]
                    others.extend(
                        clone(t, differs(center, t), k + 1) for t in (side, head)
                    )
                    redundant(center, others, k + 1, simple=True)
                    triangles += 1
    print(f"{pairs} pairs and {triangles} signed triangles")


def check_links() -> None:
    """Maximize allowable directed edges for every underlying graph."""
    graph_width = 2
    tested = 0
    for k, n in ((2, 6), (3, 5)):
        supports = tuple(combinations(range(n), k))
        for index in subsets(len(supports)):
            edges = {frozenset(supports[i]) for i in index}
            directed = 0
            for e in edges:
                for head in e:
                    if not any(
                        e - {head} | {x} in edges and e - {t} | {x} in edges
                        for x in set(range(n)) - e
                        for t in e - {head}
                    ):
                        directed += 1
                        break
            if k == graph_width:
                require(2 * (len(edges) + directed) <= n**2)
            else:
                require(2 * (3 * len(edges) + 2 * directed) <= n**3)
            tested += 1
    print(f"{tested} underlying graphs and hypergraphs")


if __name__ == "__main__":
    check_replay()
    check_doubling()
    check_links()
