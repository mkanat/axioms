"""Check the collision lists and one finite alternative in counting_ions.md."""

from __future__ import annotations

from fractions import Fraction
from math import acos, degrees, lcm
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Iterator

type Triple = tuple[Fraction, Fraction, Fraction]


def outcomes(m: int) -> Iterator[Triple]:
    """Generate two momentum-balanced triples per step on each grid."""
    for n in range(1, m + 1):
        d = Fraction(1, 12 * n)
        for j in range(n):
            a, b = Fraction(1, 4) + j * d, Fraction(1, 3)
            c = 1 - a - b
            yield (a, b, c)
            yield (a + d, b - d, c)


def replace_energy(e: Triple, count: int) -> Triple:
    """Share all counts among the photons by largest remainder."""
    f = [int(count * x) for x in e]
    rest = count - sum(f)  # less than three by construction
    for i in sorted(range(3), key=lambda i: count * e[i] - f[i], reverse=True)[:rest]:
        f[i] += 1
    if sum(f) != count:
        raise ArithmeticError("Lost a count")
    a, b, c = f
    return Fraction(a, count), Fraction(b, count), Fraction(c, count)


def angles(triple: Triple) -> Iterator[float]:
    """Compute the angles between each pair of outgoing momenta."""
    for i in range(3):
        x, y, z = map(float, triple[i:] + triple[:i])
        yield degrees(acos((x * x - y * y - z * z) / (2 * y * z)))


def photons(m: int, count: int) -> None:
    """Compare exact energy shares to rounded shares on one common grid."""
    worst_e = Fraction(0)
    worst_a = 0
    for e in outcomes(m):
        r = replace_energy(e, count)
        if min(r) < Fraction(1, 4) or max(r) > Fraction(5, 12):
            raise ArithmeticError("Energy outside the intended range")
        worst_e = max(worst_e, *(abs(x - y) for x, y in zip(e, r, strict=True)))
        worst_a = max(
            worst_a, *(abs(x - y) for x, y in zip(angles(e), angles(r), strict=True))
        )
    if worst_e >= Fraction(1, count):
        raise ArithmeticError("Error reached a whole count")
    minimum = 12 * lcm(*range(1, m + 1))
    print("Divisions, replacement count, exact minimum", m, count, minimum)
    print("Maximum errors in energy share and degrees", float(worst_e), worst_a)


if __name__ == "__main__":
    m = 179
    photons(m, 12 * m * m)
