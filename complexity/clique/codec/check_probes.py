"""Exact optima at every size from 28 to 999, and independent path checks."""

from __future__ import annotations

from collections import Counter
from itertools import combinations, product
from math import comb, factorial, prod
from random import Random
from typing import TYPE_CHECKING, override

from . import probe_masks, probe_storage, probes, untie
from .check import equal
from .digits import bitset, require
from .matrix import mirror, permute, unpack, upper
from .palette import full
from .walks import Path, fill

if TYPE_CHECKING:
    from collections.abc import Iterator

    from .palette import Graph
    from .walks import Branch

START = 28
LAST = 999


def sweep() -> None:
    """Compare both code sizes to the same two powers of two by induction."""
    equal(
        (probe_storage.RAW, probe_storage.START, probe_storage.END, untie.EXTRA),
        (9, START, LAST, 3),
    )
    scales = []
    for n in range(START, LAST + 1):
        k = untie.length(n)
        t = probe_storage.length(n)
        equal((k, t), (min(n // 2 - 3, 36), min(n // 2 - 1, 36)))
        m = comb(n, 2)
        f = factorial(n)
        goal = 1 << (m - f.bit_length())
        nominal = 2 * goal
        equal(probe_storage.size(n), nominal)
        used = probe_storage.occupied(n)
        require(used < nominal, f"Storage insufficient at {n}")
        needed = 1 << n
        for j in range(k, 0, -1):
            needed //= 16 if j == k else 2
            if j < k:
                needed += 2 << (2 * j)
        equal(untie.charge(n, k, 1), needed)
        # Keep the lower bound before rounding the labeled volume into blocks.
        scaled = (1 << n) - m * needed
        require(
            (scaled << m) >= (goal * f << n), f"Message reserve insufficient at {n}"
        )
        capacity = untie.count(n, k)
        require(capacity >= goal, "Insufficient messages")
        scales.append(
            ((nominal - used) * 10**9 // nominal, (capacity - goal) * 10**9 // goal, n)
        )
    print("Integer comparisons", len(scales))
    print(
        "Smallest storage surplus, message surplus, size (parts per billion)",
        min(scales),
    )
    print(
        "Smallest message surplus, storage surplus, size (parts per billion)",
        min((y, x, n) for x, y, n in scales),
    )


def masks() -> None:
    """Check the recurrence by the Gaussian binomial product."""
    for k in range(1, 37):
        for r in range(1, k + 1):
            a = prod((1 << (k - 1)) - (1 << i) for i in range(r - 1))
            b = prod((1 << (r - 1)) - (1 << i) for i in range(r - 1))
            equal(probe_masks.headers(k, r) * b, a << (k - r))


def predictions() -> None:
    """Exhaust tied-pair predictions before and after each prescribed class."""
    total = 0
    for sizes in product(range(1, 4), repeat=3):
        classes = dict(enumerate(sizes))
        n = sum(sizes)
        rows = tuple(2 * c + 1 for c, m in classes.items() for _ in range(m))
        flips = [
            0,
            *(
                bitset((i, j))
                for i, j in combinations(range(n), 2)
                if rows[i] == rows[j]
            ),
        ]
        tests = untie.Predictions(n, 3, classes)
        for c, m in classes.items():
            tests.extend(2 * c + 1, m)
            stop = len(tests.columns)
            hits = Counter[int]()
            for coeff in range(8):
                base = bitset(
                    i for i, r in enumerate(rows) if (r & coeff).bit_count() % 2
                )
                hits.update((base ^ e) % (1 << stop) for e in flips)
            for mask in range(1 << stop):
                equal(tests.bad(mask), hits[mask])
                total += 1
    print("Predictions", total)


class Audit(Path):
    """Inspect capacities of siblings passed over as well as the chosen one."""

    def __init__(self, n: int, k: int, point: int) -> None:
        """Start at the scaled root volume."""
        super().__init__(n, k, point)
        self.width = full(n, k + untie.EXTRA) * (
            (1 << n) - comb(n, 2) * untie.charge(n, k, 1)
        )
        self.splits = 0

    @override
    def select(self, steps: Iterator[Branch], target: int) -> Branch:
        """Ensure that all children together support their parent."""
        children = list(steps)
        require(
            self.copies * sum(x.width for x in children) >= self.width,
            "Missing capacity",
        )
        chosen = super().select(iter(children), target)
        self.width = chosen.width * self.copies
        self.splits += 1
        return chosen


def messages(rng: Random) -> None:
    """Exercise each possible time of the transition to extra probes."""
    total = 0
    stages = set()
    for n in (28, 29, 34, 40, 56, 75, 100):
        k = untie.length(n)
        amount = untie.count(n, k)
        block = 1 << comb(n - k - untie.EXTRA, 2)
        unit = factorial(n) << n
        for x in (
            0,
            1,
            block - 1,
            block,
            amount - 1,
            *(rng.randrange(amount) for _ in range(10)),
        ):
            path = Audit(n, k, (x // block) * unit)
            j, _, _ = untie.locate(path)
            stages.add(max(0, j - k))
            equal(path.width * full(n, j), unit * full(n, k + untie.EXTRA))
            graph = untie.send(n, k, x)
            shuffled = permute(graph, tuple(rng.sample(range(n), n)))
            equal(untie.receive(shuffled, k), x)
            total += path.splits
    equal(stages, {0, 1, 2, 3})
    print("Split audits", total)


def verify(graph: Graph) -> None:
    """Verify reconstruction using only the code, size and an independent permutation."""
    n = len(graph)
    digit, order = probe_storage.save(graph)
    equal(sorted(order), list(range(n)))
    equal(probe_storage.load(n, digit.value), permute(graph, order))


def forced(rng: Random) -> None:
    """Stop at every prescribed level by using even-sized classes."""
    for n in (28, 52):
        k = probe_storage.length(n)
        for j in range(1, k + 1):
            # With j classes all present by step j-1, the extra answer is constant.
            labels = (*range(j), *range(j), *(0 for _ in range(n - 2 * j)))
            rows = probes.inputs(labels, j)
            value = rng.getrandbits(comb(n - j, 2))
            graph = probes.complete(labels, rows, j, value)
            equal(probes.trace(graph, k), (labels, j))
            verify(permute(graph, tuple(rng.sample(range(n), n))))
            if j == k:
                require(
                    any(
                        x != (2 * c + 1) % (1 << k)
                        for x, c in zip(rows, labels, strict=True)
                    ),
                    "No replacement probes",
                )
        print("Every stopping step", n, k)


def deficient() -> None:
    """Insert independent columns supported on repeated pairs, invisible on the singletons."""
    n = 100
    k = probe_storage.length(n)
    tested = 0
    for holes in ((1,), (k - 1,), (1, 3), (2, 9, 19), (3, 6, 12, 27, 32)):
        z = n - 2 * len(holes)
        raw = Path(z, k - len(holes), 0).follow()
        labels = list(raw)
        for position in holes:
            bit = 1 << (position - 1)
            labels = [(c % bit) | ((c - c % bit) << 1) for c in labels]
            labels.extend((bit, bit))
        graph = fill(tuple(sorted(labels)), k, 0)
        answer, length = probes.trace(graph, k)
        equal(length, k)
        equal(sorted(answer), sorted(labels))
        require(
            probe_masks.limit(z, k) < comb(1 << k, z),
            "No coefficient history exercised",
        )
        verify(graph)
        tested += 1
    print("Restricted rank losses", tested)


def graphs(rng: Random) -> None:
    """Use symmetry, early stops, random graphs and graph sizes on both sides of switches."""
    total = 0
    for n in (9, 10, 18, 27, 28, 29, 43, 73, 74, 75, 80, 99, 100):
        m = comb(n, 2)
        for x in (0, 1, (1 << m) - 1, *(rng.getrandbits(m) for _ in range(8))):
            verify(tuple(mirror(unpack(x, upper(n)))))
            total += 1
    print("Other storage paths", total)


def main() -> None:
    """Test the finite interval and the general constructions separately."""
    rng = Random(314)  # ruff: ignore[suspicious-non-cryptographic-random-usage] - repeatable examples
    masks()
    predictions()
    messages(rng)
    forced(rng)
    deficient()
    graphs(rng)
    sweep()


if __name__ == "__main__":
    main()
