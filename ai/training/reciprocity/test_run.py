"""Exercise the recursion and the distinction between columns and witnessed rows."""

# ruff: file-ignore[pytest-unittest-assertion]  # Standard library tests.

from __future__ import annotations

import unittest

from .align import Matrix, centers, derive, narrow, neighbors, origins
from .confirm import witnessed
from .run import control, direct


class ReciprocityTests(unittest.TestCase):
    """Use short examples with explicit signed positions and expected proof depths."""

    def test_layers(self) -> None:
        """A left substitution enables a right substitution one pass later."""
        rows = [
            "a X b",
            "a y b",
            "c x d",
            "c y d",
            "e p f",
            "e q f",
            "x q g",
            "y p g",
            "h j i",
            "h k i",
            "u j p",
            "u k q",
            "v w j",
        ]
        matrix = Matrix(rows)
        pool, left, right = narrow(matrix, guarded=True)
        layers = list(derive(pool, left, right))
        self.assertEqual(
            [set(layer) for layer in layers], [{("x", "y")}, {("p", "q")}, {("j", "k")}]
        )
        self.assertEqual(layers[1][("p", "q")], (("e", "f"), ("y", "g"), ("x", "g")))
        pairs = set().union(*layers)
        offered = set().union(*origins(matrix, ("v", "k"), neighbors(pairs)))
        self.assertEqual(offered, {"w"})
        self.assertNotIn(("v", "k"), matrix.frames)
        self.assertEqual(control(matrix, pool, set(layers[0]), pairs, 0), pairs)

    def test_independent(self) -> None:
        """A repeated anchor and a circular dependency both fail to start a proof."""
        matrix = Matrix(
            [
                "a x b",
                "a y b",
                "a x c",
                "a y c",
                "e p f",
                "e q f",
                "p x g",
                "q y g",
                "x p h",
                "y q h",
            ]
        )
        self.assertEqual(list(derive(*narrow(matrix, guarded=False))), [])

    def test_positions(self) -> None:
        """A joint observation outranks two separate observations."""
        matrix = Matrix(["a p b", "a q c", "d q b", "a w b", "b z a"])
        self.assertEqual(direct(matrix, ("a", "b")), {"p", "w"})
        self.assertEqual(direct(matrix, ("d", "c")), {"q"})
        self.assertEqual(direct(matrix, ("b", "a")), {"z"})
        self.assertEqual(direct(matrix, ("c", "d")), set())
        links = neighbors([("p", "q"), ("q", "t")])
        self.assertEqual(list(centers(matrix, ("a", "b"), links)), [{"q"}])

    def test_guard(self) -> None:
        """Only one Mass acquires many additional signed columns."""
        matrix = Matrix(
            ["a x b", "a y b", "c x d", "c y d", *(f"i{i} x j{i}" for i in range(20))]
        )
        self.assertIn(("x", "y"), narrow(matrix, guarded=False)[0])
        self.assertNotIn(("x", "y"), narrow(matrix, guarded=True)[0])

    def test_new_witness(self) -> None:
        """A new observation can complete an old frame or supply both occupants."""
        train = Matrix(["a x b", "a y b", "u x v"])
        pool = narrow(train, guarded=False)[0]
        pair = {("x", "y")}
        extra = Matrix(["u y v"])
        self.assertEqual(witnessed(train, extra, pool, {}), (pair, set()))
        extra = Matrix(["u x v", "u y v"])
        self.assertEqual(witnessed(train, extra, pool, {}), (pair, pair))
        crowded = Matrix([f"u {fill} v" for fill in "yabcd"])
        self.assertEqual(witnessed(train, crowded, pool, {}), (set(), set()))
