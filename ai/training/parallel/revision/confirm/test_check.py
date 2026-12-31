"""Verify group differences, direction controls and prompt independence."""
# ruff: file-ignore[pytest-unittest-assertion]

from __future__ import annotations

import unittest
from collections import Counter
from fractions import Fraction
from itertools import product

from ai.training.parallel.align import tokenize
from ai.training.parallel.revision.blocks import examples, project
from ai.training.parallel.revision.confirm.check import compare, estimate
from ai.training.parallel.revision.confirm.reader import HERE, items, prompt
from ai.training.parallel.revision.signals import locate


class Checks(unittest.TestCase):
    """Count distinctive cells and confirm the data presented to the writer."""

    def test_sets(self) -> None:
        """Check the implementation against literal subsets, including empty sets."""
        options = [
            {(d, 1) for d in (-2, -1, 1) if n & (1 << (d + 2))} for n in range(16)
        ]
        for a, b, c in product(options, repeat=3):
            want = Fraction(len((a - b) & c), len(a - b) or 1) - Fraction(
                len((b - a) & c), len(b - a) or 1
            )
            self.assertEqual(estimate(Counter(a), Counter(b), Counter(c)), want)

    def test_discard(self) -> None:
        """Compare discarding shared cells with removing sign or distance."""
        x = Counter({(1, 2): 4, (1, 3): 1})
        y = Counter({(-1, 2): 1, (1, 3): 1})
        z = Counter({(1, 2): 2, (1, 3): 3})
        r = compare(x, y, z)
        self.assertEqual(r["distinct"], 1)
        self.assertEqual(r["all"], Fraction(1, 2))
        self.assertEqual(r["distance"], 0)
        self.assertEqual(r["side"], 1)
        self.assertEqual(r, {k: -v for k, v in compare(y, x, z).items()})

    def test_questions(self) -> None:
        """Each new wording is isolated, both answers are available and order varies."""
        reserved = set((HERE / "earlier.txt").read_text().split())
        seen = Counter()
        for t in items():
            self.assertFalse(reserved.intersection(t.words))
            for i in (2, 3):
                text = prompt(t, i)
                self.assertNotIn(t.words[5 - i], tokenize(text))
                x, y = examples(text)
                (s,) = locate(x, y)
                self.assertEqual(set(s[:2]), set(t.words[:2]))
                self.assertEqual(s.new, t.words[i])
                seen[s.first == t.words[0]] += 1
                self.assertEqual(
                    {project(q, separate=False) for q in (x, y)},
                    {tokenize("Mino for Zoro."), tokenize("Reno for Zoro.")},
                )
        self.assertEqual(seen, {True: 120, False: 120})


if __name__ == "__main__":
    unittest.main()
