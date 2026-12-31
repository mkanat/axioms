# ruff: file-ignore[pytest-unittest-assertion]
"""Independent counts for variable widths, direct, displaced and reversed positions."""

from __future__ import annotations

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import ClassVar, override

from ai.training.simple.mobility.direct import direct, eligible, flanks, uses
from ai.training.simple.mobility.positions import (
    Claim,
    Entry,
    Support,
    claims,
    compile_reader,
    entries,
    issue,
)
from ai.training.simple.mobility.strong import select
from ai.training.simple.mobility.train import encode


class TestQueries(unittest.TestCase):
    """Independently reconstruct each answer using the direct reader."""

    program: ClassVar[Path]
    folder: Path

    @classmethod
    @override
    def setUpClass(cls) -> None:
        """Compile once without looking for training data."""
        cls.program = compile_reader(Path(cls.enterClassContext(TemporaryDirectory())))

    @override
    def setUp(self) -> None:
        """Create a separate local corpus for each trial."""
        self.folder = Path(self.enterContext(TemporaryDirectory()))

    def predict(self, train: list[tuple[str, str]], prompts: list[str]) -> list[Claim]:
        """Compare every C++ record with the direct Python implementation."""
        pairs = [(tuple(a.split()), tuple(b.split())) for a, b in train]
        encode(pairs, self.folder)
        lexicon = self.folder / "offers"
        lexicon.write_text("a\tb\t1\t3\na a\tb\t2\t4\na\tb b\t3\t5\n", encoding="utf-8")
        visible = self.folder / "prompts"
        visible.write_text("\n".join(prompts) + "\n", encoding="utf-8")
        out = self.folder / "ledger"
        issue(self.program, self.folder, lexicon, (visible, out))
        expected = []
        for k, e in enumerate(entries(lexicon)):
            seen = []
            for ordinary, simple in pairs:
                if (i := eligible(ordinary, e)) is not None:
                    result = bool(uses(simple, e.x)) + 2 * bool(uses(simple, e.y))
                    seen.append((flanks(ordinary, i, e), result))
            for page, raw in enumerate(prompts):
                row = tuple(raw.casefold().split())
                if (i := eligible(row, e)) is not None:
                    expected.append(Claim(k, page, i, direct(flanks(row, i, e), seen)))
        self.assertEqual(list(claims(out)), expected)
        return expected

    def test_reflections(self) -> None:
        """Reversals differ from unchanged or displaced neighbors."""
        source = [
            ("t l a r u", "b"),
            ("t l a r v", "a"),
            ("z r a l u", "a b"),
            ("t l a l u", "."),
            ("t u a v u", "b b"),
            ("l l a a l", "b b"),
        ]
        rows = self.predict(
            source, ["t l A r ?", "q l a l u", "t l a a r u", "b a", "a a a", ""]
        )
        first = rows[0].counts
        self.assertEqual(first["joint"], Support(14, 1, 1, 0, 0))
        self.assertEqual(first["anyway"], Support(1, 1, 1, 1, 0))
        self.assertEqual(rows[1].counts["anyway"].total, 1)
        self.assertEqual(first["away"], Support(0, 0, 0, 0, 0))

    def test_boundaries(self) -> None:
        """Retain empty rows and give Start and End one position each."""
        source = [
            ("a", "b"),
            ("a l", "a"),
            ("a", "a b"),
            ("a a", "b b"),
            ("z a u", ""),
            ("a b", "a"),
            ("a a a", "a"),
        ]
        rows = self.predict(source, ["", "A", "A A", "a w", "u a", "w a a", "a b"])
        first = rows[0]
        self.assertEqual(first.row, 1)
        self.assertEqual(first.counts["joint"], Support(12, 0, 1, 1, 0))
        self.assertEqual(first.counts["all"], Support(0, 1, 1, 1, 1))
        self.assertEqual(first.counts["turned"].total, 0)

    def test_tied_matches(self) -> None:
        """Two equal-strength matches can be distinct pages or a single longer match."""
        source = [
            ("p q a u", "b"),
            ("q a u v", "b"),
            ("p q a t", "a"),
            ("w a u v", "a"),
        ]
        first = self.predict(source, ["p q a u v"])[0]
        self.assertEqual(first.counts["joint"], Support(14, 0, 2, 0, 0))
        self.assertEqual(first.counts["near"], Support(12, 0, 2, 0, 0))
        source.append(("p q a u v", "a"))
        first = self.predict(source, ["p q a u v"])[0]
        self.assertEqual(first.counts["joint"], Support(36, 1, 0, 0, 0))
        self.assertEqual(first.counts["near"], Support(12, 1, 2, 0, 0))

    def test_reciprocal(self) -> None:
        """Strongest exchanges must prefer one another in both directions."""
        lexicon = [
            Entry((x,), (y,), 1, n)
            for x, y, n in [("a", "b", 3), ("a", "c", 4), ("d", "c", 4), ("e", "b", 6)]
        ]
        strength = [e.support for e in lexicon]
        self.assertEqual(select(lexicon, strength, strict=True), {3})
        self.assertEqual(select(lexicon, strength, strict=False), {1, 2, 3})
        self.assertEqual(select(lexicon, [5, 5, 8, 6], strict=True), {2, 3})
