"""Check same-paragraph evidence under truncation and movement of punctuation."""
# ruff: file-ignore[pytest-unittest-assertion]

from __future__ import annotations

import unittest

from ai.training.parallel.revision.errata.open.earlier import Local, quoted
from ai.training.parallel.revision.errata.open.streams import cuts
from ai.training.parallel.revision.errata.open.test_open import PREFIX


class EarlierTests(unittest.TestCase):
    """Contrast an exact prior quotation with a preceding independent passage."""

    def test_visible_only(self) -> None:
        """The current quote must be available before the writer sees the answer."""
        line = b"ERRATA " + PREFIX + b" cat ! ' and " + PREFIX + b" rat '"
        memory = Local()
        calls: dict[str, tuple[str, ...]] = {}
        for c in cuts([line]):
            if c.bridge != ("foo", "bar"):
                continue
            calls = memory.proposals(
                c, [], tuple(line.decode().split()[: c.stop]), bytearray()
            )
        self.assertEqual(calls["exact"], ("cat", "!", "'"))
        self.assertEqual(calls["same_row"], calls["exact"])
        self.assertEqual(calls["earlier"], ())
        self.assertEqual(calls["excerpt"], calls["paragraph"])
        self.assertEqual(calls["excerpt"], ("cat", "'"))

    def test_marks(self) -> None:
        """Changing only mark placement in the book gates the transfer."""
        previous = b"ERRATA ' bed ' foo bar ' bed . '"
        line = [previous, PREFIX]
        first, second = [c for c in cuts(line) if c.bridge == ("foo", "bar")]
        for body, active in ((b" cat . dat \n", False), (b" dat . cat \n", True)):
            memory = Local()
            memory.proposals(
                first,
                [],
                tuple(previous.decode().split()[: first.stop]),
                bytearray(body),
            )
            replies = memory.proposals(
                second, [previous], tuple(PREFIX.decode().split()), bytearray(body)
            )
            self.assertEqual(replies["marks"], ("dat", ".", "'"))
            self.assertEqual(bool(replies["combined"]), active)
            self.assertEqual(replies["combined"], replies["placed"])

    def test_punctuation(self) -> None:
        """Keep punctuation before a quote and reject long or incomplete excerpts."""
        self.assertEqual(quoted(("cat", ".", "!", "'"), "'"), ("cat", ".", "!", "'"))
        self.assertEqual(quoted(("cat", "bat", "'"), "'"), ("cat", "'"))
        self.assertEqual(quoted(("cat", "!", ".", "!", "'"), "'"), ("cat", "'"))
        self.assertEqual(quoted((",", "!"), "'"), ())
