"""Find an impossible parity pattern using only binary features.

The input contains no weights. A nonzero integer dependence certifies the
answer, independently of the determinant computations used to find it.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Callable, Sequence

    from .batch import Row

type Matrix = tuple[tuple[int, ...], ...]


def arity(d: int) -> int:
    """Reserve d of the 2^r positions for auxiliary rows."""
    if d < 0:
        raise ValueError("Negative dimension")
    return 3 * ((d + 1).bit_length() + 1)


def determinant(a: Matrix) -> int:
    """Bird's division-free recurrence, including the empty determinant."""
    n = len(a)
    if any(len(row) != n for row in a):
        raise ValueError("Expected a square matrix")
    if n == 0:
        return 1
    f = a
    for _ in range(n - 1):
        f = tuple(
            tuple(
                sum(f[i][k] * a[k][j] - f[k][k] * a[i][j] for k in range(i + 1, n))
                for j in range(n)
            )
            for i in range(n)
        )
    return f[0][0] if n % 2 else -f[0][0]


def character(z: int, y: int) -> int:
    """Use minus one for an odd intersection."""
    return 1 - 2 * ((z & y).bit_count() & 1)


def _update(g: Matrix, v: Row, sign: int) -> Matrix:
    return tuple(
        tuple(value + sign * v[i] * v[j] for j, value in enumerate(row))
        for i, row in enumerate(g)
    )


def _solve_scaled(g: Matrix, v: Row) -> Row:
    """Cramer's rule returns det(g) times the solution."""
    return tuple(
        determinant(tuple((*row[:j], v[i], *row[j + 1 :]) for i, row in enumerate(g)))
        for j in range(len(g))
    )


@dataclass(frozen=True)
class Rejection:
    """A label, an independently checkable certificate and search statistics."""

    label: int
    coefficients: Row
    dropped: tuple[int, ...]
    volume: int
    augmented: int

    def valid(self, rows: Sequence[Row]) -> bool:
        """Check a separating dependence without determinants or weights."""
        m = len(rows)
        if m == 0 or m & (m - 1) or not (0 <= self.label < m):
            return False
        d = len(rows[0])
        w = self.coefficients
        if len(w) != m or not any(w) or any(len(row) != d for row in rows):
            return False
        if any(c * character(z, self.label) < 0 for z, c in enumerate(w)):
            return False
        return all(
            sum(w[z] * row[j] for z, row in enumerate(rows)) == 0 for j in range(d)
        )


def _trim(rows: Sequence[Row]) -> tuple[dict[int, Row], list[int], Matrix, int]:
    m = len(rows)
    if m == 0 or m & (m - 1):
        raise ValueError("Expected a power of two rows")
    d = len(rows[0])
    if any(len(row) != d or any(x not in {0, 1} for x in row) for row in rows):
        raise ValueError("Expected equally long bit vectors")
    if m <= d:
        raise ValueError("Need more positions than features")
    v = [tuple(int(i == j) for j in range(d)) for i in range(d)] + list(rows[d:])
    g = tuple(tuple(sum(r[i] * r[j] for r in v) for j in range(d)) for i in range(d))
    volume = determinant(g)
    if volume <= 0:
        raise ArithmeticError(
            "The identity block should make the Gram matrix invertible"
        )
    keep = dict(enumerate(v))
    dropped: list[int] = []
    while True:
        seen: set[tuple[bool, Row]] = set()
        remove: int | None = None
        for i, row in keep.items():
            key = (i < d, row)
            if key in seen:
                continue
            seen.add(key)
            new = _update(g, row, -1)
            smaller = determinant(new)
            if smaller > 0 and (i < d or 2 * d * smaller < (2 * d - 1) * volume):
                remove = i
                g, volume = new, smaller
                break
        if remove is None:
            break
        dropped.append(remove)
        del keep[remove]
    if len(keep) <= d:
        raise ValueError("Table too small for the deletion bound")
    return keep, dropped, g, volume


def reject(rows: Sequence[Row]) -> Rejection:
    """Reject one character. Smaller tables may work if enough rows remain."""
    keep, dropped, g, volume = _trim(rows)
    m, d = len(rows), len(g)
    for y in range(m):
        b = tuple(
            sum(character(i, y) * row[j] for i, row in keep.items()) for j in range(d)
        )
        augmented = determinant(_update(g, b, 1))
        if augmented > (d + 1) * volume:
            continue
        solve = _solve_scaled(g, b)
        coeff = [0] * m
        for i, row in keep.items():
            coeff[i] = volume * character(i, y) - sum(
                x * w for x, w in zip(row, solve, strict=True)
            )
        out = Rejection(y, tuple(coeff), tuple(dropped), volume, augmented)
        if any(coeff[:d]) or not out.valid(rows):
            raise ArithmeticError(
                "The residual failed the independent certificate check"
            )
        return out
    raise ArithmeticError("No column passed the average-energy test")


def exclude(masks: Sequence[int], features: Callable[[int], Row]) -> Rejection:
    """Ask the printer about every XOR of an existing batch of masks."""
    rows = []
    for z in range(1 << len(masks)):
        q = 0
        for i, mask in enumerate(masks):
            if z >> i & 1:
                q ^= mask
        rows.append(features(q))
    return reject(rows)
