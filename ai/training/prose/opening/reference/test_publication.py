# ruff: file-ignore[pytest-unittest-assertion,pytest-unittest-raises-assertion]
"""Check rejection of nonarticle colon titles after overlap resolution."""

from __future__ import annotations

import unittest
from typing import TYPE_CHECKING
from unittest.mock import patch

from ai.training.corpus.links.lookup import Link
from ai.training.corpus.links.parse import PREFIX
from ai.training.prose.opening.reference import displays
from ai.training.prose.opening.reference.events import Event

if TYPE_CHECKING:
    from ai.training.corpus.links.parse import Node


class Published(unittest.TestCase):
    """Reproduce the merge step separately from the raw parser."""

    def test_titles(self) -> None:
        """Only exact, uniquely resolved colon titles are permitted."""
        rows = [b"1\tplain\n", b"2\tOther: B\n", b"3\tTitle: A\n", b"4\tOther: B\n"]
        self.assertEqual(displays.unique_colons(rows), {b"Title: A"})

    def test_filter(self) -> None:
        """Use the publisher's title test on retained and discarded candidates."""
        raw: Node = {
            "value": "Cat dog fox Cat",
            "links": [
                {"text": "dog", "url": PREFIX + "Title:_A"},
                {"text": "fox", "url": PREFIX + "Help:IPA"},
                {"text": "Cat", "url": PREFIX + "Other:_B"},
            ],
        }
        with patch.object(displays, "confirmed", return_value={b"Title: A"}):
            displays.check(raw, "Cat dog fox Cat", [Link(0, 1, 2, 1, 4, 7, 0)])
            self.assertEqual(
                displays.replay(raw, Event(0, 3, 1)).copy_candidate, "none"
            )

    def test_order(self) -> None:
        """An excluded title still participates in the original overlap check."""
        raw: Node = {
            "value": "Black cat",
            "links": [
                {"text": "Black cat", "url": PREFIX + "Help:IPA"},
                {"text": "cat", "url": PREFIX + "Cat"},
            ],
        }
        with patch.object(displays, "confirmed", return_value=set()):
            displays.check(raw, "Black cat", [])
            with self.assertRaisesRegex(ValueError, "Replay disagrees"):
                displays.check(raw, "Black cat", [Link(0, 1, 2, 1, 6, 9, 1)])
