"""Check independent cut matching and scoring with short invented books."""
# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]

from __future__ import annotations

import unittest
from dataclasses import replace
from itertools import product

from ai.training.parallel.revision.errata.open.audit import reference, replay
from ai.training.parallel.revision.errata.open.report import (
    compare,
    distinct,
    several,
    three,
    whole,
    word,
)
from ai.training.parallel.revision.errata.open.streams import cuts
from ai.training.parallel.revision.errata.open.test_open import (
    BODY,
    PREFIX,
    PRIOR,
    tiny,
    write,
)


class AuditTests(unittest.TestCase):
    """Compare eligibility scanners and replay from truncated source bytes."""

    def test_openings(self) -> None:
        """Exercise the quotes at the edges of the allowable phrases."""
        for length, lead, gap in product(range(10), (True, False), (0, 73, 74, 75)):
            header = b"ERRATA" if lead else b"Other"
            tokens = b"' x ' " + b"foo " * length + b"' y '"
            lines = [header, *([b"one"] * gap), tokens + b" transcriber " + tokens]
            self.assertEqual([c for c, _ in reference(lines)], list(cuts(lines)))

    def test_prefix(self) -> None:
        """Discarding a hidden suffix gives the same exact predictions."""
        lines = [BODY, PRIOR, PREFIX + b" bat ' ( this bat here ) .", PRIOR]
        row = write(lines)[1]
        replay(row, lines, tiny(), 1)
        with self.assertRaisesRegex(ValueError, "Changed prediction"):
            replay(replace(row, answers={}), lines, tiny(), 1)


class ScoreTests(unittest.TestCase):
    """Check misses, end boundaries, book margins and novelty filtering."""

    def test_missing(self) -> None:
        """An abstention cannot match an empty suffix."""
        q = write([PRIOR, PREFIX])[1]
        self.assertFalse(word(q, "repeat"))
        self.assertFalse(whole(q, "literal"))
        self.assertFalse(three(q, "nearby"))

    def test_ending(self) -> None:
        """The full score differs from a partial match or missing period."""
        q = write([BODY, PRIOR, PREFIX + b" bat ' ( this bat here ) ."])[1]
        self.assertTrue(whole(q, "nearby"))
        self.assertTrue(three(q, "nearby"))
        self.assertTrue(several(q))
        self.assertFalse(whole(q, "change"))
        self.assertFalse(whole(replace(q, length=q.length + 1), "nearby"))
        self.assertFalse(whole(replace(q, suffix=q.suffix[:-1]), "nearby"))

    def test_pair(self) -> None:
        """Each book has equal weight, even when queries per book differ."""
        win = write([BODY, PRIOR, PREFIX + b" bat '"])[1]
        loss = write([BODY, PRIOR, PREFIX + b" cat '"])[1]
        rows = [win, win, replace(loss, name="two")]
        score = compare(rows, "joint", "simple")
        self.assertEqual(score.right, 2)
        self.assertEqual(score.mean, 0.5)
        self.assertEqual(score.gained, 2)
        self.assertEqual(score.lost, 1)
        self.assertEqual(score.without_one, (-1, 2))

    def test_pair_repetition(self) -> None:
        """Exclude any earlier orientation and retain one new spelling pair."""
        a = write([BODY, PRIOR, PREFIX + b" bat '"])[1]
        reverse = replace(a, x="bat", target="dat")
        self.assertEqual(distinct([a, reverse, a]), [a])
        self.assertEqual(distinct([replace(a, prior=True), replace(a, known=True)]), [])
