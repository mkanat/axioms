"""Small two-seed codes, interpolation and deterministic recovery of a list of words.

All calculations are in the field of 256 elements. The seed field can be
any of its three proper subfields. This permits exhaustive checks against
the complete set of possible keys, independently of the decoder.
"""

from __future__ import annotations

from itertools import product
from typing import TYPE_CHECKING

from .check import equal, require

if TYPE_CHECKING:
    from collections.abc import Iterable

type Vector = tuple[int, ...]
type Sample = tuple[int, int, Vector]
type Poly = list[int]
BITS = 8
SIZE = 1 << BITS
MODULUS = 0x11D
ROOT = 2
LINEAR_SIZE = 2


def multiply(x: int, y: int) -> int:
    """Multiply binary polynomials modulo x^8 + x^4 + x^3 + x^2 + 1."""
    out = 0
    while y:
        if y & 1:
            out ^= x
        x <<= 1
        if x & SIZE:
            x ^= MODULUS
        y >>= 1
    return out


MUL = tuple(bytes(multiply(i, j) for j in range(SIZE)) for i in range(SIZE))
INVERSE = bytes([0, *(MUL[i].index(1) for i in range(1, SIZE))])


def power(x: int, n: int) -> int:
    """Compute a field power including the exponent zero."""
    y = 1
    while n:
        if n & 1:
            y = MUL[y][x]
        x = MUL[x][x]
        n >>= 1
    return y


def evaluate(c: Vector | Poly, x: int) -> int:
    """Read coefficients in increasing order of the exponent."""
    out = 0
    for y in reversed(c):
        out = MUL[out][x] ^ y
    return out


class Code:
    """Each half route replaces r coordinates, in order, by a new seed's values."""

    def __init__(self, q: int, r: int) -> None:
        """Use the basis 1, u, ..., u^(L-1) over the q-element subfield."""
        self.r = r
        self.seeds = tuple(x for x in range(SIZE) if power(x, q) == x)
        equal(len(self.seeds), q)
        require(ROOT not in self.seeds)
        self.degree = BITS // (q.bit_length() - 1)
        coefficients = {
            evaluate(c, ROOT): c for c in product(self.seeds, repeat=self.degree)
        }
        equal(len(coefficients), SIZE)
        self.table = {
            (x, s): tuple(evaluate(coefficients[power(x, 1 << i)], s) for i in range(r))
            for x, s in product(range(SIZE), self.seeds)
        }

    def tag(self, word: int, s: int, k: int, part: int) -> Vector:
        """Use k in the first part coordinates and s in the remaining ones."""
        return self.table[(word, k)][:part] + self.table[(word, s)][part:]

    def samples(self, word: int, part: int) -> set[Sample]:
        """Enumerate all the possible locations at a single stage."""
        return {
            (s, k, self.tag(word, s, k, part)) for s, k in product(self.seeds, repeat=2)
        }


def values(z: Vector) -> Poly:
    """Order monomials by the binary exponent represented by their digits."""
    out = [1]
    for x in z:
        out += [MUL[x][y] for y in out]
    return out


def constraint(sample: Sample, degree: int) -> Poly:
    """Evaluate the basis translated by the root outside the seed field."""
    s, k, z = sample
    tests = values(z)
    return [
        MUL[MUL[power(s ^ ROOT, a)][power(k ^ ROOT, b)]][c]
        for a, b in product(range(degree), repeat=2)
        for c in tests
    ]


def null_vector(rows: Iterable[Poly], width: int) -> Poly:
    """Eliminate one fresh leading entry at a time and set a free coordinate."""
    pivots: dict[int, Poly] = {}
    for row in rows:
        equal(len(row), width)
        for i, x in enumerate(row):
            if x and i not in pivots:
                pivots[i] = [MUL[INVERSE[x]][y] for y in row]
                break
            if x:
                for j in range(i, width):
                    row[j] ^= MUL[x][pivots[i][j]]
    c = [0] * width
    c[next(j for j in range(width) if j not in pivots)] = 1
    for i in sorted(pivots, reverse=True):
        for j in range(i + 1, width):
            c[i] ^= MUL[pivots[i][j]][c[j]]
    return c


def trim(p: Poly) -> Poly:
    """Drop high zero coefficients."""
    while p and not p[-1]:
        p.pop()
    return p


def remainder(p: Poly, q: Poly) -> Poly:
    """Compute the remainder on division by a nonzero polynomial."""
    out = trim(p.copy())
    while len(out) >= len(q):
        start = len(out) - len(q)
        scale = MUL[out[-1]][INVERSE[q[-1]]]
        for i, a in enumerate(q):
            out[start + i] ^= MUL[scale][a]
        trim(out)
    return out


def gcd(p: Poly, q: Poly) -> Poly:
    """Return the monic greatest common divisor."""
    while q:
        p, q = q, remainder(p, q)
    return [MUL[INVERSE[p[-1]]][a] for a in p]


def square_mod(x: Poly, p: Poly) -> Poly:
    """Apply the binary Frobenius map in the polynomial quotient."""
    square = [0] * (2 * len(x))
    for i, a in enumerate(x):
        square[2 * i] = MUL[a][a]
    return remainder(square, p)


def trace_mod(basis: int, p: Poly) -> Poly:
    """Compute the absolute trace of basis times the indeterminate, modulo p."""
    x = remainder([0, basis], p)
    out = [0] * len(p)
    for _ in range(BITS):
        for i, a in enumerate(x):
            out[i] ^= a
        x = square_mod(x, p)
    return trim(out)


def roots(p: Poly) -> set[int]:
    """Split the field-linear factors by all binary trace functionals."""
    require(p and p[-1])
    x = [0, 1]
    for _ in range(BITS):
        x = square_mod(x, p)
    x.extend([0] * (LINEAR_SIZE - len(x)))
    x[1] ^= 1
    stack = [gcd(p, trim(x))]
    out: set[int] = set()
    while stack:
        a = stack.pop()
        if len(a) == 1:
            continue
        if len(a) == LINEAR_SIZE:
            out.add(a[0])
            continue
        for i in range(BITS):
            bit = trace_mod(1 << i, a)
            lo = gcd(a, bit)
            if 1 < len(lo) < len(a):
                hi = gcd(a, [bit[0] ^ 1, *bit[1:]])
                equal(len(a) + 1, len(lo) + len(hi))
                stack.extend((lo, hi))
                break
        else:
            raise ArithmeticError("The trace forms failed to separate two roots")
    return out


def decode(samples: set[Sample], r: int, degree: int) -> Poly:
    """Return the leading nonzero block, a polynomial of degree below 2^r."""
    m = 1 << r
    width = degree**2 * m
    require(len(samples) < width)
    c = null_vector((constraint(z, degree) for z in sorted(samples)), width)
    start = next(i for i in range(0, width, m) if any(c[i : i + m]))
    return trim(c[start : start + m])
