"""Small exact checks for the continuation command and the two index builders."""

# ruff: file-ignore[pytest-unittest-assertion]  # Standard library test suite.

from __future__ import annotations

import itertools
import shutil
import subprocess
import tempfile
import unittest
from collections import Counter
from pathlib import Path
from typing import override

from ai.training.completion import build_large, exchange
from ai.training.completion.audit import Record, near
from ai.training.completion.contrast import pair
from ai.training.completion.evaluate import METHODS, Trial, longest
from ai.training.completion.index import Index, build
from ai.training.completion.positions import next_mass
from ai.training.completion.run import complete, seen

SAMPLE = (
    "red A .",
    "a b b c .",
    "b b c .",
    "b a b red ?",
    "a b c !",
    "b c",
    "one",
    "two",
)


class TestCompletion(unittest.TestCase):
    """Brute-force witnesses include repeats and never bridge row boundaries."""

    @override
    def setUp(self) -> None:
        """Build a temporary table from a fixed list of rows."""
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.source = self.root / "sample"
        self.source.write_text("\n".join(SAMPLE), encoding="utf-8")
        build(self.source, self.root / "test")
        self.index = Index(self.root / "test")

    def test_projections(self) -> None:
        """Compare all projections and longer spans against a direct scan."""
        index = self.index
        vocabulary = index.encode(["red", "a", "b", "c", ".", "?", "other"])
        observed = {
            tuple(index.encode(row.split())[i:j])
            for row in SAMPLE
            for i in range(len(row.split()))
            for j in range(i + 1, len(row.split()) + 1)
        }
        for width in range(1, 6):
            for span in itertools.product(vocabulary, repeat=width):
                self.assertEqual(index.contains(span), span in observed)
                if width <= 3:
                    positions = {
                        pos
                        for pos in range(width - 1, len(index.text))
                        if tuple(index.text[pos - width + 1 : pos + 1]) == span
                    }
                    self.assertEqual(set(index.witnesses(span, width)), positions)
        self.assertFalse(index.contains(index.encode(["one", "two"])))
        self.assertEqual(longest(index, index.encode(["a", "b", "b", "b", "c"])), 3)

    @unittest.skipUnless(shutil.which("g++"), "Optional C++20 sorter")
    def test_order(self) -> None:
        """Compare all five files against the in-memory builder."""
        destination = self.root / "large"
        build_large.prepare(self.source, destination)
        program = self.root / "order"
        subprocess.run(
            ["g++", "-std=c++20", Path(__file__).with_name("order.cpp"), "-o", program],
            check=True,
        )
        subprocess.run([program, destination], check=True)
        build_large.audit(Index(destination))
        for file in (self.root / "test").iterdir():
            self.assertEqual(file.read_bytes(), (destination / file.name).read_bytes())
        build_large.prepare(self.source, destination, limit=4)
        subprocess.run([program, destination], check=True)
        small = Index(destination)
        self.assertEqual(len(small.positions), 8)
        self.assertEqual(len(small.starts), 3)

    def test_paths(self) -> None:
        """Trace every generated word to its claimed row and offset."""
        index = self.index
        for rule, prompt in itertools.product(
            METHODS, ["a", "b", "B b", "b unknown", "red a", "missing", ""]
        ):
            steps = list(complete(index, prompt.split(), rule, 6))
            self.assertLessEqual(len(steps), 6)
            for step in steps:
                for obs in step.support:
                    self.assertEqual(index.row(obs.pos), obs.row)
                    self.assertEqual(index.text[obs.pos], step.word)
            if rule == "new" and steps:
                self.assertFalse(seen(index, [s.word for s in steps]))
            if not prompt or prompt == "missing":
                self.assertEqual(steps, [])

    def test_punctuation(self) -> None:
        """Keep exact punctuation predictions separate from supplying text."""
        summary: Counter[str] = Counter()
        Trial("doc", ["red", "a"], ["."], self.index.encode(["."])).score(
            self.index, summary
        )
        self.assertEqual(summary["next"], 1)
        self.assertEqual(summary["text"], 0)
        self.assertEqual(summary["novel"], 0)

    def test_first(self) -> None:
        """Compare the shorter next-Mass test to the first actual generation step."""
        for row in SAMPLE:
            prompt = (["b", "c", "one", "a", "b", *row.split()])[:-1]
            ids = self.index.encode(prompt)
            answers = next_mass(self.index, ids)
            for rule in ("count", "nearest", "paired", "paragraph"):
                first = next(complete(self.index, prompt, rule, 1))
                self.assertEqual(answers[rule], first.word)
            backwards = [*reversed(prompt[:-3]), *prompt[-3:]]
            for rule, short in (("nearest", prompt[-3:]), ("backward", backwards)):
                first = next(complete(self.index, short, "paired", 1))
                self.assertEqual(answers[rule], first.word)
        self.assertEqual(next_mass(self.index, [-1]), {})
        self.assertEqual(list(complete(self.index, ["a", "missing"], "nearest", 3)), [])

    def test_exchange(self) -> None:
        """A novel ending can have both its opening and closing attested."""
        self.source.write_text("b c d e f g .\na f g h i .\n", encoding="utf-8")
        build(self.source, self.root / "exchange")
        table = Index(self.root / "exchange")
        prompt = table.encode(["a", "b", "c"])
        words = table.encode(["d", "e", "f", "g", "h", "i"])
        item = exchange.complete(table, "a b c")["repeated"]
        if item is None:
            self.fail("Missing two-row completion")
        self.assertEqual(list(item.words), words)
        Record(item.first, item.second, item.overlap, 6, 4).check(table, words, prompt)
        self.assertFalse(near(table, words))
        for k in range(6):
            altered = table.encode(["b", "c", "d", "e", "f", "g"])
            altered[k] = table.ids["i"]
            self.assertTrue(near(table, altered))

    def test_blind(self) -> None:
        """Changing one side swaps the key without producing another display."""
        displays: dict[str, str] = {}
        tag, expected = pair(displays, "a", "b", "x", "y")
        self.assertEqual(pair(displays, "b", "a", "y", "x"), (tag, expected))
        other = pair(displays, "b", "a", "x", "y")
        self.assertEqual(other[0], tag)
        self.assertNotEqual(other[1], expected)
        self.assertEqual(len(displays), 1)
        self.assertEqual(pair(displays, "a", "b", "x", "x"), ("same", "-"))
