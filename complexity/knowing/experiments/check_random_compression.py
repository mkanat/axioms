"""Finite checks for randomized compression of SAT and CLIQUE.

Use direct Walsh tests on four bits, tiny enough to enumerate all masks.
Use the actual correlated sampler on a separate two-coordinate alphabet.
"""

from __future__ import annotations

from itertools import combinations, product

from .against_sat import solve
from .books import Formula
from .check import equal, require
from .check_edge_bits import clique, graph

type Edge = tuple[int, ...]
type Board = tuple[tuple[Edge, ...], ...]
WORDS = tuple(combinations(range(4), 2))[:4]
PAYLOADS = range(16)
GRAPH = 2
TRIPLE = 3


def macro(h: int) -> tuple[int, ...]:
    """Use distances 4 and 2, or 6 and 4, within and across the two groups."""
    if h == GRAPH:
        return (0, 15, 3, 12)
    equal(h, TRIPLE)
    return tuple(
        sum(
            1 << (3 * i + j)
            for i, j in product(range(3), repeat=2)
            if (i, j)[side] == label
        )
        for side, label in product(range(2), range(3))
    )


def blocks(h: int) -> Board:
    """Use a common third vertex across each matching for width three."""
    per = 8 + h - GRAPH
    return tuple(
        tuple((s + i, s + 4 + (i ^ 3), *range(s + 8, s + per)) for i in range(4))
        for s in (0, per)
    )


def from_geometry(h: int) -> set[Edge]:
    """Recompute every variable edge from just the two distance tests."""
    labels = macro(h)
    bound = 3 if h == GRAPH else 5
    bins = [
        (label, i)
        for j, label in enumerate(labels)
        for i in range(1 if j % h == GRAPH else 4)
    ]
    return {
        e
        for e in combinations(range(len(bins)), h)
        if all(
            (bins[a][0] ^ bins[b][0]).bit_count() >= bound
            for a, b in combinations(e, 2)
        )
        and (bins[e[0]][1] ^ bins[e[1]][1]).bit_count() == GRAPH
    }


def switches(b: Board, x: int) -> set[Edge]:
    """Encode two independent two-bit words at constant weight."""
    return {row[i] for j, row in enumerate(b) for i in WORDS[(x >> (2 * j)) & 3]}


def selected(b: Board, x: int) -> set[int]:
    """Choose all endpoints of the requested positions."""
    return set().union(*switches(b, x))


def parity(x: int, mask: int) -> bool:
    """Use every linear functional, including the zero functional."""
    return bool((x & mask).bit_count() & 1)


def graph_test(x: int, mask: int) -> bool:
    """Put one real vertex and one dummy in each bin, plus a single choice bin."""
    b = blocks(GRAPH)
    n = len(set().union(*from_geometry(GRAPH)))
    missing = from_geometry(GRAPH) - switches(b, x)
    allowed = [selected(b, y) for y in PAYLOADS if parity(y, mask)]

    def adjacent(i: int, j: int) -> bool:
        if i >= 2 * n:
            return False
        if j >= 2 * n:
            return (i % n in allowed[j - 2 * n]) == (i < n)
        return (i % n != j % n) and (i, j) not in missing

    # Keep the variable pairs in the first n vertices even for an empty request.
    rows = graph(2 * n + len(allowed), adjacent)
    return clique(rows, n + 1)


def formula_test(x: int, mask: int) -> bool:
    """Encode the addresses in two halves, then force the requested variables."""
    b = blocks(TRIPLE)
    n = len(set().union(*from_geometry(TRIPLE)))
    missing = from_geometry(TRIPLE) - switches(b, x)
    # A four-bit register names a proposed payload.
    rows = [tuple(-i - 1 for i in e) for e in missing]
    last = n

    def fresh() -> int:
        nonlocal last
        last += 1
        return last

    bits = [fresh() for _ in range(4)]
    for y in PAYLOADS:
        row = tuple(-a if y >> i & 1 else a for i, a in enumerate(bits))
        if not parity(y, mask):
            u = fresh()
            rows.extend([(*row[:2], u), (-u, *row[2:])])
            continue
        left, right = fresh(), fresh()
        rows.extend([(*row[:2], left), (*row[2:], right)])
        both = fresh()
        rows.append((-left, -right, both))
        for i in selected(b, y):
            # A separate output position, with five high and four low options.
            large = [fresh() for _ in range((n + 3) // 4)]
            small = [fresh() for _ in range(4)]
            rows.extend([(-both, large[i // 4]), (-both, small[i % 4])])
            rows.extend((-large[j // 4], -small[j % 4], j + 1) for j in range(n))
    formula = Formula.padded(last, rows)
    return solve(formula, formula.free)


def check_reading() -> None:
    """Test every possible substitution and both complete decisions."""
    swaps = 0
    for h in (GRAPH, TRIPLE):
        b = blocks(h)
        equal(from_geometry(h), set().union(*b))
        for x, y in product(PAYLOADS, repeat=2):
            off = from_geometry(h) - switches(b, x)
            good = not (set(combinations(sorted(selected(b, y)), h)) & off)
            equal(good, x == y)
            swaps += 1
    for x, m in product(PAYLOADS, repeat=2):
        equal(graph_test(x, m), parity(x, m))
        equal(formula_test(x, m), parity(x, m))
    print("Weight checks", swaps, "CLIQUE and 3-SAT", len(PAYLOADS) ** 2, "each")


def conditional(z: int) -> list[int]:
    """Eight equiprobable slots for the conditional law of one coordinate."""
    return [a for a in range(4) for _ in range(1 + (a & 1 == z) + (a >> 1 == z))]


def check_sampler() -> None:
    """Check every subset, including both orientations and repeated endpoints."""
    n = 16
    count = [0] * (1 << n)
    marginal = [0] * n
    tapes = 0
    for z, w in product(range(2), repeat=2):
        table = [4 * x + y for x, y in product(conditional(z), conditional(w))]
        equal(len(table), 64)
        for x in table:
            marginal[x] += 1
        # Pairwise independence suffices. The three draws satisfy a parity constraint.
        for a, b in product(range(len(table)), repeat=2):
            count[(1 << table[a]) | (1 << table[b]) | (1 << table[a ^ b])] += 1
            tapes += 1
    equal(marginal, [16] * n)
    # Accumulate all multisets contained in a given complement.
    for i in range(n):
        for s in range(1 << n):
            if s >> i & 1:
                count[s] += count[s ^ (1 << i)]
    equal(count[-1], tapes)
    worst = max(3 * (n - s.bit_count()) ** 2 * lost for s, lost in enumerate(count))
    require(worst <= n * n * tapes)
    print(
        "Sampler",
        tapes,
        "tapes",
        len(count),
        "sets",
        "maximum ratio",
        worst,
        "/",
        n * n * tapes,
    )


def check_channels() -> None:
    """Exhaust maps on four inputs and one coin, including all decoders."""
    n = 4
    tapes = n * 2
    maps = 0
    cases = 0
    for output in product(range(3), repeat=tapes):
        groups = [tuple(i for i, w in enumerate(output) if w == j) for j in range(3)]
        groups.append(tuple(range(tapes)))
        energy = [0] * len(groups)
        for test in range(n):
            yes = [parity(i // 2, test) for i in range(tapes)]
            score = overlap = 0
            for j, group in enumerate(groups):
                pos = sum(yes[i] for i in group)
                mark = 2 * pos - len(group)
                energy[j] += mark**2
                score += abs(mark)
                overlap += min(pos, len(group) - pos)
            equal(score + 2 * overlap, 2 * tapes)
            for decoder in range(8):
                hits = [
                    (decoder >> output[2 * x] & 1) + (decoder >> output[2 * x + 1] & 1)
                    for x in range(n)
                ]
                high = min((v for x, v in enumerate(hits) if yes[2 * x]), default=2)
                low = max((v for x, v in enumerate(hits) if not yes[2 * x]), default=0)
                require((high - low) * n <= score)
                cases += 1
        for group, actual in zip(groups, energy, strict=True):
            equal(
                actual, n * sum((i // 2 == j // 2) for i, j in product(group, repeat=2))
            )
        maps += 1
    print("Channels", maps, "decoder checks", cases)


if __name__ == "__main__":
    check_reading()
    check_sampler()
    check_channels()
