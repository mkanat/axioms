"""Independent finite tests for the two graph codes, including adversarial ties."""

from __future__ import annotations

import argparse
from collections import Counter
from itertools import combinations_with_replacement, pairwise, product
from math import comb, factorial, prod
from random import Random
from typing import TYPE_CHECKING

from .codec import Scale, compress, decompress, level, messages, receive, send
from .digits import ones, require
from .exceptional import capacity, histogram_at, histogram_index
from .matrix import independent, mirror, permute, residual, unpack, upper
from .palette import BLOCKS, Tree, bad, colors, damp, histograms, sample_size
from .profiles import Book
from .regular import Regular, order

if TYPE_CHECKING:
    from .palette import Graph, Histogram


def equal(actual: object, expected: object) -> None:
    """Keep comparison checks active under python -O."""
    if actual != expected:
        raise AssertionError("Disagreement between independent computations")


def multiplicity(h: Histogram) -> int:
    """Count the words with these color counts."""
    return factorial(sum(h)) // prod(factorial(n) for n in h)


def check_profiles() -> int:
    """Enumerate actual rows and verify index coverage and inverse decoding."""
    total = 0
    for sizes in [(), (0,), (1, 2), (1, 0, 1, 2), (3, 1)]:
        choices = list(product(*(range(1 << size) for size in sizes)))
        for m, strict in product(range(4), (False, True)):
            book = Book(sizes, m, strict=strict)
            found = set()
            for rows in product(choices, repeat=m):
                p = [tuple(x.bit_count() for x in row) for row in rows]
                if any(x > y or (strict and x == y) for x, y in pairwise(p)):
                    continue
                digit = book.encode(list(rows))
                found.add(digit.value)
                equal(book.decode(digit.value), list(rows))
                total += 1
            equal(found, set(range(book.size)))
    return total


def check_levels(n: int, k: int) -> int:
    """Compare the tree with the actual parity colors of every n-vertex graph."""
    fiber: Counter[tuple[int, ...]] = Counter()
    masks = upper(n)
    for index in range(1 << comb(n, 2)):
        rows = tuple(mirror(unpack(index, masks)))
        fiber[colors(rows, k)] += 1
    tree = Tree(n, k, packing=False)
    count = 0
    for v in product(range(1 << k), repeat=n):
        path = list(histograms(v, k))
        if bad(path[-1]):
            continue
        try:
            h, span = tree.leaf(path=path)
        except ValueError:
            equal(fiber[v], 0)
            continue
        equal(fiber[v], 1 << (comb(n, 2) - n * k + comb(k + 1, 2)))
        equal(span.width, multiplicity(h))
        equal(tree.leaf(slot=span.start), (h, span))
        equal(tree.leaf(slot=span.end - 1), (h, span))
        count += 1
    return count


def check_penalty() -> int:
    """Compare the potential with direct summation and walk every small interval."""
    for size, m in product(range(1, 6), range(7)):
        equal(
            damp(size, m),
            sum(8 ** (size - len(set(x))) for x in product(range(size), repeat=m)),
        )
    count = 0
    for n in range(8, 16):
        tree = Tree(n, 2, packing=True)
        start = 0
        while start < tree.root().width:
            h, span = tree.leaf(slot=start)
            equal(span.start, start)
            values = tuple(i for i, v in enumerate(h) for _ in range(v))
            equal(tree.leaf(path=histograms(values, 2)), (h, span))
            equal(tree.leaf(slot=span.end - 1), (h, span))
            require(
                span.width <= 8 ** sample_size(2) * multiplicity(h),
                "Excess message capacity",
            )
            start = span.end
            count += 1
    return count


def check_missing() -> int:
    """Try every missing histogram on at most seven vertices through three levels."""
    total = 0
    for n, j in product(range(1, 8), range(1, 4)):
        q = 1 << j
        for w in combinations_with_replacement(range(q), n):
            h = tuple(w.count(i) for i in range(q))
            if not bad(h):
                continue
            span = histogram_index(h)
            equal(span.width, multiplicity(h))
            equal(histogram_at(n, j, span.start), (h, span))
            equal(histogram_at(n, j, span.end - 1), (h, span))
            total += 1
    return total


def prescribed(labels: tuple[int, ...], k: int) -> Graph:
    """Construct an example of a requested prefix using pivot edges alone."""
    n = len(labels)
    pivots, system = independent(range(n), labels, k)
    # For an even multiplicity of every label, the alternating equations hold.
    rows = [0] * n
    for i in (*[x for x in range(n) if x not in pivots], *pivots):
        needed = system.solve(residual(rows, labels, k, i))
        for x in ones(needed):
            require(pivots[x] != i, "Loop requested")
            rows[i] ^= 1 << pivots[x]
            rows[pivots[x]] ^= 1 << i
    graph = tuple(rows)
    equal(colors(graph, k), labels)
    return graph


def roundtrip(graph: Graph) -> int:
    """Compare the reassembled graph with the transmitted permutation witness."""
    code, order_witness = compress(graph)
    n = len(graph)
    equal(sorted(order_witness), list(range(n)))
    equal(decompress(n, code.value), permute(graph, order_witness))
    return (code.size - 1).bit_length()


def check_special() -> int:
    """Force a first failure at every possible depth and manufacture profile ties."""
    k = level(256)
    count = 0
    for j in range(1, k + 1):
        labels = tuple(x % (1 << (j - 1)) for x in range(256))
        graph = prescribed(labels, j)
        failed = [bad(h) for h in histograms(labels, j)]
        equal(failed, [False] * (j - 1) + [True])
        roundtrip(graph)
        count += 1
    q = 1 << k
    for used in [q, q - sample_size(k) + 1]:
        counts = (2,) * used + (0,) * (q - used)
        for strict in (False, True):
            space = Regular(counts, strict=strict)
            for i in (0, space.size - 1):
                graph = space.decode(i)
                equal(colors(graph, k), space.labels)
                equal(space.encode(graph).value, i)
                rev = permute(graph, tuple(reversed(range(len(graph)))))
                seq = order(rev, colors(rev, k), k)
                if strict:
                    equal(permute(rev, seq), graph)
                roundtrip(rev)
                count += 1
    return count


def check_lengths(n: int) -> tuple[int, int]:
    """Sandwich the optimum by independently rounded rational bounds."""
    m = comb(n, 2)
    k = level(n)
    q = 1 << k
    a = (q + 2) // 3
    z = 1 << ((q - a + 1) // BLOCKS)
    expected = m - factorial(n).bit_length() + 1
    # Work at scale 2^80 relative to the counting lower bound.
    scale = 1 << 80
    cost = z * scale // (z - m) + 1
    for j in range(1, k + 1):
        u = 1 << j
        missing = (u + 2) // 3
        weight = (
            (1 << (j * j + 2)) * n ** (j + 2 * (n - 1).bit_length()) * comb(u, missing)
        )
        cost += scale * weight * (u - missing) ** n // u**n + 1
    require(cost << (m - expected) < scale * factorial(n), "Upper bound misses optimum")
    decay = scale * (q - 1) ** n // q**n + 1
    lost = (1 << comb(k + 1, 2)) * (scale + 7 * decay) ** q // (
        scale ** (q - 1) * 8**a
    ) + 1
    supply = (z - m) * (scale - lost) // z
    require(
        supply << (m - expected + 1) >= scale * factorial(n), "Packing misses optimum"
    )
    total = Scale(n, k, packing=False).size + sum(
        x * y for x, y in (capacity(n, j) for j in range(1, k + 1))
    )
    equal((total - 1).bit_length(), expected)
    require(total < 1 << expected, "Need strict inequality for the reverse count")
    equal(messages(n).bit_length(), expected)
    return expected, expected - 1


def shuffled(graph: Graph, rng: Random) -> Graph:
    """Pick a reproducible test permutation."""
    p = list(range(len(graph)))
    rng.shuffle(p)
    return permute(graph, tuple(p))


def check_global(*, slow: bool) -> tuple[int, int]:
    """Test round trips and send chosen and random integers through renamed graphs."""
    rng = Random(158235)  # ruff: ignore[suspicious-non-cryptographic-random-usage] - repeatable test data
    cases = [0, 1, 2, 17, 256, 307, 434, 512] + ([1024, 2048] if slow else [])
    for n in cases:
        graph = tuple(mirror([mask & rng.getrandbits(n) for mask in upper(n)]))
        roundtrip(graph)
    count = 0
    small_size = 512
    for n in [small_size, *([1024, 2048] if slow else [])]:
        limit = messages(n)
        require(limit > 1, "No messages available")
        selected = [rng.randrange(limit)]
        if n == small_size:
            selected.extend([0, 1, limit // 2, limit - 1])
        for i in selected:
            graph = send(n, i)
            equal(receive(shuffled(graph, rng)), i)
            count += 1
    return len(cases), count


def main() -> None:
    """Run small tests by default. Include the larger message tests with --slow."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--slow", action="store_true")
    args = parser.parse_args()
    print("Exhaustive row lists", check_profiles())
    print("Good color assignments", check_levels(5, 2) + check_levels(6, 3))
    print("Reverse tree intervals", check_penalty())
    print("Missing histograms", check_missing())
    print("Tied profiles and forced exceptional levels", check_special())
    for n in (1000, 1024, 1536, 2048):
        print(n, "vertices, optimal bit lengths for both directions", check_lengths(n))
    print("Graph and message round trips", check_global(slow=args.slow))


if __name__ == "__main__":
    main()
