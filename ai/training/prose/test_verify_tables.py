"""Exercise the aggregate checks with synthetic counts."""

from __future__ import annotations

import unittest

from ai.training.prose.verify_tables import paired, signs


class TableChecks(unittest.TestCase):
    """Detect inconsistent paired counts and signs."""

    def test_paired_mutation(self) -> None:
        """Reject a changed hit total despite individually plausible counts."""
        paired((4, 5), (2, 1, 4), 8, "sample")
        with self.assertRaisesRegex(ValueError, "sample: paired counts"):  # ruff: ignore[pytest-unittest-raises-assertion]
            paired((4, 6), (2, 1, 4), 8, "sample")

    def test_sign_mutation(self) -> None:
        """Reject a positive net with zero positive articles."""
        signs((1, 1, 2), (2, 1), "sample")
        with self.assertRaisesRegex(ValueError, "sample: article signs"):  # ruff: ignore[pytest-unittest-raises-assertion]
            signs((0, 1, 2), (2, 1), "sample")
