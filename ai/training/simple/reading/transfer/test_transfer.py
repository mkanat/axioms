# ruff: file-ignore[pytest-unittest-assertion]
"""Test changes of origin with no corpus and an intentionally wrong C alignment."""

from __future__ import annotations

import unittest
from unittest.mock import patch

from ai.training.simple.reading import construct, placement, roles
from ai.training.simple.reading.corpus import Key, words
from ai.training.simple.reading.test_positions import SITE, prepared
from ai.training.simple.reading.transfer import study


class Origins(unittest.TestCase):
    """Keep the new origin relative to the observed suffix of the opening."""

    def test_latest_unique(self) -> None:
        """Skip repeated words, numbers and unchanged positions."""
        a = words("in a large hall on main square in 1910 .")
        b = words("in hall 1910 in a")
        self.assertEqual(study.shift(a, b), -3)
        self.assertEqual(study.shift(a, b[:-1]), 2)
        self.assertEqual(study.shift(a, a[:4]), 0)
        self.assertEqual(study.shift(a, ()), 0)
        self.assertEqual(study.shift(a, ("1910",)), 0)

    def test_displaced(self) -> None:
        """Changing the origin can switch the winning site without any answer key."""
        source = words("first 1940 next short opened 1970 .")
        prefix = ("opened",)
        before = study.Question.ask(source, prefix, (1, 5))
        after = study.Question.ask(
            words("first 1970 next short opened 1940 ."), prefix, (5, 1)
        )
        self.assertEqual(before, after)
        scores = before.distances()
        self.assertEqual(placement.decide("single", scores["nearest"]), 0)
        self.assertEqual(placement.decide("single", scores["anchor"]), 1)
        self.assertEqual(placement.decide("single", scores["reflection"]), 0)

    def test_visibility(self) -> None:
        """Do not examine the same length of Simple text at both cuts."""
        x = words("a b c d")
        y = words("e f g h")
        self.assertIn("changed_first_four", study.labels(x, y))
        self.assertIn("disjoint_first_four", study.labels(x, y))
        self.assertIn("equal_first_four", study.labels(x, x))
        self.assertIn("short", study.labels(x, x[:3]))
        early = dict(study.groups([SITE], 3))
        self.assertIn("short", early)
        self.assertNotIn("changed_first_four", early)

    def test_all_numbers(self) -> None:
        """Keep the equidistant positions, including any rivals outside the exchange."""
        row = words("1940 on 1970 at 1992 .")
        question = construct.Question.ask(0, row, ())
        self.assertEqual([i for i, _ in question.options], [0, 2, 4])
        self.assertEqual([i for i, _ in study.close(question, 3).options], [2, 4])


def synthetic(key: int, *, different: bool = False) -> roles.Article:
    """Construct two paired rows with disjoint signed words."""
    return roles.Article(
        Key("train", "different" if different else "same", key),
        (((-1, "a"),), ((-1, "b"),)),
        (((-1, "x"),), ((-1, "y"),)),
        int(different),
        (5, 9, 8, 11),
    )


class Transfer(unittest.TestCase):
    """Changing C must preserve every contribution from A and B."""

    def test_three_sets(self) -> None:
        """Use an incorrect inferred assignment without repairing it from the answer."""
        known = [synthetic(1), synthetic(2)]
        hidden = [synthetic(3)]
        other = synthetic(4, different=True)
        row, _ = prepared()
        admitted = study.Change(
            other, row._replace(first_half=False, actual=1, proposed=0)
        )
        declined = study.Change(
            other, row._replace(first_half=False, actual=1, proposed=None)
        )
        with patch.object(roles, "train", return_value=(known, hidden)):
            tables = dict(study.inventories([admitted, declined]))
        a = ((-1, "a"), (-1, "x"))
        b = ((-1, "a"), (-1, "y"))
        expected = {
            "actual": (2, 0),
            "crossed": (0, 2),
            "second": (3, 0),
            "add_c": (4, 0),
            "reverse_c": (3, 1),
        }
        for label, inventory in tables.items():
            self.assertEqual(
                (inventory.signed[a], inventory.signed[b]), expected[label]
            )
        self.assertIn("all\t2\t0\t1\t1", study.admissions([admitted, declined]))

    def test_collection_witnesses(self) -> None:
        """A correct added correspondence can be the required second witness."""
        page, q = prepared()
        addition = page._replace(first_half=False, actual=1, proposed=0)
        with patch.object(construct, "evidence", return_value=[page]):
            tables = dict(
                study.themes([study.Change(synthetic(4, different=True), addition)])
            )
        self.assertEqual(study.supply(tables["move"], q)[0], "pass")
        self.assertEqual(study.supply(tables["add_c"], q)[0], "ok")
        self.assertEqual(study.supply(tables["reverse_c"], q)[0], "pass")
        self.assertTrue(study.grade(SITE, study.supply(tables["add_c"], q))[5])


if __name__ == "__main__":
    unittest.main()
