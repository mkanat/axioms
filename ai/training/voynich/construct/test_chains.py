"""Check the chain against literal enumeration."""

# ruff: file-ignore[pytest-unittest-assertion]
from __future__ import annotations

import unittest
from collections import Counter
from itertools import product
from math import exp, inf
from typing import ClassVar

from .chains import SETTINGS, Chain, choose


class TestChain(unittest.TestCase):
    """Small alphabets allow every short spelling to be priced directly."""

    words: ClassVar[Counter[str]] = Counter(
        {"ab": 3, "abb": 1, "ba": 2, "aab": 1, "b": 1}
    )

    def test_ranking(self) -> None:
        """The search returns the same order as pricing every possible spelling."""
        for k, tokens in SETTINGS:
            chain = Chain(self.words, k, tokens=tokens)
            every = ("".join(p) for n in range(1, 11) for p in product("ab", repeat=n))
            priced = sorted(
                (round(chain.price(w), 9), w) for w in every if w not in self.words
            )
            priced = [x for x in priced if x[0] < inf]
            offers = chain.ranked(8)
            self.assertEqual(
                [round(chain.price(w), 9) for w in offers], [c for c, _ in priced[:8]]
            )
            self.assertFalse(set(offers) & self.words.keys())

    def test_probability(self) -> None:
        """The price agrees with counting each adjacent pair directly."""
        chain = Chain(self.words, 1, tokens=True)
        follow = Counter(
            pair
            for word, n in self.words.items()
            for pair in zip("<" + word, word + ">", strict=True)
            for _ in range(n)
        )
        total = Counter[str]()
        for (a, _), n in follow.items():
            total[a] += n
        expected = 1.0
        for pair in zip("<ab", "ab>", strict=True):
            expected *= follow[pair] / total[pair[0]]
        self.assertAlmostEqual(exp(-chain.price("ab")), expected)

    def test_choice_uses_training_groups(self) -> None:
        """Confirmations inside training decide, with short type chains on ties."""
        setting, hits = choose([[("ab",)], [("ab",)]])
        self.assertEqual(setting, SETTINGS[0])
        self.assertEqual(set(hits.values()), {0})


if __name__ == "__main__":
    unittest.main()
