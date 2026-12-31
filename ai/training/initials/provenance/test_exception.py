"""Check the exploratory exceptions on small invented continuations."""

# ruff: file-ignore[pytest-unittest-assertion,pytest-unittest-raises-assertion]  # Standard library tests.

from __future__ import annotations

import unittest

from ai.training.initials.provenance.audit import Counts
from ai.training.initials.provenance.exception import CONDITIONS, choose, conditions
from ai.training.initials.provenance.tally import EMPTY, Hit, Label


class TestException(unittest.TestCase):
    """Keep evidence of the opening distinct from evidence of the full form."""

    def test_evidence(self) -> None:
        """Use folded training counts only for the two proposed sequences."""
        guess = Label("HE", ("Hotel", "East"))
        prefix = ("Hotel", "East", "(")
        pair = (*prefix, "HE", ")")
        missing = Counts(EMPTY, EMPTY)
        folded = Counts(EMPTY, Hit(1, 8, 3))
        self.assertEqual(conditions(None, {}), ())
        self.assertEqual(conditions(guess, {prefix: folded, pair: missing}), CONDITIONS)
        self.assertEqual(conditions(guess, {prefix: folded, pair: folded}), ("seen",))
        self.assertEqual(
            conditions(guess, {prefix: missing, pair: missing}), ("missing",)
        )
        with self.assertRaises(ValueError):
            conditions(guess, {prefix: missing, pair: folded})

    def test_lengths(self) -> None:
        """Make each choice independently of other writers' activation flags."""
        outputs = {
            "pair.#use": "1",
            "pair.#prefer": "0",
            "pair.prefer": "built in",
            "pair.revised": "HE )",
            "pair.literal": "built in",
            "z.#use": "1",
            "z.#prefer": "1",
            "z.prefer": "HE",
            "z.revised": "HE",
            "z.literal": "built",
        }
        rules = ("exception",)
        self.assertEqual(
            choose(outputs, "pair", "revised", rules),
            ("HE )", {"exception": "built in"}),
        )
        self.assertEqual(choose(outputs, "pair", "prefer", rules), ("built in", {}))
        self.assertEqual(
            choose(outputs, "z", "prefer", rules), ("HE", {"exception": "built"})
        )
        self.assertEqual(choose(outputs, "z", "revised", ()), ("HE", {}))
