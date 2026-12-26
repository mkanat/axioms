"""Estimate the leading worst-case prices for the two GCD bisections."""

from __future__ import annotations

import argparse
from decimal import Decimal, localcontext
from fractions import Fraction
from itertools import pairwise
from typing import NamedTuple

PATTERNS = ((4,), (3, 4), (3,), (2, 3), (2,))
MAX_CYCLES = 256


class Rate(NamedTuple):
    """Leading read and decision charges per doubling of the cutoff."""

    reads: Decimal
    decisions: Decimal

    def price(self, r: Decimal, f: Decimal) -> Decimal:
        """Evaluate the price on a single family."""
        return r * self.reads + f * self.decisions


def rate(pattern: tuple[int, ...]) -> Rate:
    """Evaluate the larger eigenvalue of a single phase or a pair."""
    first, *rest = (Decimal(2**i + 1) for i in pattern)
    trace = first * rest[0] + 2 if rest else first
    determinant = 1 if rest else -1
    growth = (trace + (trace**2 - 4 * determinant).sqrt()) / 2
    bits = growth.ln() / Decimal(2).ln()
    return Rate(
        sum(2 * i + 2 for i in pattern) / bits,
        sum(4 * i + 2 for i in pattern) / bits,
    )


def arms(pattern: tuple[int, ...], cycles: int) -> tuple[int, int]:
    """Apply inverse steps to equality, returning coprime integer arms."""
    x = y = 1
    for i in pattern * cycles:
        x, y = x + y, (x + y) * (1 << i) + x
    return x, y


def _decimal(price: Fraction) -> Decimal:
    return Decimal(price.numerator) / Decimal(price.denominator)


def _name(pattern: tuple[int, ...]) -> str:
    return ",".join(map(str, pattern))


def main() -> None:
    """Display approximate rates and optional examples for the GCD runner."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--prices",
        nargs=2,
        type=Fraction,
        default=[Fraction(1)] * 2,
        metavar=("R", "F"),
    )
    parser.add_argument("--cycles", type=int, default=0, help="print example inputs")
    parser.add_argument("--boundaries", action="store_true", help="show price switches")
    args = parser.parse_args()
    if min(args.prices) < 0 or not any(args.prices):
        parser.error("use nonnegative prices, at least one positive")
    if not 0 <= args.cycles <= MAX_CYCLES:
        parser.error(f"cycles must be between 0 and {MAX_CYCLES}")

    with localcontext() as context:
        context.prec = 60
        r, f = map(_decimal, args.prices)
        rows = {p: rate(p) for p in PATTERNS}
        if args.boundaries:
            for (p, a), (s, b) in pairwise(rows.items()):
                cut = (a.decisions - b.decisions) / (b.reads - a.reads)
                print(f"R/F price ratio {cut:.10f}   {_name(p)} to {_name(s)}")
        print("Approximate worst-case coefficients per log2 N at fixed prices")
        print("The creation price affects the bounded term only.")
        four = (r + 2 * f) * rows[(2,)].reads
        prices = {p: row.price(r, f) for p, row in rows.items()}
        five = max(prices.values())
        # Subtract rates before pricing to preserve a small difference
        # when the shared read coefficient dominates both totals.
        peak = rows[(2,)].reads
        saving = min(
            (peak - row.reads) * r + (2 * peak - row.decisions) * f
            for row in rows.values()
        )
        shown = "0" if saving.is_zero() else f"{saving:.10g}"
        print(f"Break-even creation price per log2 N  {shown}")
        print(f"bisect4  {four:.10g}   repeat 2")
        if args.cycles:
            print("  arms", *arms((2,), args.cycles))
        for p, price in prices.items():
            if five - price <= five * Decimal("1e-50"):
                print(f"bisect5  {price:.10g}   repeat {_name(p)}")
                if args.cycles:
                    print("  arms", *arms(p, args.cycles))


if __name__ == "__main__":
    main()
