"""Verify the placement lookup and the decision to accept a direct continuation."""

# ruff: file-ignore[pytest-unittest-assertion]  # Standard library tests.

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from ai.training.parallel.articles import positions
from ai.training.parallel.articles.admit import Direct
from ai.training.parallel.articles.breadth.fixed import Bounds, Choice
from ai.training.parallel.articles.origins import END, OUT
from ai.training.parallel.articles.recheck.broader import Compare, Opening, Trial
from ai.training.parallel.articles.recheck.scan import search
from ai.training.parallel.articles.test_positions import articles, keys


def example(width: int = 6, *, same: bool = True) -> Trial:
    """One row with two competing proposals."""
    start = (
        "At",
        "last",
        "she",
        "saw",
        "the",
        "roof",
        "above",
        "a",
        "familiar",
        "door",
    )
    old = ("in", "Rome", END)
    direct = ("in", "paris", END)
    votes: dict[str, tuple[str, ...]] = {"agreement": old}
    options = Bounds((old,), (old,), (old,))
    prior = Choice(
        (0,), 4, 1, ordered=True, recurs=False, proposals=votes, options=options
    )
    suggestions: dict[str, tuple[str, ...]] = {
        "whole12": direct,
        "greedy12": direct if same else (END,),
    }
    return Trial(start, prior, Direct(1, 10, 3, width, suggestions))


class Confirm(unittest.TestCase):
    """Check all conditions on different combinations of evidence."""

    def test_same_records(self) -> None:
        """Compare the complete witness lists from two search directions."""
        OUT.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=OUT) as d:
            folder = Path(d)
            indices = articles(folder)
            spans = {
                (omit, pattern)
                for omit, pattern in keys()
                if not omit
                and not pattern.startswith(END)
                and len([x for x in pattern.split() if x != END]) >= 3
            }
            spans |= {
                positions.query((), ("Straße", ".", "Here")),
                positions.query((), ("Here", "Straße", "missing", END)),
            }
            positions.write(folder, spans)
            positions.run(folder, indices, folder / "pages")
            search(folder / "keys", folder / "stream", folder / "pages", indices)
            self.assertEqual(
                (folder / "places").read_bytes(), (folder / "stream").read_bytes()
            )
            self.assertEqual(set(positions.read(folder).values()), {0, 1, 2})

    def test_requirements(self) -> None:
        """Check width ties, two generators and the evidence for both options."""
        for item in (example(3), example(4), example(same=False)):
            self.assertIsNone(item.keys())
            self.assertFalse(item.confirmed({}))
        t = example()
        pair = t.keys()
        if pair is None:
            self.fail("Missing paths")
        x, y = pair
        self.assertEqual(x, ("", "the roof above a familiar door in paris " + END))
        self.assertEqual(y, ("", "the roof above a familiar door in rome " + END))
        for direct in range(3):
            for prior in range(3):
                self.assertEqual(
                    t.confirmed({x: direct, y: prior}), (direct, prior) == (2, 0)
                )

    def test_inactive(self) -> None:
        """Count unchanged cuts in the total and distinguish two wrong answers."""
        row = Opening("1", 1, example())
        ref = ("in", "paris", END)
        metrics = Compare()
        metrics.add(row, 1, ref)
        metrics.add(Opening("2", 2, None), 0, ("other", END))
        group = next(
            v
            for v in metrics.summaries()
            if v["gate"] == "ordered"
            and v["method"] == "confirmed"
            and v["control"] == "agreement"
        )
        self.assertEqual(
            (group["requests"], group["active"], group["wins"], group["per_10000"]),
            (2, 1, 1, 5000),
        )
        pair = ("ordered", "confirmed", "agreement")
        metrics.add(row, 1, (END,))
        self.assertEqual(metrics.changes[pair].changed, 2)
        metrics.add(row, 1, ref[:1], first_only=True)
        self.assertEqual(metrics.changes[pair].changed, 2)


if __name__ == "__main__":
    unittest.main()
