"""Count exactly the remaining bags compatible with a joint histogram."""

from __future__ import annotations

from collections import Counter, defaultdict
from fractions import Fraction
from math import lcm
from typing import TYPE_CHECKING

from .invert import events, observe
from .residual import finish, read
from .run import SCRATCH

if TYPE_CHECKING:
    from collections.abc import Iterator, Sequence

    from .invert import Key, Row

# Each linear equation has integer coefficients and a known count.
type Terms = tuple[tuple[int, int], ...]
type Equation = tuple[Terms, int]
type Expression = tuple[int, int, Terms]  # constant, common denominator, free terms


def equations(possible: Sequence[Row], counts: Counter[Key], k: int) -> list[Equation]:
    """Each relative observation counts placements from the candidate rows."""
    parts: dict[Key, Counter[int]] = defaultdict(Counter)
    for i, row in enumerate(possible):
        for event in events(row, k):
            parts[event][i] += 1
    if not counts.keys() <= parts.keys():
        raise ValueError("An observed pattern has no supplier")
    unique = {(tuple(column.items()), counts[key]) for key, column in parts.items()}
    return sorted(unique, key=lambda e: (len(e[0]), e))


def reduce_table(data: list[Equation]) -> dict[int, dict[int, Fraction]]:
    """Exact elimination with the constant on the left at column -1."""
    pivots: dict[int, dict[int, Fraction]] = {}
    for entries, n in data:
        row = {i: Fraction(c) for i, c in entries}
        if n:
            row[-1] = Fraction(-n)
        while row:
            p = min(i for i in row if i >= 0) if row.keys() != {-1} else -1
            if p < 0:
                raise ValueError("Inconsistent counts")
            coefficient = row[p]
            if p not in pivots:
                pivots[p] = {i: v / coefficient for i, v in row.items()}
                break
            for i, a in pivots[p].items():
                row[i] = row.get(i, Fraction(0)) - coefficient * a
                if not row[i]:
                    del row[i]
    return pivots


def expressions(
    data: list[Equation], size: int
) -> tuple[dict[int, Expression], list[int]]:
    """Represent each forced variable using the free ones, with integer arithmetic."""
    pivots = reduce_table(data)
    formulas: dict[int, dict[int, Fraction]] = {}
    result: dict[int, Expression] = {}
    for p in sorted(pivots, reverse=True):
        formula: dict[int, Fraction] = defaultdict(Fraction)
        for i, v in pivots[p].items():
            if i == p:
                continue
            if i in formulas:
                for j, c in formulas[i].items():
                    formula[j] -= v * c
            else:
                formula[i] -= v
        formulas[p] = formula
        denominator = lcm(*(x.denominator for x in formula.values()))
        terms = tuple(
            sorted(
                (j, int(c * denominator)) for j, c in formula.items() if c and j != -1
            )
        )
        result[p] = (
            int(formula.get(-1, Fraction(0)) * denominator),
            denominator,
            terms,
        )
    return result, sorted(set(range(size)) - pivots.keys())


def maxima(data: list[Equation], size: int) -> list[int]:
    """Each contribution is nonnegative, bounding every individual multiplicity."""
    limits = [-1] * size
    for entries, n in data:
        for i, c in entries:
            v = n // c
            limits[i] = min(limits[i], v) if limits[i] >= 0 else v
    if min(limits, default=0) < 0:
        raise ValueError("Unbounded candidate")
    return limits


def schedule(
    expressions_by_id: dict[int, Expression], free: list[int], limits: list[int]
) -> list[int]:
    """Order free decisions to complete many small equations early."""
    order = []
    remaining = set(free)
    while remaining:
        weight: Counter[int] = Counter()
        for _, _, terms in expressions_by_id.values():
            undecided = [j for j, _ in terms if j in remaining]
            for j in undecided:
                weight[j] += 1 << (len(free) - len(undecided))
        j = max(sorted(remaining), key=lambda i: Fraction(weight[i], limits[i] + 1))
        order.append(j)
        remaining.remove(j)
    return order


def checks(
    form: dict[int, Expression],
    order: list[int],
    limits: list[int],
) -> dict[int, list[tuple[int, int, int, int, Terms]]]:
    """Precompute the smallest and largest possible contribution of later choices."""
    result: dict[int, list[tuple[int, int, int, int, Terms]]] = defaultdict(list)
    assigned = set()
    for j in order:
        assigned.add(j)
        for i, (constant, d, terms) in form.items():
            if j not in dict(terms):
                continue
            later = [a * limits[u] for u, a in terms if u not in assigned]
            used = tuple((u, a) for u, a in terms if u in assigned)
            low = -sum(max(0, v) for v in later)
            high = d * limits[i] - sum(min(0, v) for v in later)
            result[j].append((constant, low, high, 1 if later else d, used))
    return result


def solutions(data: list[Equation], size: int) -> Iterator[tuple[int, ...]]:
    """Branch on every possible value of each free multiplicity, once."""
    upper = maxima(data, size)
    form, free = expressions(data, size)
    order = schedule(form, free, upper)
    tests = checks(form, order, upper)
    chosen = [0] * size

    def value(terms: Terms) -> int:
        return sum(chosen[i] * a for i, a in terms)

    def possible(j: int) -> bool:
        for base, low, high, divisor, terms in tests[j]:
            number = base + value(terms)
            if number < low or number > high or number % divisor:
                return False
        return True

    def visit(p: int) -> Iterator[tuple[int, ...]]:
        if p < len(order):
            j = order[p]
            for v in range(upper[j] + 1):
                chosen[j] = v
                if possible(j):
                    yield from visit(p + 1)
            return
        for i, (base, d, terms) in form.items():
            quotient, remainder = divmod(base + value(terms), d)
            if remainder or not 0 <= quotient <= upper[i]:
                return
            chosen[i] = quotient
        if any(value(c) != n for c, n in data):
            raise ValueError("Elimination mismatch")
        yield tuple(chosen)

    yield from visit(0)


def count(bag: Counter[Row], possible: list[Row], k: int) -> str:
    """Compare only after solving the equations on the count data."""
    counts = observe(bag.elements(), k)
    data = equations(possible, counts, k)
    rank = len(reduce_table(data))
    answers = set(solutions(data, len(possible)))
    actual = tuple(bag[row] for row in possible)
    if actual not in answers:
        raise ValueError("Source missing")
    # Independently reverse the column order. These are the same bags.
    other = equations(possible[::-1], counts, k)
    if {s[::-1] for s in solutions(other, len(possible))} != answers:
        raise ValueError("Solutions changed on reordering")
    varying = Counter(tuple(sorted(set(col))) for col in zip(*answers, strict=True))
    totals = Counter(
        sum(a != b for a, b in zip(s, actual, strict=True)) for s in answers
    )
    unchanged = sum(sum(n > 0 for n in s) == len(bag) for s in answers)
    lines = [
        f"candidate types {len(possible)}",
        f"equations {len(data)} rank {rank}",
        f"distinct bags {len(answers)}",
        f"bags preserving number of distinct rows {unchanged}",
    ]
    for values, n in sorted(varying.items()):
        lines.append(
            f"multiplicities {','.join(map(str, values))} possible for {n} types"
        )
    for a, n in sorted(totals.items()):
        lines.append(f"changed {a} types in {n} bags")
    return "\n".join(lines)


if __name__ == "__main__":
    unresolved, options, _ = finish(read(SCRATCH / "tatoeba4.rows"), 4, absolute=False)
    print(count(unresolved, options, 4))
