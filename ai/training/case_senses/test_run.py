"""Check case and ordering claims against explicit alternatives."""

# ruff: file-ignore[pytest-unittest-assertion]  # Standard library tests.

from __future__ import annotations

import unittest
from collections import Counter
from fractions import Fraction
from itertools import combinations, product, starmap
from unittest.mock import patch

from ai.training.case_senses.next_word import choose
from ai.training.case_senses.observe import Use, Word, observations, overlap, separation
from ai.training.case_senses.run import counts, decision


def sample() -> Word:
    """Left and right preferences can be observed in separate rows."""
    return Word(
        [
            Use(0, 1, ("but", "chew")),
            Use(1, 1, ("this", "be")),
            Use(2, 1, ("it", "be")),
        ],
        [
            Use(3, 1, ("in", "and")),
            Use(4, 1, ("late", "the")),
            Use(5, 1, ("in", "and")),
        ],
        [],
        [],
        (2, 2),
    )


class TestCaseStudy(unittest.TestCase):
    """Simple exhaustive checks independent of corpus preparation."""

    def test_observations(self) -> None:
        """Both anchors must be lowercase words and an article counts only once."""
        lines = [
            ("a", 0, ["May", "is", "over", ".", "In", "May", "he", "left"]),
            ("a", 1, ["in", "May", ".", "or", "in", "May", "we"]),
            ("a", 2, ["this", "may", "be"]),
            ("b", 3, ["the", "May", "show"]),
        ]
        with patch(
            "ai.training.case_senses.observe.articles", return_value=iter(lines)
        ):
            got = list(observations("train", {"may": "may", "May": "may"}))
        self.assertEqual(len(got), 2)
        self.assertIn(got[0][2].row, [1, 2])
        self.assertIn(got[0][2].frame, [("in", "we"), ("this", "be")])
        self.assertEqual(got[1], ("b", "May", Use(3, 1, ("the", "show"))))

    def test_comparison(self) -> None:
        """Compute the mean excess directly over each kind of pair."""
        w = sample()
        n = len(w.lower)

        def matches(a: Use, b: Use) -> int:
            return sum(x == y for x, y in zip(a.frame, b.frame, strict=True))

        same = sum(
            matches(a, b) for g in (w.lower, w.upper) for a, b in combinations(g, 2)
        )
        across = sum(starmap(matches, product(w.lower, w.upper)))
        excess = Fraction(same, n * (n - 1)) - Fraction(across, n * n)
        self.assertEqual(separation(w), excess * 2 * n * n * (n - 1))

    def test_direction(self) -> None:
        """An anchor on the other side does not count."""
        w = sample()._replace(
            lower=[Use(0, 1, ("a", "b"))], upper=[Use(1, 1, ("b", "a"))]
        )
        self.assertEqual(overlap(w), 0)
        self.assertEqual(counts(w)[(0, "a")], 1)
        self.assertEqual(counts(w)[(1, "a")], -1)

    def test_exchange(self) -> None:
        """Exchange the hidden answers and every placement sign must reverse."""
        w = sample()
        delta = counts(w)
        direct = Counter(u.frame for u in w.lower + w.upper)
        pool = delta.copy()
        pool.update(delta)
        self.assertEqual(
            decision(("but", "be"), ("in", "the"), direct, delta, pool)["case"], 9
        )
        for (a, b), (c, d) in product(direct, repeat=2):
            true = decision((a, b), (c, d), direct, delta, pool)
            swapped = decision((a, d), (c, b), direct, delta, pool)
            for key in ("case", "joint", "joint then case", "other words"):
                self.assertEqual(true[key], -swapped[key])

    def test_relabel(self) -> None:
        """Exchanging both labels cannot change which continuations go together."""
        w = sample()
        reverse = w._replace(lower=w.upper, upper=w.lower)
        self.assertEqual(separation(w), separation(reverse))
        for x in counts(w):
            self.assertEqual(counts(w)[x], -counts(reverse)[x])

    def test_next(self) -> None:
        """The choice gets neither the target case nor the held-out answer."""
        w = sample()
        self.assertEqual(choose(w, "but")["inferred"], {"be"})
        self.assertEqual(choose(w, "but")["joint then inferred"], {"chew"})
        self.assertEqual(choose(w, "absent")["joint then pooled"], {"be", "and"})
        new = w._replace(
            test_lower=[Use(74, 1, ("but", "new"))],
            test_upper=[Use(86, 1, ("but", "old"))],
        )
        self.assertEqual(choose(w, "but"), choose(new, "but"))
