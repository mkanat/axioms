"""Exact integer checks of whole-bit optimality, without constructing the graphs."""

from __future__ import annotations

import argparse
from math import comb, factorial

from .codec import BASE, RATIO, level
from .digits import require
from .palette import BLOCKS

START = 1000
LARGE = 2560
DEFAULT_END = 1_000_000


def optimal(n: int, k: int) -> bool:
    """Prove both integer bounds by independently rounding outward."""
    m = comb(n, 2)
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
    upper = cost << (m - expected) < scale * factorial(n)
    decay = scale * (q - 1) ** n // q**n + 1
    lost = (1 << comb(k + 1, 2)) * (scale + 7 * decay) ** q // (
        scale ** (q - 1) * 8**a
    ) + 1
    supply = (z - m) * (scale - lost) // z
    lower = supply << (m - expected + 1) >= scale * factorial(n)
    return upper and lower


def sweep(end: int) -> None:
    """Prove that no power of two can split the scaled interval up to end."""
    require((BASE, RATIO, BLOCKS) == (256, 5, 5), "Recheck the analytic bounds")
    require(end >= START, "Empty range")
    for n in range(START, min(end + 1, LARGE)):
        require(optimal(n, level(n)), f"Unresolved size {n}")
    # Keep the factorial between lo and hi times the same power of two.
    # Scale the lower endpoint into [2^96, 2^97), rounding both outward.
    base = 1 << 96
    lo = hi = base
    margin = base >> 42
    for n in range(2, end + 1):
        left = lo * n
        shift = left.bit_length() - 97
        lo = left >> shift
        hi = -((-hi * n) >> shift)
        if n >= LARGE and (lo <= base + margin or hi >= 2 * (base - margin)):
            msg = f"Unresolved size {n}"
            raise AssertionError(msg)


def main() -> None:
    """Verify both fixed-length optima on the requested interval."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--end", type=int, default=DEFAULT_END)
    args = parser.parse_args()
    sweep(args.end)
    print(f"Both optimal at all sizes from {START} through {args.end}")


if __name__ == "__main__":
    main()
