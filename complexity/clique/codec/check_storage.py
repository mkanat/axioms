"""Independent counts, forced first dependencies, and graph storage checks."""

from __future__ import annotations

from collections import Counter
from itertools import combinations_with_replacement, product
from math import comb, factorial, perm, prod
from random import Random
from typing import TYPE_CHECKING

from . import anchors, distinct, histogram
from .check import equal
from .digits import require
from .matrix import mirror, permute, unpack, upper
from .palette import colors, tag
from .storage import Storage, first_stop
from .walks import Path, count, fill

if TYPE_CHECKING:
    from .distinct import Labels
    from .palette import Graph

N = 100
K = 16
D = 9
P = 8
BITS = 4426


def _direct(k: int, z: int) -> int:
    raw = comb(1 << k, z)
    if not z or not k:
        return raw
    total = sum(
        comb(k - 1, t) * 2 ** ((t + 1) * (z + k - t - 1) - comb(t + 2, 2))
        for t in range(min(z, k))
    )
    return min(raw, total // factorial(z))


def _histograms(k: int) -> int:
    total = _direct(k, N)
    for d in range(2, N + 1):
        ways = sum(
            comb(1 << k, t) * comb(d - t - 1, t - 1) for t in range(1, d // 2 + 1)
        )
        total += ways * _direct(k, N - d)
    return total


def _bal(s: int, b: int) -> int:
    return prod((s + i) // b for i in range(b))


def _price(j: int) -> int:
    a = N - j
    best = 0
    for u, t in product(range(D), range(1, a + 1)):
        loss = min(_bal(N, j), _bal(a - u + t, t) * 2**u)
        best = max(best, loss * factorial(u) * perm((a - u) // t, D - u))
    r = a - D
    slots = (
        (1 << (comb(r, 2) + comb(D, 2))) * comb(2**D + r - 1, r) * factorial(r) * best
    )
    return (slots + factorial(N) - 1) // factorial(N)


def budget() -> None:
    """Reproduce the integer totals without the algorithm's generating function."""
    book = Storage()
    equal([s.j for s in book.sections if s.price], list(range(1, P)))
    core = _histograms(K) << comb(N - K, 2)
    early = sum(_price(j) << (j + (j - 1) * N - comb(j, 2)) for j in range(1, P))
    late = sum(_histograms(j - 1) << (j + comb(N - j, 2)) for j in range(P, K))
    equal(core + early + late, book.size)
    m = comb(N, 2)
    require(2 ** (BITS - 1) * factorial(N) < 1 << m, "Insufficient lower bound")
    require(book.size < 1 << BITS, "Insufficient code space")
    amounts = [core, early, late, book.size, 1 << BITS]
    ratios = [x * factorial(N) * 10**9 // (1 << m) for x in amounts]
    equal(ratios, [1162803872, 403913, 11638, 1163219424, 1699362094])
    print(
        "Parts, total and limit in billionths of the labeled count divided by 100!",
        ratios,
    )


def verify(book: Storage, graph: Graph) -> None:
    """Compare the decoder with an independent application of the witness."""
    digit, order = book.save(graph)
    equal(sorted(order), list(range(book.n)))
    equal(digit.size, book.size)
    equal(book.load(digit.value), permute(graph, order))


def exhaustive() -> None:
    """Exhaust simple graphs through five vertices at every walk length."""
    count = 0
    for n in range(1, 6):
        for k in range(1, n + 1):
            book = Storage(n, k, n // 2)
            for index in range(1 << comb(n, 2)):
                graph = tuple(mirror(unpack(index, upper(n))))
                verify(book, graph)
                count += 1
    print("Small graph and length pairs", count)


def feasible(labels: Labels, k: int) -> bool:
    """Test the homogeneous walk equations directly."""
    for j in range(1, k + 1):
        value = 0
        for c in labels:
            if c >> (j - 1) & 1:
                value ^= tag(c, j)
        if value:
            return False
    return True


def profiles() -> None:
    """Check small feasible histograms, even those outside the image of walks."""
    total = 0
    for k, n in product(range(1, 4), range(1, 10)):
        seen: set[int] = set()
        for labels in combinations_with_replacement(range(1 << k), n):
            if feasible(labels, k):
                digit = histogram.encode(labels, k)
                equal(histogram.decode(n, k, digit.value), labels)
                require(digit.value not in seen, "Histogram collision")
                seen.add(digit.value)
                total += 1
    print("Feasible small histograms", total)


def stops(rng: Random) -> None:
    """Build graph examples that force each early stop and both storage schemes."""
    book = Storage()
    base = Path(N, K, 0).follow()
    checked = 0
    for j in range(1, K):
        prefix = tuple(sorted(c % (1 << (j - 1)) for c in base))
        for coeff in (0, (1 << j) - 1, rng.randrange(1 << j)):
            labels = tuple(
                c | (((tag(c, j) & coeff).bit_count() % 2) << (j - 1)) for c in prefix
            )
            graph = fill(labels, j, rng.getrandbits(comb(N - j, 2)))
            shuffled = permute(graph, tuple(rng.sample(range(N), N)))
            equal(first_stop(colors(shuffled, K), K), (j, coeff))
            verify(book, shuffled)
            checked += 1
    print("Forced early cases after a shuffle", checked)


def deficient() -> None:
    """Force dependencies on singleton vertices only, keeping global full rank."""
    checked = 0
    book = Storage()
    z = N - 2
    seed = Path(z, K - 1, 0).follow()
    for j in range(1, K):
        low = (1 << (j - 1)) - 1
        row = 1 << (j - 1)
        for b in (0, 1):
            single = tuple(
                sorted((c & low) | ((c & ~low) << 1) | (b * row) for c in seed)
            )
            fixed = (row * (1 - b),) * 2
            labels = tuple(sorted(single + fixed))
            require(feasible(labels, K), "Invalid parity construction")
            equal(first_stop(labels, K), (K, 0))
            require(
                distinct.limit(z, K) < comb(1 << K, z), "Test missed the mask branch"
            )
            digit = distinct.encode(single, K, fixed)
            equal(distinct.decode(z, K, fixed, digit.value), single)
            graph = fill(labels, K, 0)
            verify(book, graph)
            checked += 1
    print("Dependent on singleton vertices alone", checked)


def removals() -> None:
    """Compare the anchor bound to exact costs on small integer partitions."""
    checked = 0
    for j in range(1, 5):
        for sizes in combinations_with_replacement(range(1, 5), j):
            labels = tuple(c for c, m in enumerate(sizes) for _ in range(m - 1))
            n = sum(sizes)
            for d in range(n - j + 1):
                order = anchors.layout(labels, d)
                left = Counter(labels[i] for i in order[d:])
                paid = prod(factorial(x) for x in sizes) // prod(
                    factorial(y) for y in left.values()
                )
                require(
                    paid <= anchors.charge(n, j, d), "Insufficient extraction charge"
                )
                checked += 1
    print("Anchor choices", checked)


def samples(rng: Random) -> None:
    """Include twins, sparse graphs, stars, regular examples and dense graphs."""
    book = Storage()
    maximum = (1 << N) - 1
    graphs = [
        (0,) * N,
        tuple(maximum ^ (1 << v) for v in range(N)),
        (maximum - 1, *(1 for _ in range(N - 1))),
        tuple(1 << (v ^ 1) for v in range(N)),
        tuple((1 << ((v + 1) % N)) | (1 << ((v - 1) % N)) for v in range(N)),
    ]
    for _ in range(16):
        graph = tuple(mirror(unpack(rng.getrandbits(comb(N, 2)), upper(N))))
        graphs.extend((graph, (*graph, 0, 0, 0)))
    for graph in graphs:
        verify(book if len(graph) == N else Storage(len(graph)), graph)
    print("Other full-size graph examples", len(graphs))


def relative_gaps() -> None:
    """Check finite values of the two normalized gaps from section 8."""
    scale = 1000
    tolerance = 20
    for n in (210, 211, 212, 240):
        k, v = divmod(n, 3)
        book = Storage(n, k, (n * n - 1).bit_length())
        named = 1 << comb(n, 2)
        order = factorial(n)
        storage = book.size * order - named
        sending = named - count(n, k) * order
        # Use L as the reference, so that the two ratios are exact rationals.
        denom = n * n * named
        excess = (storage * scale << k) // denom
        deficit = (sending * scale << k) // denom
        target = scale * (3 * (1 << v) + 1) // (6 << v)
        require(abs(excess - scale) < tolerance, "Storage gap")
        require(abs(deficit - target) < tolerance, "Message gap")
        print("Relative gaps scaled by 1000 * 2**k/n**2", n, excess, deficit)


def main() -> None:
    """Use exact arithmetic and fixed test inputs."""
    rng = Random(117)  # ruff: ignore[suspicious-non-cryptographic-random-usage] - reproducible tests
    budget()
    exhaustive()
    profiles()
    removals()
    stops(rng)
    deficient()
    samples(rng)
    relative_gaps()


if __name__ == "__main__":
    main()
