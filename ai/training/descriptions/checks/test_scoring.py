# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]
"""Check missing responses, explicit End and the paired trial denominators."""

from __future__ import annotations

import itertools
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.descriptions.checks.inventory import Found, Pieces, Record, fragments
from ai.training.descriptions.checks.ledger import Answer, Page, read
from ai.training.descriptions.checks.measure import Concentration, Totals, compare
from ai.training.descriptions.checks.panels import cuts, roster
from ai.training.descriptions.checks.shuffle import results, rotations

PAGES = (
    Page(0, ("a", "x", "b"), ("x", "z"), "present", "clear"),
    Page(1, ("a", "y", "b"), ("y", "z"), "present", "same_32"),
    Page(2, ("a", "b", "x"), ("x", "z"), "present", "clear"),
    Page(3, ("c",), (), "null", "clear"),
    Page(4, (), ("q",), "present", "unknown"),
)
IMMEDIATE = Answer("end", ())
EMPTY = Answer("pass", ())


class TestScoring(unittest.TestCase):
    """Keep evidence, completions and missingness independent of each other."""

    def test_counts(self) -> None:
        """A right End position is insufficient when an earlier word was wrong."""
        data = [
            (PAGES[0], 0, Answer("end", ("y", "z")), Answer("end", ("x", "z"))),
            (PAGES[0], 1, Answer("end", ("z",)), Answer("limit", ("z",))),
            (PAGES[0], 2, EMPTY, IMMEDIATE),
            (PAGES[1], 1, Answer("end", ("z",)), Answer("end", ("x",))),
            (PAGES[2], 2, IMMEDIATE, EMPTY),
            (PAGES[3], 0, IMMEDIATE, IMMEDIATE),
        ]
        summary = Totals()
        for args in data:
            summary.add(compare(*args))
        out = summary.close()
        expected = {
            "n": 6,
            "pages": 4,
            "scored": 5,
            "real": 3,
            "n2": 1,
            "n3": 0,
            "n6": 0,
            "win": 2,
            "loss": 3,
            "up": 1,
            "down": 2,
            "end": 4,
            "limited": 1,
            "passed": 1,
            "immediate": 2,
            "right_end": 3,
            "first": 3,
            "two": 1,
            "exact": 2,
            "win1": 2,
            "lose1": 2,
        }
        for k, v in expected.items():
            self.assertEqual(out[k], v, k)

    def test_reader(self) -> None:
        """No missing, out-of-order or surplus questions."""
        d = Path(self.enterContext(TemporaryDirectory()))
        p = d / "ledger"
        p.write_text("0\t1\tend\tZ\n0\t2\tpass\t\n", encoding="utf-8")
        a = list(read(p, PAGES[:1], partial=True))
        self.assertEqual(a, [Answer("end", ("z",)), EMPTY])
        with self.assertRaises(ValueError):
            list(read(p, PAGES[:1]))
        with self.assertRaises(ValueError):
            list(read(p, PAGES[:2], partial=True))
        with self.assertRaises(ValueError):
            list(read(p, ()))
        for line in (
            "0\t1\tpass\toops\n",
            "0\t1\twrong\t\n",
            "0\t1\tend\tspare\tfield\n",
            "0\t1\tend\ta  b\n",
        ):
            with self.assertRaises(ValueError):
                Answer.parse(line, 0, 1)

    def test_width_and_exposure(self) -> None:
        """No End can count as a new phrase, even if no row has a witness."""
        zero = Found(0, 0, 0, 0)
        rec = [Record(i, zero, 0, Pieces(2, 1, 0, 0)) for i in range(len(PAGES))]
        r = roster(PAGES, rec)
        self.assertIn("first_form", r[0].labels)
        self.assertNotIn("first_form", r[2].labels)
        self.assertIn("new_clear", r[2].labels)
        self.assertNotIn("new_clear", r[1].labels)
        self.assertEqual(r[3].labels, ("no_reference",))
        self.assertEqual(r[4].labels, ("all_labels", "no_prose"))
        self.assertIn("new_remainder", tuple(cuts(r[0], 1, zero)))
        self.assertNotIn("new_remainder", tuple(cuts(r[0], 2, zero)))

    def test_balancing(self) -> None:
        """Count a repeated label only once when labels carry equal weight."""
        score = Concentration()
        ans = [Answer("end", ("x", "z"))] * len(PAGES)
        for p, b in zip(PAGES[:3], ans[:3], strict=True):
            score.add(p, 0, b, compare(p, 0, b, b))
        self.assertEqual(score.report()["equally_weighted"], "0.500000000")
        for links in rotations(PAGES).values():
            self.assertEqual(sorted(i for i, _ in links), sorted(j for _, j in links))
            self.assertTrue(all(i != j for i, j in links))
            row = results(PAGES, ans, links)
            self.assertEqual(row["exact"], row["other_exact"])

    def test_matching(self) -> None:
        """Exchange the two distinct answers from otherwise matched paragraphs."""
        links = rotations(PAGES)["length_edges"]
        self.assertCountEqual(links, [(0, 1), (1, 0)])
        answers = [Answer("end", p.label) for p in PAGES]
        r = results(PAGES, answers, links)
        self.assertEqual((r["exact"], r["other_exact"]), (2, 0))

    def test_cover(self) -> None:
        """Compare the greedy interval count with all possible segmentations."""
        for n in range(1, 7):
            intervals = [(a, b) for a in range(n) for b in range(a + 1, n + 1)]
            for selected in itertools.combinations(intervals, min(n, 3)):

                def has(
                    a: int, b: int, spans: tuple[tuple[int, int], ...] = selected
                ) -> bool:
                    return any(start <= a and b <= end for start, end in spans)

                fewest = n + 1
                for bits in range(1 << (n - 1)):
                    cut = [0, *(i for i in range(1, n) if (bits >> (i - 1)) & 1), n]
                    if all(itertools.starmap(has, itertools.pairwise(cut))):
                        fewest = min(fewest, len(cut) - 1)
                self.assertEqual(fragments(n, has), fewest if fewest <= n else 0)
