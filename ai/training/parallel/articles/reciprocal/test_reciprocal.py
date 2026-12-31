"""Check all four signed placements and isolate the effect of each condition."""

# ruff: file-ignore[pytest-unittest-assertion]  # Standard library tests.

from __future__ import annotations

import json
import unittest

from ai.training.parallel.articles.adapt import Move, Reading
from ai.training.parallel.articles.gaps import Change, Probe
from ai.training.parallel.articles.reciprocal.check import Claims, checks, path
from ai.training.parallel.articles.reciprocal.score import Trial


def fixture() -> Move:
    """Create two repeated and one unobserved candidate for a fixed frame."""
    before = Probe(("Road", "ends", "at"), 1, ("near",), ("Lake", ","), ("of", "the"))
    gap = Change(2, ("Pike",), before, before.with_mass(("Ridge", ",")))
    return Move(
        gap,
        3,
        Reading("pike", 3, 4, (5, 8, 9)),
        Reading("bee", 2, 2, (7, 10, 11)),
        crossed=False,
    )


class Decisions(unittest.TestCase):
    """Use one revision to test independent old and new placement questions."""

    def test_positions(self) -> None:
        """Place the two known occupants on both sides of their origins."""
        m = fixture()
        values = list(checks(m))
        self.assertEqual(
            [k[1] for k, _ in values],
            [
                "near lake , pike of the",
                "near ridge , bee of the",
                "lake , bee of",
                "ridge , pike of",
            ],
        )
        self.assertEqual([n for _, n in values], [2, 2, 0, 0])
        left = m.gap.before._replace(direction=-1)
        self.assertEqual(
            path(left, ("Pike",), 3), ("road ends at", "of the pike lake , near")
        )
        self.assertEqual(path(left, ("Pike",), 0), ("road ends at", "the pike lake ,"))

    def test_levels(self) -> None:
        """Require the correct single optional boundary in each signed direction."""
        p = fixture().gap.after
        self.assertEqual(path(p, ("Bee",), 1)[1], "near ridge , bee of")
        self.assertEqual(path(p, ("Bee",), 2)[1], "ridge , bee of the")
        left = p._replace(direction=-1)
        self.assertEqual(path(left, ("Bee",), 1)[1], "the bee ridge , near")
        self.assertEqual(path(left, ("Bee",), 2)[1], "of the bee ridge ,")

    def test_rejections(self) -> None:
        """Check separate reasons to revert the exact same new spelling."""
        x = fixture()
        e = Claims((1, 5), {"majority": x, "two": x})
        self.assertEqual(e, Claims.read(json.dumps((*e.key, e.choices))))
        case = Trial(
            "page",
            ("bee",),
            ("pike",),
            ("bee",),
            ("bee",),
            x,
            x,
            introduced=True,
            outside=True,
        )
        self.assertTrue(case.passes())
        self.assertIn("matched_accept", set(case.labels({(2, 2)})))
        for different in (
            x._replace(crossed=True),
            x._replace(old=x.old._replace(pages=2)),
            x._replace(old=x.old._replace(pages=1, total=1)),
        ):
            trial = case._replace(top=different)
            self.assertFalse(trial.passes())
            self.assertIn("matched_decline", set(trial.labels({(2, 2)})))
            self.assertIn(
                ("actual_alternative", ("bee",), ("pike",)),
                set(trial.comparisons(set())),
            )


if __name__ == "__main__":
    unittest.main()
