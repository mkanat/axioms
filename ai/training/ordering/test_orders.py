"""Check the compact order masks against direct reasoning on a tiny corpus."""

from __future__ import annotations

from fractions import Fraction
from itertools import pairwise, permutations
from typing import TYPE_CHECKING

from ai.training.ordering.orders import END, START, Orders
from ai.training.ordering.run import audit, inventories

if TYPE_CHECKING:
    from ai.training.ordering.orders import Row


def _check(actual: object, expected: object) -> None:
    if actual != expected:
        raise AssertionError(f"Expected {expected}, got {actual}")


def test_repeated_mass() -> None:
    """Equal letters stand for separate occurrences but give six orders."""
    space = Orders(4)
    bag = ("a", "a", "b", "b")
    _check(space.credit(bag, bag, space.all), (1 / 6, 2, 6))
    _check(space.credit(bag, bag, 0), (0, 0, 0))
    _check(len(list(space.display(bag, space.all))), 6)


def test_direction() -> None:
    """Unsigned evidence admits reflection, while signed evidence resolves it."""
    row = ("d", "b", "a", "c")
    bag = tuple(sorted(row))
    space = Orders(4)
    copies, seen = audit([("x", *row, "y")], {bag})
    _check(copies, {bag})
    masks = space.geometry(bag, seen, space.all)
    _check(set(space.display(bag, masks["unsigned"])), {row, row[::-1]})
    _check(list(space.display(bag, masks["signed"])), [row])
    _check(masks["strict"], 0)


def test_distant_origins() -> None:
    """Two different orders can agree on every consecutive pair and triple."""
    actual = tuple("abxabyab")
    other = tuple("abyabxab")
    bag = tuple(sorted(actual))
    space = Orders(len(bag))
    _, seen = audit([actual], {bag})
    _, _, counts = next(inventories([actual], {bag}))
    _, local = space.rank(bag, counts, normalized=True)
    _check(set(space.display(bag, local)), {actual, other})
    masks = space.geometry(bag, seen, local)
    _check(list(space.display(bag, masks["signed"])), [actual])
    _check(list(space.display(bag, masks["extended"])), [actual])


def test_transfer() -> None:
    """A rare word inherits only positions of a different, common Mass."""
    rows: list[Row] = [("my", "bat")]
    rows.extend([("the", "hat")] * 6)
    bag = ("a", "my", "bat", "the")
    data = {mode: (labels, counts) for mode, labels, counts in inventories(rows, {bag})}
    names, counts = data["last"]
    _check(counts[("the", names["bat"], END)], 6)
    _check(counts[(names["bat"],)], 6)
    _check(data["first"][1][(data["first"][0]["bat"],)], 0)


def test_ranking() -> None:
    """Compare sorted normalized witness counts to the bitset algorithm."""
    rows: list[Row] = [("a", "b", "a", "d"), ("x", "a", "c", "a", "d"), ("c", "b", "d")]
    bag = ("a", "a", "b", "c", "d")
    _, _, counts = next(inventories(rows, {bag}))
    space = Orders(len(bag))

    def score(row: Row) -> tuple[list[Fraction], list[Fraction]]:
        extended = (START, *row, END)

        def support(event: Row) -> Fraction:
            return Fraction(counts[event], min(counts[(w,)] for w in event))

        return (
            sorted(support(extended[i : i + 3]) for i in range(len(row))),
            sorted(support(edge) for edge in pairwise(extended)),
        )

    _, mask = space.rank(bag, counts, normalized=True)
    scores = {row: score(row) for row in permutations(bag)}
    best = max(scores.values())
    _check(set(space.display(bag, mask)), {r for r, v in scores.items() if v == best})


if __name__ == "__main__":
    test_repeated_mass()
    test_direction()
    test_distant_origins()
    test_transfer()
    test_ranking()
