"""Exercise the sparse query estimates and the matching counting example."""

from __future__ import annotations

from collections import Counter
from fractions import Fraction
from itertools import product
from math import prod
from typing import TYPE_CHECKING

from .check import equal, require
from .sparse_quantum import (
    ONE,
    ZERO,
    Circuit,
    Ledger,
    Table,
    inner,
    simulate,
    state_estimate,
)

if TYPE_CHECKING:
    from .sparse_quantum import Marks, Vector, Word

ROWS = 2
COLS = 5
TOL = Fraction(1, 128)
HALF = Fraction(1, 2)


def vector(*xs: int) -> Vector:
    """Create a tuple of exact rational coordinates."""
    return tuple(Fraction(x) for x in xs)


def example() -> None:
    """Reproduce the late-discovery counterexample with one real oracle call."""
    s, u = Fraction(16383, 16385), Fraction(256, 16385)
    q = Circuit((s, u), (None, (0, 0)), (vector(0, 1),), vector(1, 1))
    equal(inner(q.start, q.start), 1)
    marks = frozenset({(0, 0)})
    table = Table((0,))
    book = Ledger(32768, TOL / 3)
    a = simulate(q, table, book)
    truth = q.probability(q.actual(marks))
    equal(truth, HALF + s * u)
    equal(a.raw, HALF)
    equal(a.corrected, truth)
    require(abs(a.raw - truth) > TOL)
    equal(book.hidden(marks), u * u)
    equal(table.answers, {(0, 0): True})
    print("Late discovery", a.raw, a.corrected, "with", len(table.answers), "probe")


def price(table: Table, book: Ledger, steps: int, marks: Marks) -> Fraction:
    """Check the budget, return the discounted product for the tail lemma."""
    require(len(table.answers) * book.cap <= 2 * steps)
    require(sum(book.increments, ZERO) <= steps)
    equal(sum(book.increments, ZERO), sum(book.charges.values(), ZERO))
    tilt = Fraction(3, 2)
    moment = prod(
        (1 + tilt * book.charges.get(j, ZERO) / book.cap for j in marks), start=ONE
    )
    discount = prod(
        (1 + 2 * tilt * d / (book.cap * book.columns) for d in book.increments),
        start=ONE,
    )
    for k in range(1, ROWS + 1):
        if book.hidden(marks) >= k * book.cap:
            require(moment >= (1 + tilt) ** k)
    return moment / discount


def trials(
    q: Circuit, cap: Fraction, choices: tuple[Word, ...]
) -> tuple[int, int, int]:
    """Check all positions of the marks for this mask and circuit."""
    repair = 0
    late = 0
    damped = ZERO
    probes = 0
    states = ZERO
    n = len(q.gates)
    for word in choices:
        marks = frozenset((i, c) for i, c in enumerate(word) if c is not None)
        truth = q.actual(marks)
        equal(inner(truth, truth), 1)
        table = Table(word)
        book = Ledger(COLS, cap)
        estimate = simulate(q, table, book)
        require(
            2 * abs(q.probability(truth) - estimate.corrected)
            <= (4 * n + 1) * book.hidden(marks)
        )
        repair += estimate.raw != estimate.corrected
        late += estimate.before_reverse != book.positive
        probes += len(table.answers)
        damped += price(table, book, 4 * n, marks)
        single = Table(word)
        charges = Ledger(COLS, cap)
        result = state_estimate(q, single, charges)
        equal(inner(result, result), 1)
        distance = sum(((x - y) ** 2 for x, y in zip(truth, result, strict=True)), ZERO)
        require(distance <= 4 * n * charges.hidden(marks))
        states += price(single, charges, n, marks)
    require(max(damped, states) <= len(choices))
    return repair, late, probes


def sweep() -> None:
    """Use real, orthogonal rational examples, repeated addresses and a dummy."""
    axes = (
        vector(1, 1, 1, 1, 1, 1, 1, 1),
        vector(0, 1, 2, 0, -1, 0, 2, 1),
        vector(2, -4, -2, 0, 3, 1, 0, 1),
        vector(3, 1, 4, 1, 5, 9, 2, 6),
    )
    loc = ((0, 0), (1, 0), (0, 1), (1, 1), (0, 2), (1, 2), (0, 0), None)
    start = tuple(x / 5 for x in vector(1, 2, 2, 4, 0, 0, 0, 0))
    equal(inner(start, start), ONE)
    fixed: list[tuple[Word, ...]] = []
    for active in product((False, True), repeat=ROWS):
        pools: list[tuple[int | None, ...]] = [
            tuple(range(COLS)) if bit else (None,) for bit in active
        ]
        fixed.append(tuple(product(*pools)))
    total = adjusted = back = price_sum = 0
    for a, b in product(axes, repeat=2):
        q = Circuit(start, loc, (a, b), axes[2])
        for cap in (Fraction(1, 20), Fraction(1, 4), Fraction(2, 3), Fraction(5, 4)):
            for choices in fixed:
                repaired, discovered, read_count = trials(q, cap, choices)
                total += len(choices)
                adjusted += repaired
                back += discovered
                price_sum += read_count
    equal((total, adjusted, back, price_sum), (2304, 902, 510, 12327))
    print(
        total,
        "input/circuit/cap cases,",
        adjusted,
        "nonzero repairs,",
        back,
        "new backward hits,",
        price_sum,
        "probes",
    )


def search_scores() -> None:
    """Exercise integer rounding and the recurrence, including T equal to one."""
    checks = 0
    for t, eps in product(range(1, 17), (TOL, Fraction(7, 1000), Fraction(1, 1009))):
        for b in (eps, eps**2):
            m = (t * t) // (8 * b)
            rho = ONE / (2 * m)
            a = c = ONE
            for j in range(t):
                require(j + 1 <= a <= 2 * j + 1)
                require(1 - 2 * rho * j * (j + 1) <= c <= 1)
                if j + 1 < t:
                    mean = c - rho * (a + c)
                    a, c = a + 2 * mean, c - 2 * rho * (a + c)
            require(4 * b <= rho * a * a <= 1)
            checks += 1
    print(checks, "search scores")


def transcript(word: tuple[int, ...]) -> tuple[tuple[int, int, bool], ...]:
    """Inspect half the rows. Let each reply choose the next address."""
    remaining = list(range(len(word)))
    response = []
    state = 1
    for _ in range(len(word) // 2):
        i = remaining.pop(state % len(remaining))
        c = state % 3
        yes = word[i] == c
        response.append((i, c, yes))
        state = 2 * state + int(yes)
    return tuple(response)


def collisions() -> None:
    """Check adaptive changes in k groups and the multiplicity bound."""
    n, m, k = 3, 2, 2
    d = 2 * m * k
    incoming: Counter[tuple[int, ...]] = Counter()
    for old in product(range(1, n), repeat=d):
        path = transcript(old)
        untouched = sorted(set(range(d)) - {i for i, _, _ in path})
        equal(len(untouched), m * k)
        groups = [untouched[i * m : (i + 1) * m] for i in range(k)]
        changes = set()
        for rows in product(*groups):
            new = tuple(0 if i in rows else c for i, c in enumerate(old))
            equal(new.count(0), k)
            equal(transcript(new), path)
            changes.add(new)
            incoming[new] += 1
        equal(len(changes), m**k)
    equal(sum(incoming.values()), (n - 1) ** d * m**k)
    require(max(incoming.values()) <= (n - 1) ** k)
    print(
        sum(incoming.values()),
        "moves,",
        len(incoming),
        "new tables, maximum multiplicity",
        max(incoming.values()),
    )


if __name__ == "__main__":
    example()
    sweep()
    search_scores()
    collisions()
