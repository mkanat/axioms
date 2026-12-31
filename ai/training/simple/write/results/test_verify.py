# ruff: file-ignore[pytest-unittest-raises-assertion]
"""Reject inconsistent report counts, even with correct individual marginals."""

from __future__ import annotations

import unittest

from ai.training.simple.write.results.verify import difference, exposures, long_replies


class CrossChecks(unittest.TestCase):
    """Run the compact checks on small fabricated tables without article files."""

    def test_paired(self) -> None:
        """The same right reply in both versions cannot be a change."""
        row = {
            "n": "10",
            "hits": "7",
            "base": "6",
            "gain": "3",
            "loss": "2",
            "changes": "6",
        }
        difference(row, "base", "trial")
        for edits in ({"changes": "7"}, {"changes": "4"}, {"loss": "1"}):
            with self.assertRaisesRegex(ValueError, "trial"):
                difference(row | edits, "base", "trial")
        del row["changes"]
        difference(row, "base", "trial")
        with self.assertRaisesRegex(ValueError, "trial"):
            difference(row | {"gain": "5", "loss": "4"}, "base", "trial")

    def test_sources(self) -> None:
        """Use the source bit as well as exact totals and both directions of copying."""
        effect = {"n": "5", "hits": "2"}
        row = {
            "group": "all",
            "method": "test",
            "real_six": "5",
            "exact": "2",
            "six_written": "4",
            "both": "2",
            "neither": "1",
            "overcopy": "1",
            "undercopy": "1",
            "copy_exact": "1",
        }
        for key in ("author", "issued", "correct", "recovered"):
            row.update({f"{key}_{j}": "0" for j in range(8)})
            row[f"{key}_2"] = "1"
            row[f"{key}_0"] = "1"
        row.update(author_7="2", author_4="1", issued_3="2")
        exposures(row, effect)
        with self.assertRaisesRegex(ValueError, "overcopy"):
            exposures(row | {"issued_3": "0", "issued_5": "2"}, effect)
        with self.assertRaisesRegex(ValueError, "all test"):
            exposures(row | {"recovered_2": "0", "recovered_3": "1"}, effect)

    def test_full_reply(self) -> None:
        """A 36th word and an earlier response through End count separately."""
        row = {
            "cut": "8",
            "method": "base",
            "n": "9",
            "short_n": "6",
            "eligible36": "3",
            "short_exact": "2",
            "matched36": "1",
            "eligible6": "8",
            "author6": "8",
            "through": "3",
        }
        long_replies(row, {})
        with self.assertRaisesRegex(ValueError, "End"):
            long_replies(row | {"through": "4"}, {})
