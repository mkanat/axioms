"""Check the wider audit against frames omitted during training."""

# ruff: file-ignore[pytest-unittest-assertion,pytest-unittest-raises-assertion]  # Standard library.

from __future__ import annotations

import unittest
from unittest.mock import patch

from ai.training.linked.longer import trace
from ai.training.linked.longer.absence import present


class Observation(unittest.TestCase):
    """Check row identity, frame counts and the separate unrestricted comparison."""

    def test_evidence(self) -> None:
        """Discard a crowded frame but retain the independent direct observation."""
        x, y = ("fly",), ("take", "flight")
        forms = [x, y, *[(f"word{n}",) for n in range(7)]]
        crowded = [("these", "birds", *z, ".") for z in forms]
        pair = [("the", "birds", *z, ".") for z in (x, y)]
        with patch.object(trace, "sentences", return_value=pair + pair + crowded):
            self.assertEqual(trace.supported(x, y), [(0, 1)])
        self.assertEqual(present({(x, y)}, set(crowded)), {(x, y)})
        self.assertEqual(present({(x, y)}, set(crowded[1:])), set())

    def test_short(self) -> None:
        """An exchange can be present despite the absence of two other words."""
        a, b = ("sing",), ("chant",)
        with patch.object(trace, "sentences", return_value=[a, b]):
            self.assertEqual(trace.supported(a, b), [])
        self.assertEqual(present({(a, b)}, {a, b}), {(a, b)})

    def test_question(self) -> None:
        """Separate the first difference from extra visible words."""
        t, more = trace.query("They departed last week.", "They left the city")
        self.assertEqual(t.prefix, ("they", "left"))
        self.assertEqual(more, ("the", "city"))
        with self.assertRaises(ValueError):
            trace.query("They departed last week.", "They departed")
