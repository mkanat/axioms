# ruff: file-ignore[pytest-unittest-assertion]
"""Small examples with no outside estimates of sentence correctness."""

from __future__ import annotations

import unittest
from collections import Counter
from fractions import Fraction
from itertools import product

from ai.training.simple.mobility.admit import Edit
from ai.training.simple.mobility.answers import Article, contains, correct, outcome
from ai.training.simple.mobility.blind.assess import decisions
from ai.training.simple.mobility.changes import assess
from ai.training.simple.mobility.direct import uses
from ai.training.simple.mobility.positions import METHODS, Claim, Entry, Support
from ai.training.simple.mobility.prefer import evidence, ranking
from ai.training.simple.mobility.rankings import (
    Choice,
    compare,
    disjoint,
    ratios,
    verdicts,
)

PORT = Entry(("a", "port"), ("one", "harbor"), 1, 3)


def example(source: str, target: str) -> Article:
    """Keep punctuation and boundary positions."""
    words = tuple(target.split())
    return Article(
        tuple(source.split()),
        words,
        ("<start>", *words, "<end>"),
        source == target,
        0,
        clean=True,
        order=b"",
    )


class TestEvaluation(unittest.TestCase):
    """Check outcome denominators including abstentions and missing evidence."""

    def test_contiguous(self) -> None:
        """Use complete intervals and respect overlapping occurrences."""
        for i in range(6):
            for j in range(1, 4):
                for row in product(("a", "b"), repeat=i):
                    for phrase in product(("a", "b"), repeat=j):
                        self.assertEqual(contains(row, phrase), bool(uses(row, phrase)))

    def test_blanks(self) -> None:
        """Code blank separately from neither, both and either."""
        cases = ("some station", "a port", "one harbor", "one harbor at a port", "")
        self.assertEqual(
            [outcome(example("a port", b), PORT) for b in cases], list(range(5))
        )

    def test_slot(self) -> None:
        """Require both neighbors and keep any visible Start or End marker."""
        self.assertTrue(correct(example("a port in", "one harbor in"), 0, PORT, PORT.y))
        self.assertFalse(
            correct(example("a port in", "just one harbor in"), 0, PORT, PORT.y)
        )
        case = example("x at a port in y", "z at one harbor in y")
        self.assertTrue(correct(case, 2, PORT, PORT.y))
        self.assertFalse(correct(case, 2, PORT, PORT.y, 3))
        where = Edit(0, 2, 2, 12, 1, 2, 3, 1)
        status = assess(case, PORT, where, ("x", "at", "one", "harbor", "in", "y"))
        self.assertEqual(status.gain, 1)
        self.assertEqual(status.placed, 1)
        self.assertFalse(status.y_full)

    def test_exact_shares(self) -> None:
        """Separate missing ballots, opposed ballots and exact ties."""
        self.assertEqual(compare(0, 0, 1, 2), 2)
        self.assertEqual(compare(4, 6, 6, 9), 0)
        self.assertEqual(compare(10**20 + 1, 10**20, 1, 1), 1)
        a = Support(13, 0, 2, 1, 0)
        b = Support(13, 1, 1, 0, 0)
        self.assertEqual(ratios(a, b), 1)
        left = dict.fromkeys(METHODS, a)
        right = dict.fromkeys(METHODS, a)
        right["joint"] = b
        signs = verdicts(Claim(0, 1, 2, left), Claim(0, 2, 1, right))
        self.assertEqual(signs[METHODS.index("joint")], 1)
        self.assertEqual(signs[METHODS.index("left")], 0)

    def test_disjoint(self) -> None:
        """Keep an article and an exchange at most once in the strict subset."""
        pairs = [Choice(n % 5, n, n + 1, (n % 3 - 1,)) for n in range(16)]
        sample = list(disjoint(pairs))
        pages = Counter(v for p in sample for v in (p.for_x, p.for_y))
        self.assertTrue(3 <= len(sample) <= 5)
        self.assertEqual(len(pages), 2 * len(sample))
        self.assertEqual(len({p.k for p in sample}), len(sample))
        self.assertEqual(sample, list(disjoint(list(reversed(pairs)))))

    def test_prior(self) -> None:
        """Assign the correct denominators to each directional observation."""
        data = {
            "near_x_simple": 6,
            "near_y_en": 12,
            "near_x_en": 2,
            "near_y_simple": 4,
            "near_back": 2,
            "near_forward": 2,
            "near_fresh": 0,
        }
        values = [
            evidence(data, name, relative=True)
            for name in ("near_back", "near_forward", "near_fresh")
        ]
        self.assertEqual(values, [Fraction(1, 9), Fraction(1, 3), Fraction(0)])
        self.assertEqual(ranking([*values, Fraction(2, 18)]), [1, 2, 0, 1])

    def test_ratings(self) -> None:
        """Unanimous or divided support is distinct from local fluency."""
        full = decisions("EYF", "EYF")
        self.assertTrue(full[4] and full[5])
        partial = decisions("BYA", "EYF")
        self.assertTrue(partial[4])
        self.assertFalse(partial[5])
        contradiction = decisions("DCF", "DCF")
        self.assertTrue(contradiction[2] and contradiction[3])
        self.assertFalse(contradiction[4])
        divided = decisions("DCF", "MUU")
        self.assertTrue(divided[6] and divided[7])
        self.assertFalse(divided[2])
