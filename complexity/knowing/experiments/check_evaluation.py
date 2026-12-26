"""Check the reductions for computing integer polynomials on a sparse set."""

from __future__ import annotations

from itertools import product
from math import factorial
from random import Random
from typing import TYPE_CHECKING

from .check import equal, require

if TYPE_CHECKING:
    from collections.abc import Sequence


def window(z: int, j: int, n: int) -> int:
    """Read a window with sign extension."""
    return (z >> j) % (1 << n)


def packed_transform(
    data: list[int], q: int, p: int, root: int, stride: int
) -> list[int]:
    """Use one actual packed integer multiplication to transform all strided rows."""
    count = q * q
    width = (2 * count**2 * p * p).bit_length()
    size = count // stride
    center = (size - 1) * stride
    chirp = [pow(root, i * i, p) for i in range(size)]
    fixed = sum(
        pow(root, -i * i, p) << ((i * stride + center) * width)
        for i in range(1 - size, size)
    )
    variable = sum(
        (x * chirp[i // stride] % p) << (i * width) for i, x in enumerate(data)
    )
    n = 3 * count * width
    require(max(fixed, variable) < (1 << n))
    z = (fixed * variable) % (1 << n)
    return [
        window(z, (center + i) * width, width) * chirp[i // stride] % p
        for i in range(count)
    ]


def transpose(data: list[int], q: int, p: int, r: int) -> list[int]:
    """Perform local preprocessing, then two transform products in row order."""
    scale = pow(q, -1, p)
    omega = pow(r, 2, p)
    zeta = pow(omega, q, p)
    first = []
    for k, j in product(range(q), repeat=2):
        total = sum(
            data[k * q + column] * pow(zeta, -j * column, p) for column in range(q)
        )
        first.append(total * scale**2 * pow(omega, -j * k, p) % p)
    second = packed_transform(first, q, p, pow(r, -q, p), q)
    return packed_transform(second, q, p, r, 1)


def transpose_tests(rng: Random) -> None:
    """Check all binary inputs at sides two and three, then random and basis arrays."""
    fields = (
        (2, 17, 2),
        (3, 19, 2),
        (4, 97, 19),
        (5, 101, 4),
        (6, 73, 5),
        (7, 197, 4),
        (8, 257, 9),
        (9, 163, 2),
        (10, 401, 2),
        (11, 727, 3),
        (12, 577, 17),
        (16, 7681, 62),
        (21, 883, 2),
    )
    exhaustive = 3
    basis_limit = 6
    arrays = 0
    for q, p, r in fields:
        require(all(p % d for d in range(2, p)))
        equal(next(i for i in range(1, p) if pow(r, i, p) == 1), 2 * q * q)
        rows = (
            [list(row) for row in product((0, 1), repeat=q * q)]
            if q <= exhaustive
            else []
        )
        if q <= basis_limit:
            rows.extend([[int(i == j) for i in range(q * q)] for j in range(q * q)])
        rows.extend([[rng.randrange(p) for _ in range(q * q)] for _ in range(18)])
        rows.append([p - 1] * (q * q))
        for row in rows:
            expected = [row[j * q + i] for i, j in product(range(q), repeat=2)]
            equal(transpose(row, q, p, r), expected, q, p, r)
            arrays += 1
    print(
        f"{arrays:,} transpositions with exactly two products in {len(fields)} fields"
    )


def evaluate(coef: Sequence[int], x: int) -> int:
    """Apply Horner's rule using arbitrary-precision integers."""
    result = 0
    for c in reversed(coef):
        result = result * x + c
    return result


def differences(
    coef: list[int], steps: list[int], base: int, x: int, block: tuple[int, int]
) -> int:
    """Recover a difference from windows, computing the true signed incoming carry."""
    j, m = block
    changes = {0: 1}
    for step in steps:
        nxt: dict[int, int] = {}
        for k, a in changes.items():
            nxt[k + step] = nxt.get(k + step, 0) + a
            nxt[k] = nxt.get(k, 0) - a
        changes = nxt
    if coef[-1] < 0:
        changes = {k: -a for k, a in changes.items()}
    baseline = sum(a * evaluate(coef, base + k) for k, a in changes.items())
    answers = [(a, evaluate(coef, base + x + k)) for k, a in changes.items()]
    target = factorial(len(steps) + 1) * abs(coef[-1]) * x
    for step in steps:
        target *= step
    equal(sum(a * v for a, v in answers) - baseline, target)
    low = sum(a * (v % (1 << j)) for a, v in answers) - baseline % (1 << j)
    carry = low >> j
    require(abs(carry) <= 1 + 2 ** len(steps))
    visible = (
        sum(a * window(v, j, m) for a, v in answers) - window(baseline, j, m) + carry
    )
    equal(visible % (1 << m), window(target, j, m))
    return visible % (1 << m)


def difference_pair(
    rng: Random, e: int, m: int, a: int, trial: int
) -> tuple[int, int, int]:
    """Return two actual product windows and the prescribed multiplier."""
    r = 1 << m
    x = rng.randrange(r * r) * (1 << a)
    slope = rng.randrange(r) + r
    t = rng.randrange(1 << (a - 1), 1 << a)
    steps = [rng.randrange(1 << (a - 1), 1 << a) for _ in range(e - 2)]
    if trial % 5 == 0:
        steps = [t] * (e - 2)
    leading = rng.choice((-5, -1, 1, 3))
    coef = [rng.randrange(-(1 << 56), 1 << 56) for _ in range(e)] + [leading]
    j = e * a + (factorial(e) * abs(leading) - 1).bit_length() + rng.randrange(e)
    v = differences(coef, [*steps, t], rng.randrange(r << a), x, (j, 2 * m))
    w = differences(coef, [*steps, slope * t], rng.randrange(r << a), x, (j + m, m))
    return v, w, slope


def evaluate_tests(rng: Random) -> None:
    """Use signed polynomials, repeated steps, and both positive and negative carries."""
    count = 0
    residuals = set()
    for e in range(2, 8):
        for trial in range(240):
            m = rng.randrange(3, 13)
            a = rng.randrange(3 * m, 6 * m)
            r = 1 << m
            v, w, slope = difference_pair(rng, e, m, a, trial)
            error = (w - slope * v // r) % r
            residuals.add(error)
            require(error in {0, 1, 2}, e, trial, slope)
            data = rng.randrange(r)
            mask = (v - r * data) % (r * r)
            equal((w - slope * mask // r - error) % r, (slope * data) % r)
            count += 1
    equal(residuals, {0, 1, 2})
    print(f"{count:,} polynomial reductions through degree seven, all three residuals")


def lists(rng: Random) -> None:
    """Exhaust both independent random masks with highly nonuniform wrong lists."""
    tests = 0
    r = 4
    for trial in range(50):
        left, right = rng.randrange(r), rng.randrange(r)

        def table(a: int) -> list[set[int]]:
            out = [set() for _ in range(r * r)]
            for v in range(r * r):
                if rng.randrange(2):
                    out[v].add(((r + a) * v // r + rng.randrange(3)) % r)
            out[rng.randrange(r * r)] = set(range(r))
            return out

        def answers(a: int, data: list[set[int]], z: int, mask: int) -> set[int]:
            return {
                (v - (a + r) * mask // r - e) % r
                for v in data[(mask + r * z) % (r * r)]
                for e in range(3)
            }

        def good(a: int, data: list[set[int]]) -> int:
            return sum(
                any(((a + r) * i // r + e) % r in cell for e in range(3))
                for i, cell in enumerate(data)
            )

        one = table(left)
        two = table(right)
        for x in range(r):
            correct = total = 0
            for a, b in product(range(r * r), repeat=2):
                words = answers(left, one, x, a)
                final = {z for y in words for z in answers(right, two, y * y % r, b)}
                total += len(final)
                correct += (right * (left * x) ** 2) % r in final
            require(correct >= good(left, one) * good(right, two), trial)
            require(total <= 9 * sum(map(len, one)) * sum(map(len, two)), trial)
            tests += 1
    print(f"{tests:,} compositions checked by enumerating all independent mask pairs")


def common_offsets(
    valid: list[bool], degree: int, ratio: int, r: int, step: int
) -> tuple[int, int, int, list[int], set[int]]:
    """Choose one set of difference arguments working across many rows."""
    size = r * step
    rows = [{z for z in range(size) if valid[step * i + z]} for i in range(r * r)]
    steps: list[int] = []

    def count(h: int) -> int:
        return sum(z + h in row for row in rows for z in row)

    for _ in range(degree - 2):
        best = max(range(1, step), key=count)
        steps.append(best)
        rows = [{z for z in row if z + best in row} for row in rows]

    # Each column stores a bit for every row that is still available there.
    mask = [sum(1 << i for i, row in enumerate(rows) if z in row) for z in range(size)]
    score, t, c, d, hits = max(
        (hits.bit_count(), t, c, d, hits)
        for t in range(1, step)
        for c in range(size - t)
        for d in range(size - ratio * t)
        if (hits := mask[c] & mask[c + t] & mask[d] & mask[d + ratio * t])
    )
    require(score > 0)
    return t, c, d, steps, {i for i in range(r * r) if hits >> i & 1}


def window_table(
    data: list[int], valid: list[bool], degree: int, multiplier: int, r: int
) -> int:
    """Run both difference trees using only projected candidate answers and constants."""
    # This finite test takes T = R.
    ratio = r + multiplier
    t, c, d, steps, rows = common_offsets(valid, degree, ratio, r, r)
    place = (2 * factorial(degree) - 1).bit_length() + degree * (r.bit_length() - 1)
    bits = r.bit_length() - 1
    weight = 2 * factorial(degree) * r * t
    for h in steps:
        weight *= h
    require(0 < weight <= 1 << place)

    def subtract(x: set[int], y: set[int], width: int) -> set[int]:
        return {(a - b - k) % (1 << width) for a, b, k in product(x, y, range(2))}

    def projected(z: int, cuts: list[int], j: int, width: int) -> set[int]:
        if not cuts:
            v = data[z] + (not valid[z]) * (1 << place)
            return {window(v, j, width)}
        return subtract(
            projected(z + cuts[0], cuts[1:], j, width),
            projected(z, cuts[1:], j, width),
            width,
        )

    def baseline(z: int, cuts: list[int]) -> int:
        if not cuts:
            return data[z]
        return baseline(z + cuts[0], cuts[1:]) - baseline(z, cuts[1:])

    def options(x: int, origin: int, jump: int, j: int, width: int) -> set[int]:
        cuts = [jump, *steps]
        a = projected(origin + x, cuts, j, width)
        b = {window(baseline(origin, cuts), j, width)}
        return subtract(a, b, width) if data[-1] > 0 else subtract(b, a, width)

    table = [set() for _ in range(r * r)]
    for i in range(r * r):
        first = options(r * i, c, t, place, 2 * bits)
        second = options(r * i, d, ratio * t, place + bits, bits)
        if i in rows:
            require(weight * i >> place in first)
            require(window(ratio * weight * i, place + bits, bits) in second)
        for u in first:
            table[u].update(second)
    addresses = {weight * i >> place for i in rows}
    check_masks(table, ratio, r, addresses)
    return len(rows)


def check_masks(table: list[set[int]], ratio: int, r: int, addresses: set[int]) -> None:
    """Check every input and every translation of the sparse table."""
    for x in range(r):
        masks = 0
        for b in range(r * r):
            u = (b + r * x) % (r * r)
            results = {(v - ratio * b // r - e) % r for v in table[u] for e in range(3)}
            if u in addresses:
                require(x * ratio % r in results)
                masks += 1
        equal(masks, len(addresses))


def sparse_samples(rng: Random) -> None:
    """Start with partially wrong oracles for signed quadratics and cubics on the line (3+z,1+2z)."""
    r, step = 8, 8
    length = (r * r + r) * step
    counts = []
    for degree, sign in product((2, 3), (1, -1)):
        data = [
            sign * (z + 3) ** (degree - 1) * (2 * z + 1) - 53 * z + 1021
            for z in range(length)
        ]
        valid = [z & (z - 1) != 0 and rng.randrange(5) != 0 for z in range(length)]
        counts.extend(window_table(data, valid, degree, v, r) for v in range(r))
    print(
        f"{len(counts)} sparse evaluations with {min(counts)} to {max(counts)} common rows"
    )


if __name__ == "__main__":
    source = Random(92531)  # ruff: ignore[suspicious-non-cryptographic-random-usage] - repeatable test inputs
    transpose_tests(source)
    evaluate_tests(source)
    lists(source)
    sparse_samples(source)
