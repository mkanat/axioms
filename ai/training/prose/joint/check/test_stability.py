# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]
"""Test the smaller vote, paired comparisons and literal fallbacks."""

from __future__ import annotations

import unittest
from pathlib import Path
from struct import pack
from tempfile import TemporaryDirectory

from ai.training.prose.joint.check.collect import PRIMARY, Corpus
from ai.training.prose.joint.check.constraint import Vote
from ai.training.prose.joint.check.orders import Query
from ai.training.prose.joint.check.replay import SCRATCH, Record
from ai.training.prose.joint.check.stability import (
    Cut,
    loaded,
    spellings,
    stable,
    stronger,
)


class Stability(unittest.TestCase):
    """Check agreements that need not share an address."""

    q = Query(0, 1, 3, (8, 2, 4, 5), 0, Record(14, 1, 2, 17, 1, 2), Record())

    def test_words(self) -> None:
        """An issued End is not a silent vote."""
        line = [11, *([0] * 7), 2, 9, 5, 0, *([0] * 10)]
        body = memoryview(pack("<22I", *line)).cast("I")
        self.assertEqual(
            spellings(body, self.q, {"end": 14, "none": 0}, 9), {"end": 0, "none": 9}
        )
        line[9] = 0
        body = memoryview(pack("<22I", *line)).cast("I")
        with self.assertRaises(ValueError):
            spellings(body, self.q, {"end": 14}, 9)

    def test_hiding(self) -> None:
        """A weaker vote can agree even if some single-position votes would fail."""
        hidden = [
            Vote(0, 1, 0, Record(40, 2, 2, 9, 0, 1)),
            Vote(2, 0, 0, self.q.ordinary),
            Vote(4, 1, 0, Record(40, 2, 2, 9, 0, 1)),
        ]
        policies = stable(self.q, 9, hidden)
        self.assertEqual(policies["keep_joint"], 0)
        self.assertEqual(policies["keep_each"], 0)
        self.assertEqual(policies["keep_pass"], 9)
        self.assertEqual(policies["extra_match"], 9)
        self.assertEqual(policies["hold_tie"], 9)

    def test_strong(self) -> None:
        """Use a changed literal control only where there is no published override."""
        SCRATCH.mkdir(parents=True, exist_ok=True)
        with TemporaryDirectory(dir=SCRATCH) as folder:
            source = Corpus.__new__(Corpus)
            source.split = "dev"
            source.prose = source.ledger = Path(folder)
            literal = source.prose / "literal"
            literal.mkdir()
            strong = literal / "dev.strong_next"
            strong.write_bytes(
                PRIMARY.pack(3, 5, 0, 0, 0, 0, 0) + PRIMARY.pack(9, 7, 0, 0, 0, 0, 0)
            )
            self.assertEqual(loaded(strong, [1, 3, 4, 9, 12]), {3: 5, 9: 7})
            (source.ledger / "dev.rare_next").touch()
            (source.ledger / "dev.gap_next").touch()
            (source.ledger / "dev.next").write_bytes(PRIMARY.pack(9, 0, 0, 0, 0, 0, 0))
            cuts = [
                Cut(3, (), 1, 5, {"one": 4, "policy_primary": 7, "keep_joint": 4}),
                Cut(9, (), 2, 7, {"one": 4, "policy_primary": 8, "keep_joint": 8}),
            ]
            stronger(source, cuts)
            self.assertEqual(cuts[0].replies["keep_joint"], 5)
            self.assertEqual(cuts[0].replies["next"], 5)
            self.assertEqual(cuts[1].replies["keep_joint"], 8)
            self.assertEqual(cuts[1].replies["next"], 0)
            self.assertEqual(cuts[1].replies["rare_next"], 7)
