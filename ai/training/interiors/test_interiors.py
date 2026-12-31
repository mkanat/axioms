"""Small row, position, independent rating and copy tests for free interiors."""

# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]  # Standard library tests.

from __future__ import annotations

import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from ai.training.beyond.run import Writer
from ai.training.completion.evaluate import key
from ai.training.completion.index import Index, build
from ai.training.interiors.audit import one_gap_away, single_gap, verify
from ai.training.interiors.display import (
    JUDGES,
    Match,
    panels,
    parse,
    reverse,
    reversed_tails,
)
from ai.training.interiors.run import (
    Around,
    Topic,
    align,
    intervals,
    novel,
    sample,
    sources,
)
from ai.training.interiors.score import correspondence
from ai.training.interiors.similar import Agreement, Columns, supported
from ai.training.interiors.study import HERE, Output, prompts, shifted
from ai.training.interiors.trace import witness


def small(path: Path, rows: list[str]) -> Index:
    """Open a fresh tiny occurrence table."""
    path.mkdir(parents=True, exist_ok=True)
    file = path / "train"
    file.write_text("".join(line + "\n" for line in rows), encoding="utf-8")
    build(file, path / "index")
    return Index(path / "index")


class InteriorTest(unittest.TestCase):
    """Keep the two sources, the changed span and the full answer distinct."""

    def test_join(self) -> None:
        """Check a candidate absent from every row but present four at a time."""
        rows = [
            "snow sailor turns high above the smooth stones near his old camp .",
            "snow the pale cliffs near , here",
            "high above the pale cliffs",
            "pale cliffs near his old",
        ]
        with tempfile.TemporaryDirectory() as folder:
            t = small(Path(folder), rows)
            p = t.encode(["snow", "sailor", "turns"])
            w = Writer(t, list(t.starts[:-1]))
            options = align(sources(w, p, 20), 10)
            near = Around(t.starts[1], t.starts[1], t.starts[2] - 1, 1)
            topic = Topic([p[0]], [near], {})
            (c,) = intervals(t, options, topic)
            self.assertEqual((c.start, c.before, c.after), (3, 1, 1))
            self.assertTrue(supported(t, c))
            self.assertTrue(novel(t, c.body()))
            self.assertIs(witness(t, list(c.body())), None)
            self.assertEqual(witness(t, list(c.body()[2:6])), t.starts[1] + 1)
            trial = Output.changed(w, c)
            self.assertEqual(verify(w, trial, p, {p[0]}, "both")["length_2"], 1)
            self.assertEqual(verify(w, trial, p, {p[0]}, "both")["one_gap"], 0)
            with self.assertRaises(ValueError):
                verify(w, trial._replace(swap=trial.swap + 1), p, {p[0]}, "both")
            with self.assertRaises(ValueError):
                verify(w, trial, p, {p[1]}, "both")
            other = Topic([p[0]], [near._replace(book=0)], {})
            self.assertEqual(list(intervals(t, options, other)), [])
            cropped = small(Path(folder) / "short", rows[:2])
            self.assertFalse(supported(cropped, c))
            extended = small(
                Path(folder) / "long", [*rows, "high above the pale cliffs near his"]
            )
            self.assertFalse(novel(extended, c.body()))

    def test_gaps(self) -> None:
        """Find single deletions and insertions at either end or in the middle."""
        with tempfile.TemporaryDirectory() as folder:
            t = small(Path(folder), ["a b c d e f g h", "z"])
            row = t.encode(["a", "b", "c", "d", "e", "f", "g", "h"])
            for i in range(9):
                self.assertTrue(one_gap_away(t, [*row[:i], t.ids["z"], *row[i:]]))
                if i < len(row):
                    self.assertTrue(one_gap_away(t, [*row[:i], *row[i + 1 :]]))
            self.assertFalse(single_gap([1, 2], [1, 3, 4]))
            self.assertFalse(single_gap(row, row))
            self.assertFalse(one_gap_away(t, [t.ids["z"], *row[:5], t.ids["z"]]))

    def test_shift(self) -> None:
        """Displace within groups and never swap members of the same pair."""
        self.assertEqual(len(prompts()), 80)
        self.assertEqual(sorted(map(shifted, range(80))), list(range(80)))
        for i in range(80):
            self.assertEqual((shifted(i) // 40, shifted(i) % 2), (i // 40, i % 2))
            self.assertNotEqual(i, shifted(i))
        self.assertEqual(list(sample(range(10), 4)), [0, 3, 6, 9])

    def test_mask(self) -> None:
        """Hide repeated openings and reverse which side the correct answer takes."""
        rows = [
            ("x", {"both": Output("z", 2), "topic": Output("a", 1)}),
            ("y", {"both": Output("a", 4), "topic": Output("z", 3)}),
        ]
        test = Match("x", "y", "z", "a")
        code = key(test.standard())
        with patch("ai.training.interiors.display.trials", return_value=rows):
            for judge in JUDGES:
                self.assertEqual(len(panels("fluency", judge)), 4)
                self.assertEqual(len(panels("matching", judge)), 1)
        self.assertNotEqual(reversed_tails(code, "a"), reversed_tails(code, "b"))
        self.assertEqual(reverse(reverse(test.standard())), test.standard())
        self.assertEqual(correspondence(test, {code: ("B", "B")}), "right")
        self.assertEqual(correspondence(test, {code: ("A", "A")}), "wrong")
        self.assertEqual(correspondence(test, {code: ("B", "?")}), "split")
        with self.assertRaises(ValueError):
            parse(["label\t1", "label\t2"], {"label"}, "012")
        with self.assertRaises(ValueError):
            parse(["label\t3"], {"label"}, "012")

    @unittest.skipUnless(shutil.which("g++"), "C++17 compiler unavailable")
    def test_columns(self) -> None:
        """Verify origins, directed signs, edge counts, rounding and filtering."""
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)
            t = small(
                path,
                ["a x b", "a y b", "b z a"] * 64
                + ["a u b"] * 32
                + ["b u a"] * 32
                + ["v c"] * 63
                + [" ".join(f"other{i}" for i in range(130))],
            )
            exe = path / "columns"
            subprocess.run(
                ["g++", "-std=c++17", HERE / "columns.cpp", "-o", exe], check=True
            )
            subprocess.run([exe, path / "index", path], check=True)
            c = Columns(path)
            x, y, z, u, v, a = t.encode(["x", "y", "z", "u", "v", "a"])
            self.assertEqual(c.bars(x).height, 128)
            self.assertEqual(c.bars(v).height, 0)
            self.assertEqual(c.agree(x, y), Agreement(1, 0))
            self.assertEqual(c.agree(x, z), Agreement(0, 1))
            self.assertEqual(c.agree(x, u), Agreement(0.5, 0.5))
            self.assertEqual(c.bars(a).left & (1 << 64) - 1, (1 << 40) - 1)
