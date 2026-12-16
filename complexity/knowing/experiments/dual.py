"""Finite checks of both directions of the weighted-test criterion.

Here a monotone voter is represented by its entire table. Use every
monotone voter on at most three bits. Search and synthesis are exponential
in n even though the bound on the number of voting rounds is polynomial.
"""

from __future__ import annotations

from itertools import product
from typing import TYPE_CHECKING

from .saving import Build

if TYPE_CHECKING:
    from collections.abc import Sequence

    from .saving import Program


def _bit(f: int, x: int) -> int:
    return f >> x & 1


def _ranks(n: int, f: int) -> list[int]:
    """Find the least increasing counter of the required parity by subset DP."""
    p: list[int] = []
    for x in range(1 << n):
        v = max((p[x ^ (1 << i)] for i in range(n) if x >> i & 1), default=0)
        p.append(v + ((v ^ _bit(f, x)) & 1))
    return p


def _compile(n: int, f: int, m: int, first: list[int], second: list[int]) -> Program:
    """Construct both tables and the low-bit circuit from the votes."""
    b = Build(n)
    t = len(first)

    def emit(g: int) -> int:
        return b.fold(
            "|",
            (
                b.fold("&", (b.x[i] for i in range(n) if x >> i & 1))
                for x in range(1 << n)
                if _bit(g, x)
            ),
        )

    signals = {g: emit(g) for g in set(first + second)}
    p, r = (b.levels(signals[g] for g in voters) for voters in (first, second))
    z = [m * (m - 1) * i // ((m - 1) * t + 1) for i in range(t + 1)]
    bounds = [
        r[next((j for j, v in enumerate(z) if v >= i), t + 1)] for i in range(m + 1)
    ]
    minimum = [t + 1] * m
    for x in range(1 << n):
        if _bit(f, x):
            h = z[sum(_bit(g, x) for g in second)]
            minimum[h] = min(minimum[h], sum(_bit(g, x) for g in first))
    levels = []
    for i, t_i in enumerate(minimum):
        odd = b.gate("|", bounds[i + 1], b.gate("&", bounds[i], p[t_i]))
        levels.extend((bounds[i], odd))
    return b.finish(b.parity(levels))


def _votes(n: int, f: int, m: int, voters: list[int]) -> tuple[list[int], list[int]]:
    """Stop early as soon as every pair has the proved final margin."""
    pairs = [
        (x, y)
        for x, y in product(range(1 << n), repeat=2)
        if _bit(f, x) and not _bit(f, y)
    ]
    diffs = {g: [_bit(g, x) - _bit(g, y) for x, y in pairs] for g in voters}
    steps = 16 * m**4 * len(pairs).bit_length()
    q = 16 * m**4 + 1
    w = [1] * len(pairs)
    money = [0] * len(pairs)
    first: list[int] = []
    second: list[int] = []
    for t in range(steps):
        if all(m * a > (m - 1) * t for a in money):
            break
        score = {
            g: sum(v * u for v, u in zip(c, w, strict=True)) for g, c in diffs.items()
        }
        g = max(voters, key=score.__getitem__)
        h = min(voters, key=score.__getitem__)
        total = sum(w)
        if m * score[g] - (m - 1) * score[h] < total:
            raise ArithmeticError("No response at the claimed minimum NOT budget")
        first.append(g)
        second.append(h)
        for j in range(len(w)):
            e = m * diffs[g][j] - (m - 1) * diffs[h][j]
            w[j] *= q - 2 * m * e + 2 * (m - 1)
            money[j] += e
        if sum(w) > (q - 2) * total:
            raise ArithmeticError("Weight failed to decrease relative to baseline")
    if any(m * a <= (m - 1) * len(first) for a in money):
        raise ArithmeticError("The guaranteed number of rounds was insufficient")
    return first, second


def _verify(p: Program, voters: Sequence[int]) -> None:
    """Decompose a generated circuit using the actual NOT inputs in order."""
    m = 1 << p.negations
    ctr = [p.counter(x) for x in range(1 << p.n)]
    for j in range(m):
        for table in (
            sum(((v // 2 + (v & 1)) > j) << x for x, v in enumerate(ctr)),
            sum((v // 2 > j) << x for x, v in enumerate(ctr)),
        ):
            if table not in voters:
                raise ArithmeticError(
                    "A threshold in the signed representation dropped"
                )
    for v in ctr:
        if not (
            0 <= v < 2 * m
            and sum(int(v // 2 + (v & 1) > j) - int(v // 2 > j) for j in range(m))
            == v % 2
        ):
            raise ArithmeticError("The signed representation disagrees")


def verify(n: int) -> tuple[int, int, int]:
    """Check every truth table including constants at its minimum NOT budget."""
    tables = range(1 << (1 << n))
    voters = [f for f in tables if max(_ranks(n, f)) <= 1]
    longest = 0
    for f in tables:
        b = max(0, max(_ranks(n, f)).bit_length() - 1)
        first, second = _votes(n, f, 1 << b, voters)
        longest = max(longest, len(first))
        p = _compile(n, f, 1 << b, first, second)
        if p.table() != f or p.negations != b:
            raise ArithmeticError((n, f, p.table(), b, p.negations))
        _verify(p, voters)
    return len(tables), len(voters), longest
