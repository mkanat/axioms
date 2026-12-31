# ruff: file-ignore[pytest-unittest-raises-assertion]
"""Guard arithmetic and separate article sampling in the published paired counts."""

from __future__ import annotations

import unittest

from ai.training.prose.joint.check.verify import tables
from ai.training.prose.joint.check.verify_distinct import (
    identity,
    parts,
    screen,
    shared,
)


class Checks(unittest.TestCase):
    """Perturb one detail at a time while preserving the two original decisions."""

    def test_paired_gain(self) -> None:
        """Detect altered gains and losses even when the net stays the same."""
        r = screen("dev")[("clear", "nearest_only")]
        identity(r, "nearest_only")
        r["nearest_gain"] += 1
        r["nearest_loss"] += 1
        with self.assertRaises(ValueError):
            identity(r, "nearest_only")

    def test_firsts(self) -> None:
        """First change per pattern is computed separately for each pattern."""
        rows = screen("dev")
        parts(rows, "other_letters")
        rows[("first_other_letters", "both")]["n"] += 1
        with self.assertRaises(ValueError):
            parts(rows, "other_letters")

    def test_independent_report(self) -> None:
        """Check firsts and both original article directions against the separate run."""
        rows = screen("dev")
        _, details = tables("dev")
        shared(rows, details)
        rows[("first_other_all", "all")]["cells_over_nearest_up"] += 1
        with self.assertRaises(ValueError):
            shared(rows, details)
