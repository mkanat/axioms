"""Check the third-person alignment and exact permutation control."""

# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]  # Standard library.

from __future__ import annotations

import unittest
from collections import Counter
from itertools import combinations

from .address import Evidence, Frame
from .observe import END
from .pairs import Anchors, Exchange, Record, choose, common, farther, permutation

RULE = (1, -1, -1, 0)
MASS = Anchors("red", "blue", frozenset({"cat"}))
TURN = Exchange(0, "day.1", "x", "y", "AB", ("hello",))


class PairTests(unittest.TestCase):
    """Keep the relation evidence separate from the phrase being completed."""

    def test_anchor(self) -> None:
        """Changing an origin can add or remove a witness."""
        self.assertEqual(MASS.read(("hello", "red", "cat"), 1), 0)
        self.assertEqual(MASS.read(("hello", "red", "cat"), 2), 1)
        self.assertEqual(MASS.read(("blue", "cat", "red", "cat"), 3), -1)
        self.assertEqual(MASS.read(("red", "dog"), 1), 0)

    def test_common(self) -> None:
        """A previous encounter between x and y never votes for its own relation."""
        graph = {
            "x": {"y": -1, "z": 1, "u": -1, "v": 1},
            "y": {"x": -1, "z": 1, "u": -1, "w": -1},
        }
        positions = common(graph, "x", "y")
        self.assertEqual(positions, (1, 0, 0, 1))
        self.assertEqual(choose(positions, RULE), 1)
        self.assertEqual(choose((1, 1, 0, 1), RULE), 0)
        self.assertEqual(choose((0, 0, 0, 2), RULE), 0)

    def test_second_application(self) -> None:
        """Exclude the two shorter routes, even when the endpoint vote has tied."""
        graph = {
            "x": {"z": 1},
            "y": {"u": -1},
            "z": {"x": 1, "u": 1},
            "u": {"z": 1, "y": -1},
        }
        self.assertEqual(common(graph, "x", "y"), (0, 0, 0, 0))
        self.assertEqual(farther(graph, "x", "y", RULE), (0, 1, 0, 0))
        self.assertEqual(farther(graph, "x", "y", RULE, {("u", "x")}), (0, 0, 0, 0))
        self.assertEqual(farther(graph, "x", "y", RULE, {("y", "z")}), (0, 0, 0, 0))
        for a, b in (("x", "u"), ("y", "z")):
            shorter = {k: v.copy() for k, v in graph.items()}
            shorter[a][b] = shorter[b][a] = 1
            self.assertEqual(farther(shorter, "x", "y", RULE), (0, 0, 0, 0))

    def test_shuffle(self) -> None:
        """Compare combinatorial counts with exhaustive small assignments."""
        for n in range(7):
            for a in range(n + 1):
                for b in range(n + 1):
                    left = {str(i): 1 if i < a else -1 for i in range(n)}
                    expected: Counter[int] = Counter()
                    for chosen in combinations(range(n), b):
                        right = {str(i): 1 if i in chosen else -1 for i in range(n)}
                        positions = common({"x": left, "y": right}, "x", "y")
                        expected[choose(positions, RULE)] += 1
                    hit = min(a, b)
                    self.assertEqual(
                        permutation((hit, a - hit, b - hit, n - a - b + hit), RULE),
                        expected,
                    )

    def test_visible_only(self) -> None:
        """Omit the entire unknown tail when requesting a continuation."""
        red = TURN._replace(words=("hello", "red", "cat", "left", END))
        blue = TURN._replace(words=("hello", "blue", "cat", "right", END))
        frame = Frame(TURN.words, [red, blue], MASS)
        graph = {"x": {"z": 1}, "y": {"z": 1}}
        source = Evidence(MASS, Record({}, {}, graph), graph, RULE, set())
        answer = source.forecast(TURN, frame)
        self.assertEqual(answer.baseline, ("blue", "cat", "right", END))
        self.assertEqual(answer.answer, ("red", "cat", "left", END))
        self.assertEqual(answer.selective, answer.answer)
        with self.assertRaisesRegex(ValueError, "matched opening"):
            source.forecast(red, frame)
