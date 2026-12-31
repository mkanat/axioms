"""Check opportunity selection without inspecting future words."""

# ruff: file-ignore[pytest-unittest-assertion]

from __future__ import annotations

import unittest
from contextlib import redirect_stdout
from io import StringIO
from itertools import combinations, pairwise
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.prose.overlap.replies.opportunity import Study, choices, proposals
from ai.training.prose.overlap.test_overlap import encode, save


class Opportunity(unittest.TestCase):
    """Verify coverage with short endings, repeated trials and article changes."""

    def test_greedy(self) -> None:
        """Count maximal nonoverlapping intervals by exhaustive subset search."""
        words = (1, 2, 3, 4, 5, 6)
        for size in range(1, 8):
            for selected in combinations(range(10), size):
                rows = proposals(((rid, words) for rid in selected), [0, 10], [0])
                picked = [q.request for q, disjoint, _ in choices(rows) if disjoint]
                optimum = max(
                    n
                    for n in range(1, size + 1)
                    if any(
                        all(a + 6 <= b for a, b in pairwise(c))
                        for c in combinations(selected, n)
                    )
                )
                self.assertEqual(len(picked), optimum)
                self.assertEqual(picked[0], selected[0])

    def test_end(self) -> None:
        """A selected premature End costs the first article chance before a later hit."""
        words = (1, 2, 3, 4, 5, 6)
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            split = root / "prose" / "dev"
            encode(split, [(1,), (7, *words, *words), (7, *words)])
            save(split / "pages", [0, 0, 1])
            save(root / "links" / "index" / "counts", [1] * 7)
            (split / "letters").write_bytes(bytes([0, 1, 1, 1, 1, 1, 1, 0]))
            trial = Study(root, "dev")
            results = StringIO()
            with redirect_stdout(results):
                trial.evaluate(
                    "trial",
                    iter([(0, words), (1, words), (2, words), (7, words), (14, words)]),
                )
            lines = results.getvalue().splitlines()
            self.assertIn("trial all all 5 2 4 3 2", lines)
            self.assertIn("trial disjoint all 4 2 3 3 2", lines)
            self.assertIn("trial first all 2 2 1 1 1", lines)
            self.assertIn("trial first unknown 2 2 1 1 1", lines)
            self.assertIn("trial first letters 2 2 1 1 1", lines)
