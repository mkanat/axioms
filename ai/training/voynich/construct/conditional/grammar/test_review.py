"""Check coverage, weighting and the separation of grammaticality from recovery."""

# ruff: file-ignore[pytest-unittest-assertion]
from __future__ import annotations

import unittest
from collections import defaultdict

from .precision import estimate, paired
from .prepare import HERE
from .score import check, judgments, read


class Review(unittest.TestCase):
    """Validate saved ballots and the sampling estimator."""

    def test_coverage(self) -> None:
        """Every unique displayed alternative has one final grade."""
        rows = read(HERE / "sample.tsv")
        check(rows)
        self.assertEqual(len(rows), 3032)
        self.assertEqual({r["id"] for r in rows}, set(judgments()))
        self.assertEqual(len(judgments()), 3028)

    def test_population(self) -> None:
        """Weights recover the original question count."""
        sizes: dict[str, float] = defaultdict(float)
        for r in read(HERE / "sample.tsv"):
            sizes[r["sample"]] += int(r["population"]) / int(r["draw"])
        self.assertAlmostEqual(sizes["large"], 733351)

    def test_weight(self) -> None:
        """A fully sampled stratum contributes no sampling error."""
        rate, error = estimate({("10",): [1, 0], ("2",): [1, 1]})
        self.assertAlmostEqual(rate, 100 * 7 / 12)
        self.assertAlmostEqual(error, 100 * 20**0.5 / 12)

    def test_change(self) -> None:
        """Replacing an original with a grammatical rival costs nothing."""
        rows = [
            {
                "sample": "large",
                "fold": "s0",
                "population": "1",
                "path": "RAAA",
                "id": "x",
            }
        ]
        self.assertEqual(paired(rows, "large", {"x": "P"}, 1), (100, 0, 0, 0))
        self.assertEqual(paired(rows, "large", {"x": "F"}, 1), (0, 0, -100, 0))
