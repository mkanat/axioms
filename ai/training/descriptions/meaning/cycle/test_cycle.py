# ruff: file-ignore[pytest-unittest-assertion,pytest-unittest-raises-assertion]
"""Exercise the completed reverse reading without importing any corpus."""

from __future__ import annotations

import unittest
from fractions import Fraction

from ai.training.descriptions.meaning.cycle.choose import (
    RULES,
    Reading,
    offset,
    response,
)
from ai.training.descriptions.meaning.cycle.grade import scores
from ai.training.descriptions.meaning.intervals.choose import Library, Roles


def set_up_book() -> Library:
    """Two placements of a phrase and one adjacent placement with changed widths."""
    result = Library()
    for x, y, dx, dy in (
        (("stone", "bay"), ("ilric",), 2, -1),
        (("hill",), ("grand", "hillan"), -3, 1),
        (("north",), ("west",), -1, -1),
    ):
        result.lookup[y].append((Roles(x, y, dx, dy), Fraction(1, 32)))
    for page in range(2):
        word = ("miner", "guide")[page]
        result.add(
            {
                "x": "stone bay",
                "y": "ilric",
                "dx": "2",
                "dy": "-1",
                "k": word,
                "gap": "from",
                "page": str(page),
            }
        )
        result.add(
            {
                "x": "hill",
                "y": "grand hillan",
                "dx": "-3",
                "dy": "1",
                "k": word,
                "gap": "called the",
                "page": str(page),
            }
        )
    return result


def read(paragraph: str, description: str) -> Reading:
    """Check a single proposal on a fixed, independent dictionary."""
    return Reading.inspect(
        set_up_book(), tuple(paragraph.split()), tuple(description.split())
    )


class CycleTests(unittest.TestCase):
    """Check the reverse reader on a synthetic two-row corpus."""

    def test_signed(self) -> None:
        """Nearest ends correctly measure changed interval widths."""
        self.assertEqual(offset(5, 3, 2), 3)
        self.assertEqual(offset(5, 3, 9), -2)
        with self.assertRaises(ValueError):
            offset(5, 3, 5)
        self.assertIn(
            "filled", read("hill called the smith", "smith grand hillan").checks
        )
        self.assertNotIn(
            "filled", read("hill the called smith", "smith grand hillan").checks
        )
        x = read("north mason", "west mason")
        self.assertIn("position", x.checks)
        self.assertNotIn("gap", x.checks)

    def test_reverse(self) -> None:
        """Reading excludes the current common Mass and requires two others."""
        proposal = read("smith from stone bay", "ilric smith")
        self.assertEqual(
            proposal.checks,
            {"pair", "shared", "prose", "reply", "position", "strict", "gap", "filled"},
        )
        self.assertNotIn("filled", read("guide from stone bay", "ilric guide").checks)
        self.assertNotIn("filled", read("smith at stone bay", "ilric smith").checks)
        self.assertNotIn(
            "strict", read("hill called the smith", "smith grand hillan").checks
        )

    def test_control(self) -> None:
        """Displacing either end leaves different checks active."""
        self.assertEqual(
            read("stone bay from smith", "ilric smith").checks,
            {"pair", "shared", "reply", "flip_x"},
        )
        self.assertEqual(
            read("smith from stone bay", "smith ilric").checks,
            {"pair", "shared", "prose", "flip_y"},
        )
        self.assertEqual(
            read("stone bay from smith", "smith ilric").checks,
            {"pair", "shared", "flip_both"},
        )
        self.assertEqual(
            read("smith stone bay", "ilric smith").checks, {"pair", "shared", "reply"}
        )

    def test_absent(self) -> None:
        """No marker on an ambiguous occurrence, repeated Mass or overlap."""
        self.assertEqual(read("guide stone bay", "ilric smith").checks, {"pair"})
        self.assertEqual(
            read("smith from stone bay smith", "ilric smith").checks, {"pair"}
        )
        self.assertFalse(read("smith from stone bay", "ilric stone smith").checks)
        self.assertFalse(read("smith from stone bay", "ilric ilric smith").checks)
        self.assertFalse(read("ilric smith from stone bay", "ilric smith").checks)
        self.assertFalse(read("stone bay smith from stone bay", "ilric smith").checks)

    def test_equal(self) -> None:
        """A tie cannot cause a change unless a specified literal tiebreaker does."""
        a = read("smith from stone bay", "ilric smith")
        b = read("smith from stone bay", "ilric smith from")
        decision = a.compare(b)
        self.assertEqual(decision["position"], "B")
        self.assertEqual(decision["fraction"], "R")
        self.assertEqual(decision["position_fraction"], "R")
        self.assertEqual(read("", "").compare(a)["fraction"], "R")
        self.assertEqual(a.compare(a)["flip_y"], "N")

    def test_switched(self) -> None:
        """A positioning gain can occur even when literal words favor the rival."""
        written = ("ilric", "smith")
        rival = ("stone", "bay")
        a = read("smith from stone bay", "stone bay")
        b = read("smith from stone bay", "ilric smith")
        ledger = a.compare(b)
        self.assertEqual(set(RULES), ledger.keys())
        self.assertEqual(ledger["fraction"], "I")
        result = scores(rival, written, written, ledger)
        self.assertEqual(result["position"]["fraction_gain"], 1)
        self.assertEqual(result["position"]["keep_first_gain"], 1)
        self.assertEqual(result["fraction"]["position_loss"], 1)
        self.assertFalse(result["count"]["fraction_gain"])

    def test_status(self) -> None:
        """Passes and original article numbers must be retained."""
        self.assertEqual(response("5\t0\tpass\t\n", 5), ())
        self.assertEqual(response("5\t0\tend\tIlric smith\n", 5), ("ilric", "smith"))
        with self.assertRaises(ValueError):
            response("5\t1\tpass\t\n", 5)
        with self.assertRaises(ValueError):
            response("5\t0\tend\t\n", 5)
        with self.assertRaises(ValueError):
            response("5\t0\tpass\t\n", 6)


if __name__ == "__main__":
    unittest.main()
