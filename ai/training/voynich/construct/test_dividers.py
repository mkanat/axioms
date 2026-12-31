"""Check the ordinary dividers against pricing every possible division."""

# ruff: file-ignore[pytest-unittest-assertion]
from __future__ import annotations

import unittest
from itertools import product
from math import inf, log
from typing import TYPE_CHECKING, ClassVar

from .chains import Chain
from .data import END, START, Text
from .dividers import SPACE, WIDTHS, Spaced, Words

if TYPE_CHECKING:
    from collections.abc import Iterator

    from .data import Line, Rows


def divisions(signs: str) -> Iterator[Line]:
    """Every way of cutting a string."""
    for cuts in product(("", SPACE), repeat=len(signs) - 1):
        text = "".join(a + b for a, b in zip(signs, (*cuts, ""), strict=True))
        yield tuple(text.split())


class TestDividers(unittest.TestCase):
    """A two-letter language with some repeated words."""

    rows: ClassVar[Rows] = [("ab", "b", "aab"), ("b", "ab"), ("aab", "ab", "ba")]
    streams = tuple("".join(p) for n in range(1, 8) for p in product("ab", repeat=n))

    def test_words(self) -> None:
        """The chosen division has the lowest total cost of all."""
        text = Text(self.rows)
        model = Words(text, Chain(text.words, 1, tokens=True))
        model.longest = 8
        for s in self.streams:
            best = min(sum(map(model.cost, row)) for row in divisions(s))
            answer = model.divide(tuple(s))
            if best == inf:
                self.assertEqual(answer, ())
            else:
                self.assertEqual("".join(answer), s)
                self.assertAlmostEqual(sum(map(model.cost, answer)), best)

    def test_spaced(self) -> None:
        """The same check with a chain that crosses the spaces."""
        for k in WIDTHS:
            model = Spaced(self.rows, k)

            def price(row: Line, model: Spaced = model, k: int = k) -> float:
                line = (*(START,) * k, *SPACE.join(row), END)
                return -sum(
                    log(model.chance(line[i - k : i], line[i]))
                    for i in range(k, len(line))
                )

            for s in self.streams:
                answer = model.divide(tuple(s))
                self.assertEqual("".join(answer), s)
                self.assertAlmostEqual(price(answer), min(map(price, divisions(s))))

    def test_chances(self) -> None:
        """Shares of every sign, with one unseen, add up to one after any run."""
        model = Spaced(self.rows, 2)
        signs = [*model.next[()], "z"]
        for past in list(model.next):
            total = sum(model.chance(past, s) for s in signs)
            self.assertAlmostEqual(total, 1)


if __name__ == "__main__":
    unittest.main()
