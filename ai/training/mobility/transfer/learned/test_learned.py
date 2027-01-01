"""Test reciprocal choices and the independent selection and review checks."""

# ruff: file-ignore[pytest-unittest-assertion]
from __future__ import annotations

import unittest
from collections import Counter
from fractions import Fraction
from math import comb

from ai.training.mobility.transfer.single.common import Use, table

from .local import group
from .matched import Position, design, matched
from .place import HERE, Sides, choices, titles
from .score import voted
from .search import Training, candidates


class LearningTests(unittest.TestCase):
    """Check positions in constructed examples and replay the saved study."""

    def test_sides(self) -> None:
        """Only the required signed side for A can trigger the warning."""
        e = Sides({"cat", "dog"})
        e.add(["the", "cat", "slept"])
        e.add(["a", "dog", "slept"])
        self.assertEqual(e.novel("dog", "the", "slept"), 1)
        self.assertEqual(group(e, "cat", "dog", "the", "slept"), "A-only")
        self.assertEqual(group(e, "cat", "dog", "slept", "a"), "neither")
        e.add(["the", "dog"])
        self.assertEqual(group(e, "cat", "dog", "the", "slept"), "neither")

    def test_frozen(self) -> None:
        """Each of 606 pairs is represented twice with identical evidence."""
        m = choices(100)
        self.assertEqual(len(m), 1212)
        for a, p in m.items():
            self.assertEqual(m[p.b].b, a)
            self.assertEqual(m[p.b].union, p.union)
        self.assertEqual((m["jumped"].b, m["leaped"].b), ("leaped", "jumped"))
        self.assertEqual((m["jumped"].common, m["jumped"].union), (194, 1786))
        self.assertEqual((m["dog"].b, m["wall"].b), ("horse", "walls"))

    def test_distances(self) -> None:
        """A witnessed wrong distance cannot veto a new triple."""
        fixed = {"shocked": "annoyed", "lady": "gentleman", "uncomfortable": "uneasy"}
        ids = {w: i for i, w in enumerate(fixed.values())}
        offsets = [[0] * 3 for _ in range(3)]
        e = Sides(set(fixed) | set(ids))
        model = Training(fixed, ids, offsets, e)
        t = ["The", "shocked", "lady", "looked", "uncomfortable", "."]
        offsets[0][1] = 1 | (1 << 2)
        result = list(candidates("test", 0, t, model))
        self.assertEqual(len(result), 1)
        self.assertTrue(result[0].admitted)
        self.assertEqual(result[0].changed, "The annoyed gentleman looked uneasy .")
        e.add(["The", "shocked"])
        self.assertFalse(next(candidates("test", 0, t, model)).admitted)
        offsets[0][1] |= 1 << 1
        self.assertEqual(list(candidates("test", 0, t, model)), [])

    def test_match(self) -> None:
        """Do not match two positions in the same paragraph or with a new other side."""
        x = Position(
            "on", "left", "to", known=True, use=Use("doc", 32, 1, ()), key=b"x"
        )
        y = x._replace(known=False, key=b"y")
        z = y._replace(use=Use("doc", 35, 1, ()))
        counts = Counter([b"x", b"y"])
        self.assertIsNone(matched("doc", [x, y], counts))
        self.assertIsNone(matched("doc", [x, z._replace(other="at")], counts))
        self.assertEqual(matched("doc", [x, z], counts), (x, z))
        counts[b"x"] += 1
        self.assertIsNone(matched("doc", [x, z], counts))

    def test_sensitivity(self) -> None:
        """Check the hypothetical sign-test power by exact integer counts."""
        n = 95
        k, p = design(n)
        self.assertEqual(k, 58)
        self.assertLessEqual(
            Fraction(sum(comb(n, i) for i in range(k, n + 1)), 2**n) * 40, 1
        )
        self.assertGreater(
            Fraction(sum(comb(n, i) for i in range(k - 1, n + 1)), 2**n) * 40, 1
        )
        self.assertAlmostEqual(p, 0.896767, places=6)

    def test_disjoint(self) -> None:
        """No selected book enters another evaluation slice."""
        earlier = set()
        for stage, begin, end in [
            ("learned", 2000, 4000),
            ("local", 4000, 5000),
            ("search", 7000, 11000),
            ("matched", 13000, 16000),
            ("extension", 16000, 20000),
        ]:
            books = set(titles(begin, end))
            self.assertFalse(earlier & books)
            earlier.update(books)
            sample = voted(stage)
            self.assertLessEqual({q["doc"] for q in sample}, books)
            for q in sample:
                self.assertIn(q["final"], "PFU")
                if q["agreed"] in {"PP", "FF", "UU"}:
                    self.assertEqual(q["agreed"][0], q["final"])
        for r in table(HERE / "search.tsv"):
            if r["group"] == "search":
                self.assertEqual(r["admitted"], "1")
