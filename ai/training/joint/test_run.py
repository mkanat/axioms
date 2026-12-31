"""Small witnesses for reciprocal two-blank completion."""

# ruff: file-ignore[pytest-unittest-assertion]  # Standard library tests.
from __future__ import annotations

from unittest import TestCase

from ai.training.joint.run import Links, Matrix, credit


class JointTest(TestCase):
    """Check signed geometry, separate witnesses, recombination and scoring."""

    def test_direction(self) -> None:
        """Identical visible columns leave four choices until the blanks interact."""
        matrix = Matrix(["The red fox ran", "The blue cat ran", "cat red"])
        fills = matrix.fill("the", "", "ran")
        self.assertEqual(len(fills.choices["rows"]), 4)
        self.assertEqual(fills.joined, 2)
        self.assertCountEqual(
            fills.choices["signed"], [("red", "fox"), ("blue", "cat")]
        )
        self.assertEqual(fills.choices["reverse"], [("red", "cat")])
        self.assertEqual(credit(fills.choices["signed"], ("red", "fox")), (0.5, 1.0))

    def test_separated(self) -> None:
        """Only positions at distance two join the blanks across the comma."""
        matrix = Matrix(["the dog , cat ran", "the wolf , fox ran", "dog fox"])
        fills = matrix.fill("the", ",", "ran")
        self.assertCountEqual(
            fills.choices["signed"], [("dog", "cat"), ("wolf", "fox")]
        )
        self.assertEqual(matrix.witnesses(("the", ",", "ran"), "dog", "cat"), [1, 1, 1])

    def test_recombination(self) -> None:
        """Row fragments can support a four-token window absent from training."""
        matrix = Matrix(
            [
                "the brown fox ran",
                "the red dog ran",
                "the red fox slept",
                "a red fox ran",
            ]
        )
        fills = matrix.fill("the", "", "ran")
        self.assertEqual(fills.choices["aligned"], [("red", "fox")])
        self.assertEqual(fills.choices["update"], [("red", "fox")])

    def test_update(self) -> None:
        """An independent leader can rule out the other provisional Mass."""
        matrix = Matrix(
            ["the red fox ran"] * 3
            + ["the blue cat ran"] * 2
            + ["the tiny cat ran"] * 2
        )
        fills = matrix.fill("the", "", "ran")
        self.assertEqual(fills.choices["rows"], [("red", "cat")])
        self.assertEqual(fills.choices["update"], [("red", "fox")])

    def test_fixed_point(self) -> None:
        """Following a tied branch can help, yet unreachable pairs stay out."""
        links = Links()
        links.add((1,), "a", "x")
        links.add((2,), "a", "y")
        links.add((3,), "b", "y")
        links.add((3,), "b", "z")
        links.add((4,), "c", "z")
        links.add((5,), "d", "w")
        self.assertEqual(
            list(links.follow([("a", "x")])),
            [[("a", "y")], [("b", "y")], [("b", "y"), ("b", "z")], [("c", "z")]],
        )
        self.assertEqual(links.best.pairs, [("d", "w")])

    def test_unseen_pair(self) -> None:
        """Keep the independent choices when no pair has been observed."""
        matrix = Matrix(
            [
                "a red book fell",
                "the red dog ran",
                "a small cat slept",
                "the big cat ran",
            ]
        )
        fills = matrix.fill("a", "", "ran")
        self.assertEqual(fills.joined, 0)
        self.assertEqual(fills.choices["aligned"], [("red", "cat")])
        self.assertEqual(fills.first["red"], (0, 1, 1))
        self.assertEqual(matrix.fill("missing", "", "ran").choices["rows"], [])
        self.assertEqual(credit([], ("red", "cat")), (0.0, 0.0))
