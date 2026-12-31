"""Check the exploratory evidence against complete hand-enumerated spans."""

# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]  # Standard library test suite.

from __future__ import annotations

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.unspaced_titles.ends import collect, strongest
from ai.training.unspaced_titles.restore import Witness, alternatives, capitals, load
from ai.training.unspaced_titles.witness import scan


class TestRestore(unittest.TestCase):
    """Test row-level witnesses, two-sided mobility and identity of letters."""

    def test_lookup(self) -> None:
        """Count one vote per form per row, at boundaries on both ends only."""
        with TemporaryDirectory() as tmp:
            work = Path(tmp)
            source = work / "train"
            source.write_text(
                "left A bc right and a bc again\n"
                "left a bc stop\n"
                "other a bc right\n"
                "abc xabC xabcx\n"
                "left Ab\n"
                "c right\n\n",
                encoding="ascii",
            )
            scan(source, {"abc", "bc", "abcx", "z"}, work)
            forms = load(work / "forms.tsv")
            self.assertEqual(set(forms), {"abc", "bc"})
            self.assertEqual(
                forms["abc"],
                [Witness("a bc", 3, 0, 2, 1), Witness("abc", 1, 3, -1, -1)],
            )
            self.assertEqual(forms["bc"], [Witness("bc", 3, 0, -1, 1)])

    def test_neighbors(self) -> None:
        """Only varying independent letters influence a proposed split."""
        name = "abcd"
        words = ["abx", "aby", "abz", "wcd", "xcd", "ycd"]
        for extra in (list[str](), [name] * 4, ["abx", "wcd"]):
            left, right = collect({name}, words + extra)
            self.assertEqual(strongest(name, left, right), (3, 2))

    def test_override(self) -> None:
        """A less frequent division can have more varied surroundings."""
        evidence = [Witness("abcd", 20, 0, -1, 1), Witness("ab cd", 3, 2, 3, 4)]
        group, entries = alternatives("abcd", evidence, (4, 2), "abcd", "ab cd")
        self.assertEqual(group, "varied")
        self.assertEqual(entries["reuse"], "abcd")
        self.assertEqual(entries["varied"], "ab cd")
        self.assertEqual(entries["ends3"], "ab cd")
        self.assertEqual(entries["ends8"], "abcd")
        self.assertEqual(entries["combined"], "ab cd")
        with self.assertRaisesRegex(ValueError, "Modified name"):
            alternatives("abcd", evidence, (4, 2), "abc", "ab cd")

    def test_preserve_letters(self) -> None:
        """Only the case control may inspect letter case inside a guess."""
        self.assertEqual(
            capitals("TheParisMetrois", "the", "parismetro"), "paris metro"
        )
        self.assertEqual(capitals("abc", "the", ""), "")
        with self.assertRaisesRegex(ValueError, "Changed opening"):
            capitals("TheParisMetrois", "the", "london")
