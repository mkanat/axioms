"""Check rendering and compare the two ways to find joint witnesses."""

# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]  # Standard library.

from __future__ import annotations

import json
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.example.run import OPTIONS, ROWS
from ai.training.inspect.audit import support
from ai.training.inspect.run import HERE, render, sources
from ai.training.mobility.run import END, START, Matrix

if TYPE_CHECKING:
    from collections.abc import Iterable

NODE = shutil.which("node")
PROMPT = "The horse jumped over the ___ fence ."


def observe(rows: Iterable[str]) -> Matrix:
    """Use the prepared English corpus convention."""
    return Matrix(row.split() for row in rows)


class Inspect(unittest.TestCase):
    """Separate repeated positions, preserve boundaries and protect source data."""

    def test_data(self) -> None:
        """An end tag in an input row must remain plain text."""
        text = "A </script> B\n"
        with tempfile.TemporaryDirectory() as d:
            folder = Path(d)
            self.assertEqual(sources(folder), {})
            brown = folder / "brown"
            brown.mkdir()
            (brown / "train.txt").write_text(text, encoding="utf-8")
            ids = brown / "train.ids"
            ids.write_text("x\ny\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                sources(folder)
            ids.write_text("x\n", encoding="utf-8")
            html = render(sources(folder))
        self.assertNotIn("DATA_HERE", html)
        self.assertNotIn("/* styles.css */", html)
        self.assertNotIn("/* view.js */", html)
        self.assertNotIn("/* model.js */", html)
        self.assertNotIn(text.strip(), html)
        raw = html.split('id="data">', 1)[1].split("</script>", 1)[0]
        self.assertEqual(json.loads(raw)["corpora"]["brown"], [text, "x\n"])

    def test_paper(self) -> None:
        """The four options leave cold and wooden, adding fence leaves wooden."""
        matrix = observe(ROWS)
        allowed = sum(1 << matrix.bits[w] for w in OPTIONS)
        origins = [("jumped", 3), ("the", 1), (".", -2)]
        wooden = 1 << matrix.bits["wooden"]
        for mask in support(matrix, origins):
            self.assertEqual(mask & allowed, wooden | (1 << matrix.bits["cold"]))
        for mask in support(matrix, [*origins, ("fence", -1)]):
            self.assertEqual(mask & allowed, wooden)

    def test_distinct_places(self) -> None:
        """The same row can agree with both columns in different places."""
        matrix = Matrix([["x", "a", "z", "a", "x"], ["x", "b", "x"]])
        a, b = (1 << matrix.bits[w] for w in ("a", "b"))
        self.assertEqual(support(matrix, [("x", 1), ("x", -1)]), (a | b, b))
        self.assertEqual(support(matrix, [(START, 2), (END, -2)]), (a | b, b))
        self.assertEqual(support(matrix, [("y", 1)]), (0, 0))
        with self.assertRaises(ValueError):
            support(matrix, [])

    @unittest.skipUnless(NODE, "Cross-check of the browser code requires Node")
    def test_all_origins(self) -> None:
        """Compare all nonempty origin subsets, with and without case folding."""
        expected = []
        for exact in (True, False):
            lines = [row if exact else row.casefold() for row in ROWS]
            matrix = observe(lines)
            words = (PROMPT if exact else PROMPT.casefold()).split()
            tokens = [START, *words, END]
            blank = tokens.index("___")
            origins = [(w, blank - j) for j, w in enumerate(tokens) if j != blank]
            for key in range(1, 1 << len(origins)):
                chosen = [pair for i, pair in enumerate(origins) if key & (1 << i)]
                expected.append(
                    [
                        sorted(w for w, i in matrix.bits.items() if mask & (1 << i))
                        for mask in support(matrix, chosen)
                    ]
                )
        if not NODE:
            self.fail("Missing Node")
        browser = subprocess.run(
            [NODE, "check.js"],
            cwd=HERE,
            input=json.dumps([ROWS, PROMPT]),
            capture_output=True,
            text=True,
            check=True,
        )
        self.assertEqual(json.loads(browser.stdout), expected)
