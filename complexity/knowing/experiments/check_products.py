"""Independent finite checks for four products at a common first operand."""

from __future__ import annotations

from collections import Counter
from itertools import product
from random import Random

from .check import equal, require
from .check_shifts import rotate


def carryless(a: int, b: int) -> int:
    """Multiply two coefficient vectors over F2."""
    result = 0
    while b:
        if b & 1:
            result ^= a
        a <<= 1
        b >>= 1
    return result


def boxes() -> None:
    """Compare every collision at n=3 with direct generation by differences."""
    cases = 0
    size_x = 8
    for mask in range(1 << size_x):
        allowed = {a for a in range(size_x) if mask >> a & 1}
        for s in range(3):
            h = 1 << s
            for binary in (False, True):
                counts = Counter(
                    b ^ (a << s) if binary else b - h * a
                    for a, b in product(allowed, repeat=2)
                )
                exact = sum(k * k for k in counts.values())
                require(len(allowed) ** 4 <= 2 * size_x * h * exact)
                total = len(allowed) ** 2
                for t in range(1, size_x // h):
                    if binary:
                        left = sum((c ^ t) in allowed for c in allowed)
                        right = sum((d ^ (t << s)) in allowed for d in allowed)
                        total += left * right
                    else:
                        left = sum(c + t in allowed for c in allowed)
                        right = sum(d + h * t in allowed for d in allowed)
                        total += 2 * left * right
                equal(total, exact, mask, s, binary)
                cases += 1
    print(f"{cases:,} complete counts for all three-bit multiplier subsets")


def window_fibers(n: int, s: int, t: int, *, binary: bool) -> int:
    """Count fibers by grouping the original full products."""
    size_x = 1 << n
    values = [carryless(t, x) if binary else t * x for x in range(size_x)]
    fibers = 0
    for m in range(1, n + 1):
        mask = (1 << m) - 1
        for j, upper in product(range(n - m + 1), (False, True)):
            start = n + j if upper else j
            counts = Counter[tuple[int, int]]()
            for x, u in enumerate(values):
                loc = (u >> start) & mask
                second = ((u << s) >> start) & mask
                diff = second ^ rotate(loc, s, m)
                require(diff < 1 << s, x, n, m, start, t, s, binary)
                counts[(x & ~(mask << j), loc)] += 1
            bound = t & -t
            if upper:
                bound = (
                    (1 << (n + 1 - t.bit_length())) if binary else (size_x - 1) // t + 1
                )
            require(max(counts.values()) <= bound, n, m, t, j, binary, upper)
            fibers += len(counts)
    return fibers


def windows() -> None:
    """Enumerate every admissible step and every partition, including upper bits."""
    checked = fibers = 0
    for n in range(1, 7):
        for binary, s in product((False, True), range(n)):
            for t in range(1, 1 << (n - s)):
                fibers += window_fibers(n, s, t, binary=binary)
                checked += n * (n + 1) * (1 << n)
    print(f"{checked:,} window comparisons in {fibers:,} distinct fibers")


def trials() -> None:
    """Check all ordinary one-borrow subtractions of products with up to four bits per input."""
    checked = used = 0
    for n in range(1, 5):
        size_x = 1 << n
        for a, x in product(range(size_x), repeat=2):
            for c in range(a):
                for start in range(2 * n):
                    for m in range(1, 2 * n - start + 1):
                        mask = (1 << m) - 1
                        target = ((x * (a - c)) >> start) & mask
                        guess = (((x * a) >> start) - ((x * c) >> start)) & mask
                        error = (guess - target) & mask
                        require(error in {0, 1}, a, c, x, m, start, error)
                        used += error
                        checked += 1
    print(f"{checked:,} subtractions including {used:,} incoming borrows")


def find_common(
    active: list[int], s: int, *, binary: bool, divisor: int, needed: int
) -> bool:
    """Search for a quadruple without presuming where it occurs."""
    size_x = len(active)
    limit = size_x >> s
    for t in range(1, limit):
        if t * divisor < limit or t % divisor == 0:
            continue
        for c in range(size_x if binary else size_x - t):
            a = c ^ t if binary else c + t
            good = active[a] & active[c]
            if not good:
                continue
            for d in range(size_x if binary else size_x - (t << s)):
                b = d ^ (t << s) if binary else d + (t << s)
                common = good & active[b] & active[d]
                if common.bit_count() >= needed:
                    return True
    return False


def adversary() -> None:
    """Test success sets omitting every power of two."""
    rng = Random(872412)  # ruff: ignore[suspicious-non-cryptographic-random-usage] - repeatable test inputs
    checks = 0
    for n in (8, 9, 10):
        size_x = 1 << n
        # Bit k denotes success on x=k at this multiplier. Also remove
        # the zero column and independently erase further entries.
        active = [
            0
            if a.bit_count() <= 1
            else rng.getrandbits(size_x)
            | rng.getrandbits(size_x)
            | rng.getrandbits(size_x)
            for a in range(size_x)
        ]
        hits = sum(v.bit_count() for v in active)
        size = size_x * size_x
        for s in range(n):
            limit = size_x >> s
            if limit * hits**4 < 8 * size**4:
                continue
            divisor = 1
            while divisor * hits**4 < 64 * size**4:
                divisor *= 2
            for binary in (False, True):
                needed = (hits**4 * size_x + 8 * size**4 - 1) // (8 * size**4)
                require(
                    find_common(
                        active, s, binary=binary, divisor=divisor, needed=needed
                    ),
                    n,
                    s,
                    divisor,
                    binary,
                )
                checks += 1
    print(f"{checks:,} shifts in tables excluding every one-hot multiplier")


if __name__ == "__main__":
    boxes()
    windows()
    trials()
    adversary()
