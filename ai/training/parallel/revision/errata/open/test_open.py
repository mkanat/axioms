"""Test the prefix boundary, letter inventories, order and reuse of body passages."""
# ruff: file-ignore[pytest-unittest-assertion]

from __future__ import annotations

import unittest
from itertools import product
from typing import TYPE_CHECKING

from ai.training.parallel.revision.errata.collect import Mention
from ai.training.parallel.revision.errata.open.letters import (
    Interval,
    Inventory,
    Transfers,
    align,
)
from ai.training.parallel.revision.errata.open.passage import sites
from ai.training.parallel.revision.errata.open.run import History, continue_book
from ai.training.parallel.revision.errata.open.streams import Document, cuts
from ai.training.parallel.revision.errata.open.writer import Book, Writer, advance

if TYPE_CHECKING:
    from ai.training.parallel.revision.errata.open.run import Result

PREFIX = b"' dat ' foo bar '"
PRIOR = b"ERRATA ' murker ' foo bar ' marker ' ( alpha marker omega ) ."
BODY = b"cat cat alpha marker omega this bat here the rat"
BLANK = History(set(), set())


def tiny() -> Writer:
    """Make two earlier books agree about the second side of an invented phrase."""
    records = [
        Mention(n, 1, 1, old, new, 2, ("foo", "bar"))
        for n, old, new in (("a", "spice", "slice"), ("b", "seen", "seed"))
    ]
    return Writer(Inventory({"cat": 5, "bat": 1, "rat": 3}), records)


def write(lines: list[bytes], history: History = BLANK) -> list[Result]:
    """Expose the complete prediction pipeline with a miniature inventory."""
    return list(
        continue_book(tiny(), 1, history, Document("d", lines, list(cuts(lines))))
    )


class LetterTests(unittest.TestCase):
    """Treat letter strings as Collections, including their boundaries."""

    def test_ends(self) -> None:
        """Longest common prefix wins, even for repeated letters."""
        self.assertEqual(align("been", "ben"), Interval("e", "", "e", "n"))
        self.assertEqual(align("run", "runs"), Interval("", "s", "n", ""))
        self.assertEqual(align("run", "Run"), Interval("r", "R", "", "u"))
        self.assertIsNone(align("abc", "xyz"))
        self.assertIsNone(align("abc", "abc"))
        self.assertIsNone(align("abcd", "are"))
        self.assertEqual(Interval("ae", "ea", "R", "").width(), 1)
        self.assertEqual(Interval("ae", "ao", "R", "").width(), 2)

    def test_inventory(self) -> None:
        """Every possible alignment from a brute-force scan must be found."""
        words = {"".join(w): 42 for n in range(1, 6) for w in product("aé", repeat=n)}
        earlier = Inventory(words)
        for x in words:
            expected = {y: c for y in words if (c := align(x, y)) is not None}
            self.assertEqual(earlier.nearby(x), expected)

    def test_new_form(self) -> None:
        """Inside a longer word, retain the positions relative to both letters."""
        changes = Transfers({("teh", "the"), ("smoth", "smooth")})
        cell = Interval("eh", "he", "t", "")
        self.assertEqual(changes.support(cell), (1, 2, 1))
        self.assertEqual(dict(changes.novel("anteh", {})), {"anthe": cell})
        self.assertEqual(dict(changes.novel("andeh", {})), {})
        self.assertEqual(dict(changes.novel("anteh", {"anthe": cell})), {})


class PrefixTests(unittest.TestCase):
    """Changing anything to the right of a cut must leave its forecasts alone."""

    def test_activation(self) -> None:
        """The trigger must already be visible, even within a single paragraph."""
        self.assertEqual(list(cuts([PREFIX + b" ERRATA"])), [])
        self.assertEqual(list(cuts([PREFIX, b"ERRATA"])), [])
        rows = [b"Transcriber's " + PREFIX, *([b"a"] * 73), PREFIX, PREFIX]
        self.assertEqual([c.row for c in cuts(rows)], [0, 74])
        rows[74] = PREFIX + b" ERRATA"
        self.assertEqual([c.row for c in cuts(rows)], [0, 74, 75])

    def test_prefixes(self) -> None:
        """Test every possible truncation, including ones on a closing quote."""
        sample = (
            PREFIX
            + b" transcriber "
            + PREFIX
            + b" art ' changed from ' cart ' foo ' shall"
        )
        all_cuts = list(cuts([sample]))
        for n in range(1, len(sample.split()) + 1):
            visible = b" ".join(sample.split()[:n])
            self.assertEqual(
                list(cuts([visible])), [c for c in all_cuts if c.stop <= n]
            )

    def test_completion_invariance(self) -> None:
        """Future words, quotations and entire future paragraphs have no effect."""
        expected = write([BODY, PRIOR, PREFIX])[-1]
        self.assertEqual(expected.length, 0)
        for rest in (b" cat '", b" bat bat bat '", b" 123 .", PREFIX, b" ERRATA"):
            q = write([BODY, PRIOR, PREFIX + b" " + rest, b"rat", PRIOR])[1]
            self.assertEqual(q.answers, expected.answers)
            self.assertEqual(q.endings, expected.endings)
            self.assertEqual(q.size, expected.size)
            self.assertEqual(q.scope, 2)

    def test_history(self) -> None:
        """A completed paragraph becomes available only at the next one."""
        lines = [BODY, PRIOR + b" " + PREFIX, PREFIX]
        observed = [
            bool(b.prior) for _, b in advance(lines, list(cuts(lines)), Inventory({}))
        ]
        self.assertEqual(observed, [False, False, False, True])

    def test_trigger_row(self) -> None:
        """A trigger with an opening still starts a complete exclusion window."""
        rows = [PRIOR, *([b"box"] * 74), b"keep", PRIOR]
        last = write(rows)[-1]
        self.assertTrue(last.prior)
        for c, book in advance(rows, list(cuts(rows)), Inventory({})):
            if c.row > 0:
                self.assertEqual(book.counts, {"keep": 1})
                self.assertIn("marker", book.notes)

    def test_novelty(self) -> None:
        """Lookup history and already visible notes must both count."""
        sample = [BODY, PRIOR, PREFIX + b" zed '"]
        self.assertTrue(write(sample)[1].fresh)
        self.assertFalse(write(sample, History(set(), {"zed"}))[1].fresh)
        self.assertFalse(write([b"zed", *sample])[1].fresh)
        self.assertFalse(write([PRIOR, b"zed", sample[2]])[1].fresh)
        self.assertFalse(write([PRIOR, b"zed " + sample[2]])[1].fresh)


class PassageTests(unittest.TestCase):
    """Change order while holding inventories and frequencies fixed."""

    def test_reversal(self) -> None:
        """Distance and frequency agree, but changing order moves the answer."""
        q = write([BODY, PRIOR, PREFIX])[-1]
        r = write([b"cat cat alpha marker omega rat bat", PRIOR, PREFIX])[-1]
        self.assertEqual(q.answers["ordered"], "bat")
        self.assertEqual(q.answers["reversed"], "cat")
        self.assertEqual(q.answers["last"], "rat")
        self.assertEqual(q.answers["simple"], "cat")
        self.assertEqual(q.answers["joint"], "bat")
        self.assertEqual(r.answers["joint"], "rat")
        self.assertEqual(r.answers["simple"], "cat")

    def test_interval(self) -> None:
        """Transfer the passage around the new word, preserving its wrapper."""
        q = write([BODY, PRIOR, PREFIX])[-1]
        self.assertEqual(
            q.endings["change"], ["bat", "'", "(", "alpha", "bat", "omega", ")", "."]
        )
        self.assertEqual(
            q.endings["nearby"], ["bat", "'", "(", "this", "bat", "here", ")", "."]
        )
        self.assertEqual(q.endings["stop"], ["bat", "'"])

    def test_boundaries(self) -> None:
        """Adjacent occurrences remain distinct, without crossing paragraphs."""
        book = Book()
        book.record([b"a bat bat", b"bat b", b"bats"], Inventory({}))
        a, b, c = list(sites(book.text, "bat"))
        self.assertEqual(a.excerpt("bat", 1, 1), ("a", "bat", "bat"))
        self.assertEqual(b.excerpt("bat", 0, 1), ())
        self.assertEqual(c.excerpt("bat", 1, 0), ())
