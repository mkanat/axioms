"""Exercise the missing-character proof and check certificates independently."""

from __future__ import annotations

import argparse
import random
from itertools import permutations, product
from math import prod
from typing import TYPE_CHECKING

from . import batch, walsh
from .check import equal, require

if TYPE_CHECKING:
    from collections.abc import Sequence

    from .batch import Row


def _det(a: walsh.Matrix) -> int:
    """Leibniz formula for small matrices."""
    n = len(a)
    total = 0
    for p in permutations(range(n)):
        inversions = sum(x > y for i, x in enumerate(p) for y in p[i + 1 :])
        term = prod(a[i][j] for i, j in enumerate(p))
        total += -term if inversions % 2 else term
    return total


def _det_tests(rng: random.Random, *, slow: bool) -> int:
    count = 0
    for n in range(4):
        for data in product((0, 1), repeat=n * n):
            a = tuple(tuple(data[i * n : i * n + n]) for i in range(n))
            equal(walsh.determinant(a), _det(a), a)
            count += 1
    for n in range(1, 7):
        for _ in range(20 if slow else 2):
            a = tuple(
                tuple(rng.randrange(-(1 << 80), 1 << 80) for _ in range(n))
                for _ in range(n)
            )
            equal(walsh.determinant(a), _det(a), a)
            count += 1
    return count


def _verify(rows: Sequence[Row], *, z3: bool = False) -> walsh.Rejection:
    d = len(rows[0])
    m = len(rows)
    equal(m, 1 << walsh.arity(d))
    out = walsh.reject(rows)
    require(out.valid(rows))
    require(not any(out.coefficients[:d]))
    require(all(out.coefficients[i] == 0 for i in out.dropped))
    require(m - len(out.dropped) > d)
    require(out.volume > 0 and out.volume <= out.augmented <= (d + 1) * out.volume)
    if z3:
        equal(batch.feasible(rows, (out.label,)), (False,), out.label)
    return out


def _batch(rng: random.Random, *, slow: bool) -> int:
    """Supply two explicit features and conceal a parity of the original input."""
    r = walsh.arity(2)
    count = 0
    for a in range(1 << (7 if slow else 4)):
        masks = [rng.randrange(1 << 7) for _ in range(r)]
        if a % 2 == 0:
            masks[2] = masks[0] ^ masks[1]
        if a % 3 == 0:
            masks[-1] = 0
        true_label = sum(((a & x).bit_count() & 1) << i for i, x in enumerate(masks))
        out = walsh.exclude(masks, lambda q, a=a: (1, (q & a).bit_count() & 1))
        require(out.label != true_label)
        rows = [(1, (z & true_label).bit_count() & 1) for z in range(1 << r)]
        require(out.valid(rows))
        count += 1
    return count


def _tables(rng: random.Random, *, slow: bool) -> tuple[int, int, int]:
    """Repeated, rank-deficient and random tables, including exceptional rows."""
    _verify([()] * (1 << walsh.arity(0)))
    count, solved, removed = 1, 0, 0
    pattern_width = 2
    max_solver_width = 3
    m = 1 << walsh.arity(pattern_width)
    for pattern in product(product((0, 1), repeat=2), repeat=4 if slow else 2):
        out = _verify(pattern * (m // len(pattern)))
        removed += sum(i >= pattern_width for i in out.dropped)
        count += 1
    for d in range(1, 6 if slow else 4):
        m = 1 << walsh.arity(d)
        for j in range(8 if slow else 3):
            if j == 0:
                rows = [(1,) * d] * (m - 2) + [(1,) + (0,) * (d - 1)] * 2
            elif j == 1:
                rows = [(0,) * d] * m
            else:
                rows = [tuple(rng.randrange(2) for _ in range(d)) for _ in range(m)]
            z3 = slow and d <= max_solver_width and j in {0, 1, 2}
            out = _verify(rows, z3=z3)
            solved += int(z3)
            removed += sum(i >= d for i in out.dropped)
            count += 1
    require(removed > 0)
    return count, solved, removed


def main() -> None:
    """Compare the arithmetic, the certificate and the actual hidden answers."""
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--slow", action="store_true", help="include Z3 cross-checks")
    rng = random.Random(510696)  # ruff: ignore[suspicious-non-cryptographic-random-usage] — reproducible examples
    slow = p.parse_args().slow
    print(
        f"Determinants checked by permutation expansion: {_det_tests(rng, slow=slow)}"
    )
    print(f"Masked parity batches with hidden answers: {_batch(rng, slow=slow)}")
    tables, solver, deleted = _tables(rng, slow=slow)
    print(
        f"Additional certified tables: {tables}, Z3 cross-checks: {solver}, real rows deleted: {deleted}"
    )


if __name__ == "__main__":
    main()
