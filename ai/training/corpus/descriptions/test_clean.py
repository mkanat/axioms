# ruff: file-ignore[pytest-unittest-assertion,pytest-unittest-raises-assertion]
"""Exercise the style screen and its independent verification on artificial phrases."""

from __future__ import annotations

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.corpus.descriptions.audit import Entities, audit, check, removed_part
from ai.training.corpus.descriptions.clean import remove, transform
from ai.training.corpus.descriptions.lookup import Descriptions

STYLE = ". mw-parser-output . demo { display : inline }"
WIDE = "@ media screen { . mw-parser-output . demo { color : red } }"


class Styles(unittest.TestCase):
    """Recover complete English text only at a single outside edge."""

    def test_margins(self) -> None:
        """Support repeated and nested style blocks at either edge."""
        text = "An English description"
        for css in (STYLE, STYLE + " " + STYLE, STYLE + " " + WIDE):
            for raw, code in (
                (text + " " + css, "css_after"),
                (css + " " + text, "css_before"),
            ):
                self.assertEqual(remove(raw), (code, text))
                self.assertEqual(removed_part(raw, text), css)

    def test_unsafe(self) -> None:
        """Abstain on broken rules, two-sided prose and ambiguous templates."""
        for raw in (
            STYLE,
            "Before " + STYLE + " After",
            "First " + STYLE[:-1],
            "First " + WIDE,
            "Before . skin-minerva " + STYLE,
            "Before . skin -- responsive " + STYLE,
            "x = y",
            "unmatched [ label",
            r"\ test",
            "< foo >",
            "[ [ x ] ]",
        ):
            self.assertEqual(remove(raw)[1], "")
        plain = (
            "A person whose description contains more than thirty two positions " * 8
        )
        self.assertEqual(remove(plain), ("unchanged", plain))

    def test_no_mutation(self) -> None:
        """Reject fabricated words or a site in the middle of a word."""
        for proposal in ("Red", "color", "Original wording", "Two"):
            with self.assertRaises(ValueError):
                check("Two words " + STYLE, proposal, "present", "cleaned")
        with self.assertRaises(ValueError):
            check("same", "same", "present", "cleaned")

    def test_coverage(self) -> None:
        """The sidecar retains missing and protected positions."""
        with TemporaryDirectory() as directory:
            out = Path(directory)
            rows = ["A " + STYLE + "\n", "X = Y\n", "\n", "\n", "Another\n"]
            ids = ["1\t101\tQ1", "2\t102\tQ2", "3\t103\t-", "4\t104\tQ8", "5\t105\t-"]
            statuses = ["present", "present", "null", "held", "present"]
            lines = [f"{x}\t{s}\n" for x, s in zip(ids, statuses, strict=True)]
            transform(out, "dev", rows, lines)
            with Descriptions("dev", out) as short:
                self.assertEqual(len(short), 5)
                self.assertEqual(
                    [short.text(i) for i in range(5)], ["A", "", "", "", "Another"]
                )
            for ext, payload in (
                ("dev.txt", rows),
                ("dev.entities", [x + "\n" for x in ids]),
                ("dev.meta", lines),
                ("test.entities", ["77\t88\tQ8\n"]),
            ):
                (out / ext).write_text("".join(payload), encoding="utf-8")
            counts = audit("dev", out)
            self.assertEqual(counts["words"], 2)
            self.assertEqual(counts["tokens_stripped"], len(STYLE.split()))
            self.assertEqual(counts["tokens_blank"], 3)
            self.assertEqual(counts["no_qid"], 2)
            self.assertEqual(counts["held"], 1)

    def test_repeated_qid(self) -> None:
        """A missing entity never repeats, including across byte boundaries."""
        known = Entities()
        self.assertEqual(
            [known.add(v) for v in ("Q1", "Q8", "-", "Q16", "-", "Q8", "Q1")],
            [False, False, False, False, False, True, True],
        )
