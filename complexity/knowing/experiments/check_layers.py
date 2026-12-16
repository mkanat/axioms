"""Optimize every adaptive strategy on a tiny instance of §18's counting problem."""

from __future__ import annotations

from fractions import Fraction
from functools import cache
from itertools import product

from .check import equal, require

# A world has a two-bit truth, one hidden position, and two replies.
type World = tuple[int, int, int, int]


def _worlds() -> list[World]:
    # Second table entry can depend on both earlier cells and on the truth.
    return [
        (truth, pin, first, second)
        for truth, pin, first, second in product(range(4), repeat=4)
        if first != truth and second != (truth ^ pin ^ first)
    ]


def _answers(w: World) -> tuple[int, ...]:
    truth, pin, first, second = w
    # Expose whole wrong sheets. Other queries ask for one specific
    # answer bit at one specific location. A failed query may be retried.
    return (
        first,
        second,
        *(int(pin == y and truth % 2 == bit) for y in range(4) for bit in range(2)),
    )


def _partition(answers: list[tuple[int, ...]]) -> list[tuple[int, ...]]:
    rows: list[tuple[int, ...]] = []
    for column in zip(*answers, strict=True):
        cells = tuple(
            sum(1 << i for i, x in enumerate(column) if x == v)
            for v in sorted(set(column))
        )
        equal(sum(x.bit_count() for x in cells), len(answers))
        rows.append(cells)
    return rows


def main() -> None:
    """Prove a finite optimum by dynamic programming over reachable pools."""
    worlds = _worlds()
    equal(len(worlds), 144)
    query = _partition([_answers(w) for w in worlds])
    truth = _partition([(w[0],) for w in worlds])[0]
    equal(len(query), 10)
    equal(tuple(x.bit_count() for x in truth), (36,) * 4)
    all_worlds = (1 << len(worlds)) - 1

    @cache
    def best(pool: int, depth: int) -> int:
        stop = max((pool & y).bit_count() for y in truth)
        if not depth or stop == pool.bit_count():
            return stop
        # Any query can simulate stopping by ignoring its answer.
        return max(sum(best(pool & a, depth - 1) for a in split) for split in query)

    record = []
    for depth in range(6):
        optimum = best(all_worlds, depth)
        ceiling = min(len(worlds), 36 * Fraction(4, 3) ** depth)
        require(optimum <= ceiling)
        record.append(optimum)
        print(f"{depth} queries gave {optimum} of 144 exact, upper bound {ceiling}")
    equal(record, [36, 48, 60, 76, 92, 108])
    # Here the maximum rate 4/3 is attained on the very first query.
    equal(Fraction(record[1], record[0]), Fraction(4, 3))


if __name__ == "__main__":
    main()
