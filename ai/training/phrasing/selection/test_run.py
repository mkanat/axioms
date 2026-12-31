"""Check eligibility and bounds without loading either Wikipedia snapshot."""

# ruff: file-ignore[pytest-unittest-assertion]  # Use the standard library.

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from ai.training.phrasing.ordering.rank import Observation
from ai.training.phrasing.ordering.run import Pool
from ai.training.phrasing.ordering.search import Candidate, Site
from ai.training.phrasing.score import Question, Trial
from ai.training.phrasing.selection.ask import printed
from ai.training.phrasing.selection.audit import by_subject, expected
from ai.training.phrasing.selection.run import Choice, Signs, direction
from ai.training.phrasing.selection.score import counts, rotate
from ai.training.phrasing.selection.subjects import compare


class TestSelection(unittest.TestCase):
    """Use two distinct placements and two independent names."""

    def test_judgment(self) -> None:
        """A single earlier name on both sides cannot count as direction."""
        pair = Signs("s", (6, 7), 2, 1, Choice("a", 11), Choice("b", 12))
        self.assertTrue(pair.strong and pair.distinct)
        self.assertFalse(pair._replace(forward=1, reverse=0).strong)
        self.assertFalse(pair._replace(forward=3, reverse=2).strong)
        self.assertFalse(pair._replace(reflected=Choice()).distinct)
        self.assertFalse(pair._replace(reflected=Choice("a", 12)).distinct)
        self.assertFalse(pair._replace(reflected=Choice("b", 11)).distinct)

    def test_winners(self) -> None:
        """Preserve spelling ties and choose the witness of the first name."""
        first = Site(99, 1, 10, 1, first=True, clear=True)
        second = Site(99, 2, 20, 1, first=True, clear=True)
        one = Observation(first, second, near=True, shared=3, aligned=5)
        other = Observation(
            second._replace(word=98),
            first._replace(word=98),
            near=True,
            shared=3,
            aligned=5,
        )
        pool = Pool(
            (0, "", frozenset(), (1, 2)),
            [
                (Candidate("b", 1, ()), [one]),
                (Candidate("a", 2, ()), [one]),
                (Candidate("c", 3, ()), [other]),
            ],
            set(),
        )
        self.assertEqual(direction(pool, (1, 2)), Choice("a|b", 99))
        self.assertEqual(direction(pool, (2, 1)), Choice("c", 98))

    def test_maximum(self) -> None:
        """Per-start selection can exceed what one procedure per subject could do."""
        sample = []
        for i in range(4):
            a, b = ("a", "b") if i < 2 else ("b", "a")
            q = Question("group", "subject", "prompt", a, b)
            row = {"described": "a", "selected": "b", "ordered": "b", "active": "1"}
            sample.append(Trial(q, row))
        result = counts(sample)
        self.assertEqual(result["either"], 4)
        self.assertEqual(result["best_per_prompt"], 1)
        self.assertEqual(result["best_per_block"], 0)

    def test_rotation(self) -> None:
        """Shift the permitted choices while leaving unavailable rows untouched."""
        rows = [
            {
                "prompt": str(i),
                "described": "p",
                "ordered": "q" if i < 4 else "",
                "active": "1" if i < 2 else "0",
            }
            for i in range(5)
        ]
        rotate(rows)
        self.assertEqual([r["rotated"] for r in rows], ["p", "p", "q", "q", "p"])

    def test_matched_expectation(self) -> None:
        """Match the number of activations in each group and skip unavailable rows."""
        query = Question("group", "subject", "prompt", "a", "b")
        inputs = [
            Trial(query, {"described": d, "ordered": s, "active": a})
            for d, s, a in (("b", "a", "1"), ("a", "b", "0"), ("a", "", "0"))
        ]
        self.assertEqual(expected([inputs]), 2)
        self.assertEqual(expected([inputs[:1], inputs[1:]]), 3)

    def test_matched_blocks(self) -> None:
        """Preserve ties between the four choices and match their availability."""
        sample = []
        for subject, d, s, active in (
            ("first", "b", "a", "1"),
            ("second", "a", "b", "0"),
            ("third", "a", "", "0"),
        ):
            q = Question("group", subject, "prompt", "a", "b")
            row = {"joint": d, "described": d, "ordered": s, "active": active}
            sample.extend([Trial(q, row)] * 4)
        variable, result = by_subject(sample)
        self.assertEqual(variable, 2)
        self.assertEqual(result, {"right": 8, "pair": 4, "switch": 4, "all": 2})

    def test_display(self) -> None:
        """Show a visible title's capitalization without adding qualifier words."""
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "train.titles"
            path.write_text("New Harbour ( film )\nSomebody Else\n", encoding="utf-8")
            printed_case = printed(path, {0: "new harbour", 1: "somebody"})
        self.assertEqual(printed_case, {"new harbour": "New Harbour"})

    def test_articles(self) -> None:
        """Treat equal spellings on different introductions as distinct readings."""
        q = Question("group", "subject", "prompt", "a", "b")
        row = {
            "subject": "s",
            "signed_subject": "s",
            "active": "1",
            "selected": "b",
            "ordered": "b",
            "described": "a",
        }
        sample = [Trial(q, row.copy()) for _ in range(3)]
        sample[2].row.update(active="0", selected="a")
        restricted = compare(sample, [(1, 2), (1, 1), (1, 1)])
        self.assertEqual([t.row["active"] for t in restricted], ["0", "1", "0"])
        self.assertEqual([t.first("row_only") for t in sample], ["a", "b", "b"])
        self.assertEqual([t.first("same_article") for t in sample], ["a", "b", "a"])
