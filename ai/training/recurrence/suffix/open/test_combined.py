"""Test the order of the two return sources and their shared fallback."""

# ruff: file-ignore[pytest-unittest-assertion]  # Standard library.

from __future__ import annotations

import unittest
from unittest.mock import Mock, patch

from ai.training.recurrence.demo import Response
from ai.training.recurrence.openings import Vocab
from ai.training.recurrence.suffix.open import combined


class Combination(unittest.TestCase):
    """Replay supplied choices without needing any training files."""

    def test_routing(self) -> None:
        """Skip an active return, forward original row IDs and preserve abstention."""
        source = [
            Response((17,), {"row": "0"}, {"move_vote": "2 1 3 0", "w": "1"}),
            Response((5,), {"row": "1"}, {"move_vote": "1 0 0 2", "w": "1"}),
            Response((0,), {"row": "2"}, {"move_vote": "8 0 0 6", "w": "1"}),
            Response((), {"row": "3"}, None),
        ]
        later = {1: {"own": "1 2 0 4 1 1 1 1 7 18 0"}, 2: {"own": "-"}}
        v = Mock(spec=Vocab)
        with (
            patch.object(combined.demo, "complete", return_value=source),
            patch.object(combined, "decisions", return_value=later) as called,
        ):
            outputs = combined.complete(v, [[17], [18], [19], [20]])
        called.assert_called_once_with(
            [(18,), (19,), (20,)], v, [t.ordinary for t in source[1:]]
        )
        self.assertEqual(
            outputs,
            [
                combined.Choice((17,), "Prefer", 1, 0, 2),
                combined.Choice((7, 18, 0), "Own", 1, 1, 2),
                combined.Choice((0,), "Whole"),
                combined.Choice((), "Abstain"),
            ],
        )
