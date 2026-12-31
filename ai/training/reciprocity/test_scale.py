"""Check a frame that widens and later ceases to qualify as narrow."""

# ruff: file-ignore[pytest-unittest-assertion]  # Standard library tests.

from __future__ import annotations

import shutil
import unittest
from array import array
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory

from .align import Matrix, derive, narrow
from .confirm import Exposure, matched
from .scale import evidence, opportunities, scan


class ScaleTests(unittest.TestCase):
    """Check the stream and the matched comparison on small exact cases."""

    def test_group(self) -> None:
        """A matching group with no free choices cannot change an expectation."""
        train = Matrix(["a x b", "a y b", "a z b"])
        pool = narrow(train, guarded=False)[0]
        chosen = {("x", "y")}
        used: Counter[str] = Counter(["x", "y", "z"])
        group, weights = matched(train, pool, set(pool), chosen, Exposure(used))
        self.assertEqual(group, chosen)
        self.assertEqual(weights, dict.fromkeys(pool, 1 / 3))
        used["z"] = 2
        self.assertEqual(
            matched(train, pool, set(pool), chosen, Exposure(used)), (set(), {})
        )

    def test_literal_draw(self) -> None:
        """Within a band, one pair wins outright and two split the last place."""
        rows = []
        for word, left, right in zip("xyzw", "bbbc", "eefg", strict=True):
            rows.extend(
                [
                    f"l {word} r",
                    f"a {word}",
                    f"{left} {word}",
                    f"{word} d",
                    f"{word} {right}",
                ]
            )
        train = Matrix(rows)
        pool = narrow(train, guarded=False)[0]
        chosen = {("w", "x"), ("w", "y")}
        sample, weights = matched(
            train, pool, set(pool), chosen, Exposure(train.uses, literal=True)
        )
        self.assertEqual(sample, chosen)
        self.assertEqual(weights[("x", "y")], 1)
        self.assertEqual(weights[("x", "z")], 0.5)
        self.assertEqual(weights[("y", "z")], 0.5)
        self.assertEqual(sum(weights.values()), len(chosen))

    def test_alignment_control(self) -> None:
        """The control allows an origin that participates in a different link."""
        train = Matrix(
            [
                "i a j",
                "i b j",
                "k a l",
                "k b l",
                "m c n",
                "m d n",
                "u c v",
                "u d v",
                "x p y",
                "x q y",
                "x r y",
                "a p g",
                "c q g",
                "b r g",
            ]
        )
        pool, left, right = narrow(train, guarded=False)
        first, second = derive(pool, left, right)
        controls = opportunities(pool, (left, right), first)
        self.assertEqual(set(second), {("p", "r")})
        self.assertEqual(controls[("p", "q")], controls[("p", "r")])

    @unittest.skipUnless(shutil.which("g++"), "needs the optional PG-19 C++ scanner")
    def test_retirement(self) -> None:
        """The second book corroborates the pair before a sixth filler retires it."""
        train = Matrix(["a x b", "a y b", "q x p"])
        pool = narrow(train, guarded=False)[0]
        # (a,z) shares an endpoint with the original frame. (q,p) has seen x.
        codes = {1: "x", 2: "y", 5: "a", 7: "q", 8: "p"}
        rows = [
            (left, middle, right)
            for left, right in [(3, 4), (5, 6), (7, 8)]
            for middle in (1, 2)
        ]
        rows.extend((3, middle, 4) for middle in (1, 9, 10, 11, 12))
        with TemporaryDirectory() as folder:
            root = Path(folder)
            text = root / "text"
            text.write_bytes(
                array("I", (v for row in rows for v in (*row, 0))).tobytes()
            )
            (root / "input").write_text(
                "6 3\n1 6 18 21 30 33\n18 21 33\n0 1 2\n", encoding="ascii"
            )
            scan(root, text)
            stages = evidence(train, pool, [("x", "y")], codes, root)
        self.assertEqual([p.tokens for p in stages], [3, 6, 18, 21, 30, 33])
        self.assertEqual([p.hits.total() for p in stages], [0, 1, 1, 1, 1, 0])
        self.assertEqual([p.separate.total() for p in stages], [0, 0, 0, 1, 1, 0])
        self.assertEqual(stages[-1].uses, {"x": 4, "y": 3})
        self.assertEqual(stages[-1].books, {"x": 2, "y": 1})
