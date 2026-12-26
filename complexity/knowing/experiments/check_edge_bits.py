"""Independent bitset tests for One Bit per Edge for CLIQUE."""

from __future__ import annotations

from functools import cache
from itertools import combinations, product
from math import comb
from random import Random
from typing import TYPE_CHECKING

from .check import equal, require

if TYPE_CHECKING:
    from collections.abc import Callable

type Graph = tuple[int, ...]
type Edge = tuple[int, int]
type Probe = tuple[int, int]
type Reply = tuple[int, int]
type Formula = tuple[tuple[int, int, int], ...] | None
type Jobs = dict[tuple[Probe, Reply], Formula]

YES = ((1, 1, -2), (-1, 2, 2))
NO = ((1, 1, 1), (-1, -1, -1))
ANSWERS = tuple(product(range(2), range(2)))
PAIRS = tuple(combinations(range(4), 2))
CROSS = tuple((i, j) for i, j in PAIRS if i // 2 != j // 2)


def graph(size: int, adjacent: Callable[[int, int], bool]) -> Graph:
    """Encode an undirected graph as a tuple of adjacency masks."""
    rows = [0] * size
    for i, j in combinations(range(size), 2):
        if adjacent(i, j):
            rows[i] |= 1 << j
            rows[j] |= 1 << i
    return tuple(rows)


def clique(rows: Graph, target: int) -> bool:
    """Branch on an independent color class, then recolor the remaining graph."""

    @cache
    def search(pool: int, need: int) -> bool:
        if need <= 0:
            return True
        if pool.bit_count() < need:
            return False
        # Make a greedy coloring. Each class can supply at most one vertex.
        order = []
        rest = pool
        color = 0
        while rest:
            color += 1
            options = rest
            while options:
                bit = options & -options
                v = bit.bit_length() - 1
                order.append((v, color))
                rest ^= bit
                options &= rest & ~rows[v]
        for v, upper in reversed(order):
            if upper < need:
                return False
            pool ^= 1 << v
            if search(pool & rows[v], need - 1):
                return True
        return False

    found = search((1 << len(rows)) - 1, target)
    search.cache_clear()
    return found


def check_solver() -> int:
    """Compare the clique algorithm with exhaustive vertex subsets."""
    count = 0
    for n in range(6):
        edges = tuple(combinations(range(n), 2))
        for mask in range(1 << len(edges)):
            chosen = {e for i, e in enumerate(edges) if mask >> i & 1}
            g = graph(n, lambda x, y, edges=chosen: (x, y) in edges)
            for t in range(n + 2):
                expected = any(
                    all(pair in chosen for pair in combinations(s, 2))
                    for s in combinations(range(n), t)
                )
                equal(clique(g, t), expected)
                count += 1
    return count


def reply(edge: Edge, p: Probe) -> Reply:
    """Read one bit from each endpoint of an ordered pair."""
    return (edge[0] >> p[0] & 1, edge[1] >> p[1] & 1)


def sees(x: int, p: Probe, b: Reply) -> bool:
    """Test whether a vertex meets at least one of two address conditions."""
    return any(x >> i & 1 == v for i, v in zip(p, b, strict=True))


def satisfiable(q: Formula) -> bool:
    """Evaluate a query on each of its four possible assignments."""
    return q is not None and any(
        all(any(bits[abs(t) - 1] == (t > 0) for t in row) for row in q)
        for bits in ANSWERS
    )


def encode(jobs: Jobs, free: set[Edge]) -> tuple[Graph, int]:
    """Two bins of two vertices, guards, and three clause rows per probe."""
    guards = tuple(product(range(2), repeat=4))
    tickets = tuple(product(ANSWERS, range(3), ANSWERS, range(3)))
    m = 4
    stop = m + len(guards)

    def adjacent(i: int, j: int) -> bool:
        if j < m:
            return (i, j) in free and i // 2 != j // 2
        if j < stop:
            a, group, active, token = guards[j - m]
            if i < m:
                return i // 2 != a or bool(active)
            u, g, used, seat = guards[i - m]
            return (a, group) != (u, g) and not (
                used and active and a != u and seat == token
            )
        return ticket_edge(i, j)

    def ticket_edge(i: int, j: int) -> bool:
        p, r, b, k = tickets[j - stop]
        q = jobs[(p, b)]
        if i < m:
            return q is not None and sees(i, p, b)
        if i < stop:
            return True
        h, s, c, other = tickets[i - stop]
        if h != p:
            return True
        if s == r or c != b:
            return False
        # Invalid questions are blocked by data edges. Extra rows are blank.
        return q is None or max(s, r) >= len(q) or q[s][other] != -q[r][k]

    return graph(stop + len(tickets), adjacent), 2 + 4 + 4 * 3


def read_direct(jobs: Jobs, free: set[Edge]) -> bool:
    """Use truth tables for the questions independently of the graph."""
    possible = {p: [b for b in ANSWERS if satisfiable(jobs[(p, b)])] for p in ANSWERS}
    return any(
        all(any(sees(x, p, b) and sees(y, p, b) for b in possible[p]) for p in ANSWERS)
        for x, y in free
    )


def check_reader() -> tuple[int, int]:
    """Check every graph and ordered address pair, plus empty output."""
    count = 0
    answers = 0
    for target in [None, *product(range(4), range(4))]:
        jobs: Jobs = {
            (p, b): YES if target and reply(target, p) == b else NO
            for p in ANSWERS
            for b in ANSWERS
        }
        for mask in range(16):
            free = {e for i, e in enumerate(CROSS) if mask >> i & 1}
            expected = bool(target and tuple(sorted(target)) in free)
            g, t = encode(jobs, free)
            equal((len(g), t), (164, 18))
            equal(read_direct(jobs, free), expected)
            equal(clique(g, t), expected)
            answers += expected
            count += 1
    return count, answers


def check_mixed() -> int:
    """Compare mixed queries with direct evaluation, including invalid jobs."""
    rng = Random(521203)  # ruff: ignore[suspicious-non-cryptographic-random-usage] - repeatable test data
    choices: list[Formula] = [
        YES,
        NO,
        None,
        (),
        ((1, -1, 2),),
        ((-2, -2, -2), (2, 2, 2)),
    ]
    total = 256
    wins = 0
    for _ in range(total):
        jobs: Jobs = {(p, b): rng.choice(choices) for p in ANSWERS for b in ANSWERS}
        free = {edge for edge in CROSS if rng.getrandbits(1)}
        g, t = encode(jobs, free)
        expected = read_direct(jobs, free)
        equal(clique(g, t), expected)
        wins += expected
    require(0 < wins < total)
    return wins


def check_bins(k: int, bins: int) -> int:
    """Maximize retained guard groups over all token claims, including omissions.

    For each bin, any one admissible claim may be repeated in every copy of
    that bin's group. Repeating it creates no new conflicts. A bin with no
    admissible free claim must drop every copy.
    """
    tokens = range((1 << k) - 1)
    count = 0
    for data in product(range(k), repeat=bins):
        # For each set of occupied tokens, retain the best number of guards.
        best = {0: 0}
        for size in data:
            more = dict(best)
            for busy, score in best.items():
                for claim in tokens:
                    if claim.bit_count() >= size and busy & claim == 0:
                        new = busy | claim
                        more[new] = max(score + k, more.get(new, 0))
            best = more
        occupied = sum(data)
        cap = max(best.values())
        require(occupied + cap <= k + k * bins)
        equal(occupied + cap == k + k * bins, occupied == k)
        count += 1
    return count


def check_probes(k: int, width: int) -> int:
    """Test the entire surviving set, including tuples with repeated addresses."""
    cells = range(1 << width)
    probes = list(product(range(width), repeat=k))
    count = 0
    for ids in product(cells, repeat=k):
        kept = set(cells)
        for ps in probes:
            kept = {
                x
                for x in kept
                if any((x ^ y) >> p & 1 == 0 for p, y in zip(ps, ids, strict=True))
            }
        equal(kept, set(ids))
        count += 1
    return count


def check_costs() -> int:
    """Check the integer estimates at both ends of the permitted scale."""
    count = 0
    for u in range(17, 64):
        d = 1 << u
        for n in {0, d // (48 * u * u) - 1}:
            v = d**2 + 8 * d + 48 * u * u * (n + 1)
            t = 2 + 2 * d + 4 * u * u * (n + 1)
            free = comb(d, 2) * d**2
            equal(2 * free + d**3, d**4)
            require(v <= t * t <= 9 * v and t <= v)
            require((comb(v, 2) - free) ** 2 <= 100 * v**3)
            count += 1
    return count


def check_tokens() -> int:
    """Test the alternative guard groups on 64 addresses with a fixed seed."""
    rng = Random(152)  # ruff: ignore[suspicious-non-cryptographic-random-usage] - repeatable test data
    m = 64
    h = 4 * m.bit_length()
    words: list[tuple[int, ...]] = []
    for _ in range(2 * m):
        word = tuple(rng.randrange(32) for _ in range(h))
        if all(
            sum(x == y for x, y in zip(word, old, strict=True)) < h // 4
            for old in words
        ):
            words.append(word)
            if len(words) == m:
                break
    equal(len(words), m)
    count = 0
    slot_count = 2
    for triple in combinations(words, 3):
        missed = sum(len(set(col)) > slot_count for col in zip(*triple, strict=True))
        require(4 * missed > h)
        count += 1
    return count


def check_exclusions() -> int:
    """Use examples of compressions that decide directly. Reject the correct pair."""
    checks = 0
    for target in CROSS:
        tables = [
            {e for j, e in enumerate(CROSS) if mask >> j & 1} for mask in range(16)
        ]
        jobs: Jobs = {
            (p, b): YES if reply(target, p) == b else NO
            for p in ANSWERS
            for b in ANSWERS
        }
        groups: dict[bool, list[set[Edge]]] = {True: [], False: []}
        for table in tables:
            g, t = encode(jobs, table)
            groups[clique(g, t)].append(table)
        for same in groups.values():
            equal(len(same), 8)
            for a, b in combinations(same, 2):
                require(bool(a ^ b) and target not in a ^ b)
                checks += 1
    return checks


def main() -> None:
    """Run all small independent checks."""
    print("Tiny clique solver checks", check_solver())
    print("Empty or singleton cases and positive answers", check_reader())
    print("Mixed queries, positive answers out of 256", check_mixed())
    print(
        "Bin profiles", sum(check_bins(k, n) for k in range(2, 6) for n in range(1, 6))
    )
    print("Probe tuples", sum(check_probes(k, 3) for k in range(2, 5)))
    print("Integer cost checks", check_costs())
    print("Triples with enough distinct colors", check_tokens())
    print("Equal-output exclusions", check_exclusions())


if __name__ == "__main__":
    main()
