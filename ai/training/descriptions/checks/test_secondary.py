# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]
"""Test conditional agreement, exact alphabetic projections and explicit passes."""

from __future__ import annotations

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.descriptions.checks.consistency import partition, tables
from ai.training.descriptions.checks.inventory import Found
from ai.training.descriptions.checks.ledger import Answer, Page
from ai.training.descriptions.checks.letters import Panel, alphabetic, groups
from ai.training.descriptions.checks.overlay import choose, contrasts, overlay
from ai.training.descriptions.checks.report import Book, verify_sheet
from ai.training.descriptions.checks.requests import verify

ABSENT = Found(0, 0, 0, 0)
PAGE = Page(
    0,
    ("one", "in", "2003", "town", "."),
    ("one", "in", "town", "2001"),
    "present",
    "clear",
)


class TestLetters(unittest.TestCase):
    """Removing an internal number may cause a known match in any source."""

    def test_groups(self) -> None:
        """Check local and nonlocal witnesses, gaps and the filter on three words."""
        w = alphabetic(PAGE.label)
        self.assertEqual(w, ("one", "in", "town"))
        seen = set(groups(PAGE.label, ABSENT, PAGE, (), {w: True}))
        self.assertIn("known_after_removal", seen)
        self.assertIn("with_digit", seen)
        visible = set(groups(PAGE.label, ABSENT, PAGE, (), {w: False}))
        self.assertIn("visible_after_removal", visible)
        self.assertNotIn("new_after_removal", visible)
        other = PAGE._replace(paragraph=("one", "town", "."))
        missing = set(groups(PAGE.label, ABSENT, other, (), {w: False}))
        self.assertIn("new_three_clear_nonlocal_word", missing)
        supplied = set(groups(PAGE.label, ABSENT, other, ("in",), {w: False}))
        self.assertIn("new_three_all_local", supplied)
        self.assertEqual(list(groups(PAGE.label, Found(0, 0, 1, 0), other, (), {})), [])
        with self.assertRaises(ValueError):
            list(groups(PAGE.label, ABSENT, other, (), {}))

    def test_wrong_year(self) -> None:
        """A different date can match every word without ever matching exactly."""
        panel = Panel()
        y = PAGE.label
        shifted = (*y[:-1], "2004")
        panel.add(0, y, shifted, eligible=True, proposed=True)
        panel.add(1, shifted, shifted, eligible=True, proposed=True)
        row = panel.stats()
        self.assertEqual((row["same_words"], row["exact"], row["forms"]), (2, 1, 1))


class TestFallback(unittest.TestCase):
    """Require a complete matched ledger before substituting any replies."""

    def test_pass(self) -> None:
        """An intentional early End is not a pass."""
        base = Answer("end", ("original",))
        for state in ("end", "limit"):
            reported = Answer(state, ())
            self.assertEqual(choose(base, reported), reported)
        nothing = Answer("pass", ())
        self.assertEqual(choose(base, nothing), base)
        choices = list(contrasts({"meaning": nothing, "meaning_raw": base}))
        self.assertIn(("shared", "meaning_raw", "issued"), choices)
        self.assertNotIn(("meaning_raw", "meaning", "both_issued"), choices)

    def test_ledger(self) -> None:
        """Reject missing answers and seals naming the wrong source."""
        root = Path(self.enterContext(TemporaryDirectory()))
        a, b, result = (root / name for name in ("a", "b", "out.tsv"))
        a.write_text("0\t0\tend\tfirst\n1\t0\tend\tsecond\n", encoding="utf-8")
        b.write_text("0\t0\tpass\t\n1\t0\tend\t\n", encoding="utf-8")
        overlay(a, b, result)
        self.assertEqual(
            result.read_text(encoding="utf-8"), "0\t0\tend\tfirst\n1\t0\tend\t\n"
        )
        verify(result.with_suffix(".sha256"), a, b, result)
        with self.assertRaises(ValueError):
            verify(result.with_suffix(".sha256"), a, result)
        b.write_text("0\t0\tpass\t\n", encoding="utf-8")
        with self.assertRaises(ValueError):
            overlay(a, b, result)
        with self.assertRaises(ValueError):
            verify(result.with_suffix(".sha256"), a, b, result)


class TestReport(unittest.TestCase):
    """Preserve numerical comparisons across formatting and file checks."""

    def test_disjoint_groups(self) -> None:
        """A copied denominator can be consistent on paper yet fail arithmetic."""
        root = Path(self.enterContext(TemporaryDirectory()))
        report = Book("dev")
        t = report.table("Questions", "Example.", "n exact")
        t.add("all", {"n": "13", "exact": "6"})
        t.add("terminal", {"n": "5", "exact": "4"})
        t.add("continuing", {"n": "8", "exact": "2"})
        report.write(root)
        data = tables(root / "dev.tsv")["Questions"]
        partition(data, "all", "terminal continuing", "n exact")
        data["continuing"]["n"] = 13
        with self.assertRaises(ValueError):
            partition(data, "all", "terminal continuing", "n exact")

    def test_counts(self) -> None:
        """Catch altered output numbers and duplicated panel names."""
        folder = Path(self.enterContext(TemporaryDirectory()))
        report = Book("dev")
        events = report.table("A study", "Example.", "count equally_weighted")
        values = {"count": "1234", "equally_weighted": "0.333333333"}
        events.add("example", values)
        with self.assertRaises(ValueError):
            events.add("example", values)
        report.write(folder)
        verify_sheet(folder / "dev")
        text = folder / "dev.md"
        raw = text.read_text(encoding="utf-8")
        self.assertIn("33.33%", raw)
        text.write_text(raw.replace("1,234", "1,233"), encoding="utf-8")
        with self.assertRaises(ValueError):
            verify_sheet(folder / "dev")
