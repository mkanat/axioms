# ruff: file-ignore[pytest-unittest-assertion]
"""Check the editorial audit on explicit synthetic displays."""

from __future__ import annotations

import unittest
from typing import TYPE_CHECKING

from ai.training.corpus.links.lookup import Link, Target
from ai.training.corpus.links.parse import PREFIX
from ai.training.prose.opening.reference.displays import (
    Replay,
    check,
    paragraph,
    repeated,
    replay,
)
from ai.training.prose.opening.reference.events import (
    Event,
    Label,
    Record,
    contrast,
    cover,
)

if TYPE_CHECKING:
    from ai.training.corpus.links.parse import Node


def lookup(key: int) -> Target:
    """Only positive labels have exact destinations."""
    return Target(key, key or None, "exact" if key else "unknown", "title")


class TestEvents(unittest.TestCase):
    """Preserve ambiguous, more specific, unresolved and shared labels."""

    def test_direct(self) -> None:
        """A display repeated verbatim cannot select which occurrence to label."""
        doc: Node = {
            "value": "Blue fox . Blue fox",
            "links": [
                {"text": "Blue", "url": PREFIX + "Blue"},
                {"text": "Blue fox", "url": PREFIX + "Fox"},
            ],
        }
        check(doc, "Blue fox . Blue fox", [])
        self.assertEqual(
            replay(doc, Event(4, 3, 1)),
            Replay(
                same_raw=True,
                source_repeated=True,
                copy_repeated=True,
                source_candidate="both",
                copy_candidate="both",
            ),
        )
        self.assertEqual(
            replay(doc, Event(4, 3, 2)),
            Replay(
                same_raw=True,
                source_repeated=True,
                copy_repeated=True,
                source_candidate="exact",
                copy_candidate="exact",
            ),
        )

    def test_case(self) -> None:
        """Folded X can match when both original displays were unique."""
        doc: Node = {
            "value": "Blue fox . blue",
            "links": [
                {"text": "Blue", "url": PREFIX + "Blue"},
                {"text": "blue", "url": PREFIX + "blue"},
            ],
            "type": "paragraph",
        }
        self.assertEqual(
            paragraph([{"type": "section", "has_parts": [doc]}], (0, 0)), doc
        )
        check(
            doc,
            "Blue fox . blue",
            [Link(0, 0, 1, 9, 0, 4, 0), Link(0, 3, 4, 10, 11, 15, 1)],
        )
        self.assertEqual(
            replay(doc, Event(0, 3, 1)),
            Replay(
                same_raw=False,
                source_repeated=False,
                copy_repeated=False,
                source_candidate="none",
                copy_candidate="none",
            ),
        )

    def test_substring(self) -> None:
        """A second substring inside a word still disqualifies the first display."""
        doc: Node = {
            "value": "Cat car Catwalk cat",
            "links": [
                {"text": "Cat", "url": PREFIX + "Cat"},
                {"text": "cat", "url": "https://example.org"},
            ],
        }
        check(doc, "Cat car Catwalk cat", [])
        self.assertEqual(
            replay(doc, Event(0, 3, 1)),
            Replay(
                same_raw=False,
                source_repeated=True,
                copy_repeated=False,
                source_candidate="exact",
                copy_candidate="none",
            ),
        )
        self.assertTrue(repeated("aaa", "aa"))

    def test_labels(self) -> None:
        """Reject comparing two positions of the same enclosing span."""
        link = Link(1, 1, 4, 4, 2, 11, 0)
        other = Link(1, 4, 5, 0, 12, 14, 1)
        labels = [link, other]
        gold = cover(1, 3, labels, lookup)
        self.assertEqual(gold, Label("exact", link, 4))
        self.assertEqual(cover(3, 2, labels, lookup), Label("overlap"))
        self.assertEqual(cover(6, 1, labels, lookup), Label("absent"))
        self.assertEqual(contrast(gold, cover(3, 1, labels, lookup)), "same_span")
        self.assertEqual(contrast(gold, cover(4, 1, labels, lookup)), "unverified")

    def test_nearest(self) -> None:
        """Choose nearest independently verified labels in both directions."""
        a = Label("exact", Link(7, 3, 4, 6, 4, 5, 0), 6)
        b = Label("inside", Link(6, 3, 5, 7, 4, 7, 0), 7)
        c = Label("exact", Link(9, 1, 2, 6, 1, 2, 0), 6)
        d = Label("exact", Link(4, 1, 2, 6, 1, 2, 0), 6)
        missing = Label("absent")
        row = Record(a, missing, [d, b, missing], [missing, c])
        statuses = dict(row.statuses())
        self.assertEqual(statuses["others"], "mixed")
        self.assertEqual(statuses["source_earlier"], "exact_inside_different")
        self.assertEqual(statuses["source_later"], "exact_exact_same")
        self.assertEqual(statuses["earlier_later"], "inside_exact_different")
        self.assertEqual(statuses["copy_earlier"], "unverified")
