"""Check the signed restriction, sign inference and verbatim checks."""
# ruff: file-ignore[pytest-unittest-assertion]

from __future__ import annotations

import unittest

from ai.training.parallel.revision.errata.open.position import choose, local
from ai.training.parallel.revision.errata.open.stability import (
    Evidence,
    movement,
    propose,
)
from ai.training.parallel.revision.errata.open.streams import cuts
from ai.training.parallel.revision.errata.open.test_open import (
    BODY,
    PREFIX,
    PRIOR,
    tiny,
)
from ai.training.parallel.revision.errata.open.verbatim import span
from ai.training.parallel.revision.errata.open.writer import advance


class PositionTests(unittest.TestCase):
    """Hold spelling and counts fixed across the two signs."""

    def test_sign(self) -> None:
        """Prefer the most frequent candidate on the requested side."""
        writer = tiny()
        lines = [BODY, PRIOR, PREFIX]
        for c, book in advance(lines, list(cuts(lines)), writer.lexicon):
            if c.row != 2:
                continue
            origin = book.anchors[(c.bridge, c.quote)]
            choices = local(writer, book, c.word, origin.at)
            direct = choose(choices, 1)
            reverse = choose(choices, -1)
            self.assertEqual(direct["all-simple-free"], "cat")
            self.assertEqual(direct["all-simple-ordered"], "rat")
            self.assertEqual(reverse["all-simple-ordered"], "cat")
            self.assertEqual(
                direct["all-simple-reversed"], reverse["all-simple-ordered"]
            )
            self.assertEqual(propose(Evidence(writer, 1, set()), c, book), direct)

    def test_vote(self) -> None:
        """The same notice ordering can produce opposite position evidence."""
        rows = [PRIOR, PREFIX + b" bat '"]
        observed: set[frozenset[str]] = set()
        self.assertEqual(movement([BODY, *rows], tiny(), observed), 1)
        self.assertIn(frozenset({"bat", "dat"}), observed)
        self.assertEqual(movement([b"bat cat marker", *rows], tiny(), observed), -1)
        self.assertEqual(movement([b"bat marker bat", *rows], tiny(), observed), 0)

    def test_both_directions(self) -> None:
        """A recurring candidate can occur on either side of a unique origin."""
        writer = tiny()
        lines = [b"bat marker bat", PRIOR, PREFIX]
        for c, book in advance(lines, list(cuts(lines)), writer.lexicon):
            if c.row != 2:
                continue
            origin = book.anchors[(c.bridge, c.quote)]
            (only,) = local(writer, book, c.word, origin.at)
            self.assertTrue(only.before)
            self.assertTrue(only.after)
            self.assertEqual(propose(Evidence(writer, 1, set()), c, book), {})

    def test_boundaries(self) -> None:
        """Count verbatim words, without matching inside a longer spelling."""
        self.assertIn(span(["cat", "here"]), b" a cat here . ")
        self.assertNotIn(span(["cat", "here"]), b" a scat here . ")
        self.assertNotIn(span(["cat", "here"]), b" a cat hereby . ")
