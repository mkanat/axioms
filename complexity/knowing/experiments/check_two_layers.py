"""Finite checks for separate input and output costs of two-layer codes."""

from __future__ import annotations

from collections import Counter
from itertools import combinations, product
from math import isqrt
from random import Random

from .check import equal, require


def parity(x: int) -> int:
    """Return the parity of the set bits."""
    return x.bit_count() % 2


def shifted_messages() -> None:
    """All messages at distance two from zero trigger the expensive branch."""
    n = 13
    offsets = [2**i + 2**j for i, j in combinations(range(n), 2)]
    special = set(offsets)
    # The reader checks one shared gate that says whether the weight is two.
    # Only when it is true does the reader probe all the individual cells.
    # Each translated message owes two probes on that branch and zero otherwise.
    expensive = [sum(z ^ s in special for s in offsets) for z in range(2**n)]
    equal(expensive[0], len(offsets))
    equal(sum(expensive), len(offsets) ** 2)
    require(32 * 2 * sum(expensive) <= 2**n * len(offsets))
    z = next(z for z, count in enumerate(expensive) if count == 0)
    require(all(z ^ s not in special for s in offsets))
    print(
        "Expensive translations by number of expensive messages",
        sorted(Counter(expensive).items()),
    )
    print("First translation without the expensive branch", z)


def memory(x: int) -> int:
    """Seven parity gates, a majority gate, and a hardwired zero in bit zero."""
    threshold = 2
    return sum(parity(x & j) << j for j in range(1, 8)) | (
        int(x.bit_count() >= threshold) << 8
    )


def reader(m: int, j: int, seed: int) -> tuple[int, int]:
    """Choose two parity locations from the first reply and the seed."""
    branch = m >> 8
    a = ((seed & 3) + 3 * branch) % 8
    b = a ^ j
    path = (1 << 8) | (1 << a) | (1 << b)
    wrong = branch == 1 and seed % 32 == 0
    return parity(m & path & 255) ^ wrong, path


def adaptive_pairs() -> None:
    """Split changed bits between the two executions in every possible way."""
    data = list(map(memory, range(8)))
    coordinates = list(product(range(1, 8), range(64)))
    replies = [[reader(m, j, h) for j, h in coordinates] for m in data]
    target = [[parity(x & j) for j, _ in coordinates] for x in range(8)]
    errors = [
        sum(a != t for (a, _), t in zip(row, truth, strict=True))
        for row, truth in zip(replies, target, strict=True)
    ]
    equal(64 * sum(errors), 8 * len(coordinates))
    use = [[sum(path >> i & 1 for _, path in row) for i in range(9)] for row in replies]
    splits = 0
    opposite = 0
    for x, y in combinations(range(8), 2):
        changed = data[x] ^ data[y]
        delta = sum(a != b for a, b in zip(target[x], target[y], strict=True))
        equal(delta, 4 * 64)
        for (a, u), (b, v) in zip(replies[x], replies[y], strict=True):
            if a != b:
                opposite += 1
                require(changed & u & v, x, y, a, b, u, v)
        a = changed
        while True:
            b = changed ^ a
            fee = errors[x] + errors[y]
            fee += sum(use[x][i] for i in range(9) if a >> i & 1)
            fee += sum(use[y][i] for i in range(9) if b >> i & 1)
            require(delta <= fee, x, y, a, b, fee)
            splits += 1
            if a == 0:
                break
            a = (a - 1) & changed
    # A promise on stored strings alone need not give a shared conflicting bit.
    # On the two valid strings 00 and 11, either position certifies the answer.
    valid = (0, 3)
    cert = (1, 2)
    for x, y in product(range(2), repeat=2):
        if (valid[x] ^ valid[y]) & cert[x] == 0:
            equal(x, y)
    equal((valid[0] ^ valid[1]) & cert[0] & cert[1], 0)
    equal((2 & cert[0]) | (1 & cert[1]), 0)
    print("Adaptive paths with different replies", opposite)
    print("Allocations of differing bits", splits, "errors by message", errors)


def profile() -> None:
    """Round the budgets and verify the two construction costs exactly."""
    sizes = sorted(
        {
            i
            for a in range(22)
            for j in range(-2, 3)
            for i in (2**a + j, 4**a + j)
            if i >= 1
        }
    )
    which: Counter[str] = Counter()
    for q, k in product(sizes, repeat=2):
        t = min(isqrt(q), k)
        g = max(2, isqrt((q * k - 1) // t**3) + 1)
        require(t**2 <= q and t <= k and (q < 4 * t**2 or k < 2 * t))
        require(q * k <= g**2 * t**3 <= 4 * q * k)
        b, r = 2 * (g - 1).bit_length(), 1024 * t
        require(2**20 * q * k <= 2**b * r**2 * (b * r))
        require(r**2 >= 64 * q or r >= 512 * k)
        require(2**b <= g**4)
        d = 32768 * t
        if g**2 * t <= 16 * k:
            a, c = (d + 1) * 32 * d, 2 * (d + 1) * 16384 * g**2
            which["short input"] += 1
        else:
            require(g**2 * t**2 <= 8 * q)
            a, c = (d + 1) * 128 * d * g**2, 2 * (d + 1) * 8
            which["short output"] += 1
        require(a <= 2**41 * q and c <= 2**41 * k, q, k, t, g)
    print("Budget pairs checked", sum(which.values()), dict(which))


def columns_for_scale(n: int, u: int, rng: Random, *, hashed: bool) -> list[int]:
    """Build and exhaustively check one reduced-size detector."""
    tests = [s for s in range(1, 2**n) if u <= s.bit_count() <= 2 * u]
    if hashed:
        # The proof uses more maps and bins. Check the smaller parameters directly.
        layers: list[list[int]] = []
        for _ in range(12):
            bins = [0] * (8 * u)
            for x in range(n):
                bins[rng.randrange(len(bins))] |= 1 << x
            layers.append(bins)
        for s in tests:
            singles = [sum(parity(a & s) for a in layer) for layer in layers]
            require(
                2 * sum(2 * c >= s.bit_count() for c in singles) >= len(layers), u, s
            )
        columns = [a for layer in layers for a in layer]
        cap, k = 12, 32
    else:
        columns = [
            sum(1 << x for x in range(n) if rng.randrange(2 * u) == 0)
            for _ in range(64 * u)
        ]
        cap, k = 128, 8
    for s in tests:
        require(len(columns) <= k * sum(parity(a & s) for a in columns), hashed, u, s)
    for i in range(n):
        require(sum(a >> i & 1 for a in columns) <= cap)
    return columns


def test_family(*, hashed: bool) -> None:
    """Check the two-layer circuit against its expanded binary matrix."""
    n = 12
    rng = Random(20261217 + int(hashed))  # ruff: ignore[suspicious-non-cryptographic-random-usage] - reproducible finite examples
    levels = [columns_for_scale(n, 1 << j, rng, hashed=hashed) for j in range(5)]
    gates = [a for level in levels for a in level]
    degree = max(sum(a >> x & 1 for a in gates) for x in range(n))
    k = 32 if hashed else 8
    length = 32 * (n + 1)
    wirings, matrix = draw_outputs(rng, levels, k, length)
    loads = max(w.bit_count() for w in wirings)
    require(loads <= 2 * k * len(levels))
    weights = verify_code(n, gates, wirings, matrix)
    family = "Hash" if hashed else "Independent"
    print(
        family,
        "max input and output degrees",
        degree,
        loads,
        "weight range",
        min(weights),
        max(weights),
        "out of",
        length,
    )


def draw_outputs(
    rng: Random, levels: list[list[int]], k: int, length: int
) -> tuple[list[int], list[int]]:
    """Sample the actual wires and the expanded XOR of each output."""
    offsets = [sum(map(len, levels[:i])) for i in range(len(levels))]
    wirings: list[int] = []
    matrix: list[int] = []
    for _ in range(length):
        wires = 0
        row = 0
        for _ in range(2 * k * len(levels)):
            level = rng.randrange(len(levels))
            slot = rng.randrange(len(levels[level]))
            if rng.randrange(2):
                wires ^= 1 << (offsets[level] + slot)
                row ^= levels[level][slot]
        wirings.append(wires)
        matrix.append(row)
    return wirings, matrix


def verify_code(
    n: int, gates: list[int], wirings: list[int], matrix: list[int]
) -> list[int]:
    """Compare all codewords and return the nonzero weights."""
    length = len(wirings)
    code: list[int] = []
    for s in range(2**n):
        middle = sum(parity(s & a) << i for i, a in enumerate(gates))
        y = sum(parity(middle & w) << i for i, w in enumerate(wirings))
        expected = sum(parity(s & a) << i for i, a in enumerate(matrix))
        equal(y, expected, s)
        if s:
            require(length <= 4 * y.bit_count() <= 3 * length, s)
        code.append(y)
    equal(len(set(code)), 2**n)
    return [y.bit_count() for y in code[1:]]


def main() -> None:
    """Run all checks without saving the matrices."""
    shifted_messages()
    adaptive_pairs()
    profile()
    test_family(hashed=True)
    test_family(hashed=False)


if __name__ == "__main__":
    main()
