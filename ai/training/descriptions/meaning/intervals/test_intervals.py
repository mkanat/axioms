# ruff: file-ignore[pytest-unittest-assertion]
"""Two-ended interval tests independent of any released article."""

from __future__ import annotations

import unittest
from collections import Counter
from fractions import Fraction

from ai.training.descriptions.meaning.intervals.choose import (
    POLICIES,
    Filling,
    Library,
    Roles,
    Shape,
)
from ai.training.descriptions.meaning.intervals.grade import Comparison
from ai.training.descriptions.meaning.intervals.learn import Arrangement
from ai.training.descriptions.meaning.intervals.phrase import Phrase


class TestInterval(unittest.TestCase):
    """A common end can move while the earlier interval is retained."""

    def test_first_only(self) -> None:
        """A later successful phrase need not continue the first occurrence."""
        phrase = Phrase(("guide",), ("from",), ("doran",))
        p = ("guide", "in", "doran", "guide", "from", "doran")
        scores = phrase.score(p)
        self.assertEqual(scores["complete"], 1)
        self.assertEqual(scores["first_next"], 0)
        self.assertEqual(scores["first_exact"], 0)
        alternatives: Counter[tuple[str, ...]] = Counter(
            {("in",): 3, ("of",): 2, ("from",): 1}
        )
        result = Comparison.score(phrase, p, alternatives)
        self.assertEqual(result.n, 5)
        self.assertEqual(result.wins, 3)
        self.assertTrue(result.correct)

    def test_order(self) -> None:
        """Recover punctuation and direction using each nearest end."""
        e = [0] * 90
        e[8] = 0
        e[9] = 2
        e[10:13] = [14, 12, 5]
        e[26:28] = [2, 5]
        e[59] = -3
        a = Arrangement((1,), (2,), 3, -1)
        self.assertEqual(a.observe(tuple(e), bytes([3] * 16)), (5, (12, 14)))
        e[8] = 1
        e[18:21] = [14, 12, 5]
        e[26:28] = [5, 2]
        e[58] = 3
        b = Arrangement((1,), (2,), -3, 1)
        self.assertEqual(b.observe(tuple(e), bytes([3] * 16)), (5, (14, 12)))
        e[58] = 2
        self.assertIsNone(b.observe(tuple(e), bytes([3] * 16)))

    def test_exclude(self) -> None:
        """Exclude the requested anchor even when it supplied several observations."""
        witnesses = Filling(("from",))
        for page, name in enumerate(("guide", "guide", "miner", "miner", "pilot")):
            witnesses.add(page, name)
        answer = witnesses.candidate("guide", POLICIES["varied"])
        self.assertIsNotNone(answer)
        if answer:
            self.assertEqual(answer.earlier, "miner")
            self.assertEqual(answer.page, 2)
            self.assertEqual(answer.articles, 3)
            self.assertEqual(answer.variation, 2)

    def test_ballots(self) -> None:
        """Prefer more different anchors or more articles in a controlled disagreement."""
        role = Roles(("doran",), ("dorani",), 2, -1)
        library = Library()
        library.lookup[role.y].append((role, Fraction(1, 12)))
        a = Filling(("from",))
        for page, name in enumerate(("guide", "miner", "pilot")):
            a.add(page, name)
        b = Filling(("in",))
        for page, name in enumerate(("guide", "miner", "miner", "miner")):
            b.add(page, name)
        library.gaps[role] = {a.gap: a, b.gap: b}
        potential = list(library.positions(("dorani", "queld")))
        self.assertEqual(potential, [Shape(role, 0, "queld", Fraction(1, 12))])
        varied = library.choose(potential[0], POLICIES["varied"])
        common = library.choose(potential[0], POLICIES["counts"])
        self.assertIsNotNone(varied)
        self.assertIsNotNone(common)
        if varied and common:
            self.assertEqual(varied.words.gap, a.gap)
            self.assertEqual(common.words.gap, b.gap)
            self.assertFalse(varied.seen)
        self.assertFalse(list(library.positions(("dorani", "queld", "doran"))))
        self.assertFalse(list(library.positions(("dorani", "queld", "queld"))))
        self.assertFalse(list(library.positions(("dorani", "queld", "dorani"))))
        self.assertFalse(list(library.positions(("queld", "dorani"))))


if __name__ == "__main__":
    unittest.main()
