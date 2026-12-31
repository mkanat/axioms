"""Test the two independent changes of origin on short text fixtures."""

# ruff: file-ignore[pytest-unittest-assertion]  # Standard-library tests.

from __future__ import annotations

import tempfile
import unittest
from fractions import Fraction
from itertools import combinations
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.bridges.further.longer.rows import (
    Frame,
    Origins,
    candidates,
    changes,
    disjoint,
    frame_at,
    select,
)
from ai.training.bridges.sets import Words
from ai.training.completion.index import Index, build

if TYPE_CHECKING:
    from ai.training.bridges.further.longer.rows import (
        At,
        Conditions,
    )

FRAME = Frame(0, 1, 0, 1, 1, 2)
WORDS = ("x", "y", "u", "v")
PRIORITY = {"x": (1, 2), "y": (0, 3), "u": (0, 5), "v": (0, 7)}
STARTS = [2, 3, 4, 5, 6, 7, 8]


class TestFrames(unittest.TestCase):
    """Require disjoint witnesses and keep the same exclusions on both sides."""

    def test_four_books(self) -> None:
        """Prefer the earliest possible assignment of four different books."""
        rows: Conditions = {
            (1, 3): [(0, "x", 2), (0, "x", 3), (1, "y", 2)],
            (4, 5): [(0, "u", 5), (1, "v", 7)],
        }
        available = changes(rows, PRIORITY, set(), STARTS, None)[(0, 1)]
        win = select(FRAME, available, set())
        if win is None:
            self.fail("Missing valid assignment")
        self.assertEqual(win.words, WORDS)
        self.assertEqual(win.ends, (3, 2, 5, 7))
        self.assertEqual(disjoint([win, win]), [win])
        rows[(1, 3)].remove((0, "x", 3))
        pool = changes(rows, PRIORITY, set(), STARTS, None)[(0, 1)]
        self.assertIsNone(select(FRAME, pool, set()))

    def test_disallow_all_pairs(self) -> None:
        """Block any of the six existing links before the digest choice."""
        rows: Conditions = {
            (1, 3): [(0, "x", 2), (1, "y", 3)],
            (4, 5): [(0, "u", 5), (1, "v", 7)],
        }
        for pair in combinations(sorted(WORDS), 2):
            pool = changes(rows, PRIORITY, {pair}, STARTS, None)[(0, 1)]
            self.assertIsNone(select(FRAME, pool, {pair}))

    def test_hidden_alternative(self) -> None:
        """A word omitted by the cap must still rule out a crossed alignment."""
        rows: Conditions = {
            (1, 3): [(0, "x", 2), (1, "y", 3)],
            (4, 5): [(0, "u", 5), (1, "v", 7), (0, "x", 6)],
        }
        available = changes(rows, PRIORITY, set(), STARTS, 1)[(0, 1)]
        self.assertEqual([(p.x, p.y) for p in available], [("x", "y"), ("u", "v")])
        self.assertIsNone(select(FRAME, available, set()))

    def test_direction(self) -> None:
        """Recover the same four words at both signed positions for every distance."""
        root = Words(("g", "h", "f", "e"), 0, 0, 0, Fraction(1, 2))
        observations: dict[str, At] = {w: (i % 2, 3, 2, i) for i, w in enumerate(WORDS)}
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)
            source = path / "rows"
            for sign in (1, -1):
                rows = []
                for i, w in enumerate(WORDS):
                    x, y = ("p", "q") if i < 2 else ("s", "t")
                    old = root.words[i % 2]
                    inner = f"{old} {w}" if sign == 1 else f"{w} {old}"
                    rows.append(f"{x} l {inner} r {y}")
                source.write_text(
                    "\n".join([*rows, "g x right only", "left only g x"]),
                    encoding="utf-8",
                )
                build(source, path)
                t = Index(path)
                origins = Origins(t, list(t.starts), [root], set())
                for panel in ("both", "second", "third"):
                    (win,) = candidates(origins, 0, sign, observations, panel)
                    self.assertEqual(win.words, WORDS)
                    self.assertTrue(win.frame.proposed([root]))
                    self.assertFalse(win.frame.proposed([root._replace(winner=2)]))
                    p, q = win.outer[:2]
                    self.assertEqual(
                        p >= 0, panel == "both" or (panel == "second") == (sign == -1)
                    )
                    self.assertEqual(
                        q >= 0, panel == "both" or (panel == "second") == (sign == 1)
                    )
                self.assertIsNone(frame_at(t, t.starts[4] + 1, 1, "both"))
                self.assertIsNone(frame_at(t, t.starts[5] + 3, 1, "both"))
                self.assertEqual(
                    frame_at(t, t.starts[4] + 1, 1, "second"),
                    ((0, t.ids["right"]), (-1, t.ids["only"])),
                )
