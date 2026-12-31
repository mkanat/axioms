"""Audit evidence, packet assignment and scored endings on small data."""
# ruff: file-ignore[pytest-unittest-assertion]

from __future__ import annotations

import unittest
from collections import Counter
from fractions import Fraction
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.completion.index import build
from ai.training.parallel.align import tokenize
from ai.training.parallel.revision.blocks import examples
from ai.training.parallel.revision.contrast.ranges import Positions, columns, prefer
from ai.training.parallel.revision.contrast.reading import Item, items, packets
from ai.training.parallel.revision.contrast.run import grade, prompt
from ai.training.parallel.revision.contrast.run import test as evaluate
from ai.training.parallel.revision.later.controls import Archive
from ai.training.parallel.revision.later.stream import complete, stitch
from ai.training.parallel.revision.later.transcript import make
from ai.training.parallel.revision.signals import locate

PROBE = Item("x", ("lu", "se", "pe", "zo"), "The reef appears ~ at dawn.")


class Checks(unittest.TestCase):
    """Invariants spanning all prompts and independent controls."""

    def test_directions(self) -> None:
        """Both reader orders and report orders are balanced."""
        sets = packets()
        self.assertEqual(len(sets), 8)
        exposed = Counter(
            (t.name, x == y) for block in sets.values() for t, x, y in block
        )
        order = Counter()
        for t in items():
            for code in (False, True):
                self.assertEqual(exposed[(t.name, code)], 1)
            for j in (2, 3):
                body = prompt(t, j)
                x, y = examples(body)
                (s,) = locate(x, y)
                self.assertEqual(set(s[:2]), set(t.words[:2]))
                self.assertEqual(s.new, t.words[j])
                self.assertNotIn(t.words[5 - j], tokenize(body))
                order[s.first == t.words[0]] += 1
        self.assertEqual(order, {True: 96, False: 96})

    def test_marks(self) -> None:
        """Opposite signs separate identical word inventories. Stop at boundaries."""
        with TemporaryDirectory() as base:
            path = Path(base) / "train.txt"
            path.write_text("a lu b\nb se a\na pe b\nb zo a\n")
            build(path, path.parent / "index")
            archive = Archive(base)
            p = evaluate(PROBE, archive)
            for item in (p.c, p.d):
                self.assertEqual(item["all"], 1)
                self.assertEqual(item["reverse"], -1)
                self.assertEqual(item["unordered"], 0)
            hist = columns(archive.index, "zo", 10)
            self.assertEqual(hist[0], archive.table("zo"))
            self.assertEqual(hist[1], Counter({(-2, 0): 1, (2, 0): 1}))
            self.assertFalse(any(hist[2:]))
            extra = Positions(archive.index, 10).write(prompt(PROBE, 2))
            self.assertEqual(
                grade(extra, tokenize("Mino for Zoro."))["signed_1_shared"], p.c["all"]
            )

    def test_antisymmetry(self) -> None:
        """Exchanging the earlier Masses reverses each comparison."""
        a, b, c = (
            Counter({(1, 1): 4, (1, 2): 1}),
            Counter({(-1, 1): 2, (1, 2): 3}),
            Counter({(1, 1): 2, (1, 2): 3}),
        )
        left, right = prefer(a, b, c), prefer(b, a, c)
        self.assertEqual(left, {k: -v for k, v in right.items()})
        self.assertEqual(left["set"], 1)
        self.assertEqual(left["vote"], Fraction(-1, 5))
        self.assertEqual(left["center"], Fraction(0))
        self.assertFalse(any(prefer(a, b, Counter()).values()))

    def test_one_stream(self) -> None:
        """Infer transfer depth in the raw prompt. Vary distances and sign."""
        for j, answer in ((2, "Mino"), (3, "Reno")):
            body = prompt(PROBE, j)
            for depth in (1, 2):
                lines = make(PROBE.words, depth=depth)
                raw = stitch(body, lines)
                want = ([tokenize(f"{answer} for Zoro.")], [depth])
                self.assertEqual(complete(raw), want)
                self.assertEqual(complete(raw, trim=True, again=True), want)
                self.assertEqual(len(complete(raw, "absolute")[0]), 2)
                wider = stitch(body, lines, shift=PROBE.words[2:])
                self.assertEqual(len(complete(wider)[0]), 2)
                self.assertEqual(complete(wider, "side"), want)


if __name__ == "__main__":
    unittest.main()
