"""Exercise the all-pattern control independently of the development counts."""

# ruff: file-ignore[pytest-unittest-assertion,pytest-unittest-raises-assertion]

from __future__ import annotations

import unittest
from itertools import starmap
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.prose.overlap.replies.joint.depth.report import ALL, Evidence
from ai.training.prose.overlap.replies.joint.depth.run import EARLIER, WITNESS, Choice
from ai.training.prose.overlap.replies.joint.mobility.equal.direct import Direct, joined
from ai.training.prose.overlap.replies.joint.mobility.equal.examples import Trace, trace
from ai.training.prose.overlap.replies.joint.mobility.equal.report import (
    SHAPES,
    Sites,
    Trial,
)
from ai.training.prose.overlap.replies.joint.mobility.equal.run import META, RECORD
from ai.training.prose.overlap.replies.joint.run import Case

FULL = (1 << 31) - 1
ALL_TRIPLES = (1 << 10) - 1
OPENING = EARLIER.index("opening")


def example() -> Direct:
    """Provide a synthetic comparison where a single other position of X differs."""
    q = Case(OPENING, 0, 10, 1, 1, 1, 1, 1, 1, 0, 1, 0)
    choice = Choice(OPENING, q.request, q.sparse, 0, (1, 2, 3, 4, 5), 6, 7)
    issued = (Sites(1, 1, 1, 1, 2, 2),) * len(SHAPES)
    rival = list(issued)
    site = next(i for i, s in enumerate(SHAPES) if not s.role and s.old != s.new)
    rival[site] = Sites(1, 0, 0, 0, 0, 0)
    return Direct(
        Trial(q, ALL_TRIPLES, issued, tuple(rival)), Evidence(choice, FULL, FULL)
    )


class TestDirect(unittest.TestCase):
    """Check equality of direct sets, the supplemental panels and the examples."""

    def test_partitions(self) -> None:
        """A missing larger pattern changes different and partial independently."""
        pair = example()
        pair.validate()
        self.assertIn("full", list(pair.panels()))
        self.assertIn("same_sparse", list(pair.panels()))
        one = pair.evidence._replace(issued=FULL ^ ALL[6])
        changes = pair._replace(evidence=one)
        changes.validate()
        self.assertIn("different", list(changes.panels()))
        self.assertNotIn("same", list(changes.panels()))
        missing = pair._replace(evidence=one._replace(rival=one.issued))
        missing.validate()
        self.assertIn("partial_lexical", list(missing.panels()))
        self.assertIn("same", list(missing.panels()))
        self.assertNotIn("full", list(missing.panels()))
        for k in (2, 3):
            bad = one._replace(issued=one.issued ^ ALL[k])
            with self.assertRaises(ValueError):
                pair._replace(evidence=bad).validate()

    def test_examples(self) -> None:
        """Test both directions, neither right, a tie and an unequal direct set."""
        pair = example()
        item = pair.item
        self.assertEqual(trace(pair), Trace(pair, 5, "issued", "correct"))
        reverse = pair._replace(
            item=item._replace(issued=item.rival, rival=item.issued)
        )
        self.assertEqual(trace(reverse), Trace(reverse, 5, "rival", "error"))
        neither = pair._replace(
            item=item._replace(question=item.question._replace(own=0))
        )
        self.assertEqual(trace(neither), Trace(neither, 5, "issued", "neither"))
        self.assertIsNone(trace(pair._replace(item=item._replace(issued=item.rival))))
        self.assertIsNone(
            trace(pair._replace(evidence=pair.evidence._replace(issued=FULL ^ ALL[6])))
        )

    def test_match(self) -> None:
        """Verify correct pairing after skipping ineligible direct comparisons."""
        pair = example()
        item = pair.item
        q = pair.evidence.choice
        with TemporaryDirectory() as temp:
            work, depth = Path(temp) / "equal", Path(temp) / "depth"
            work.mkdir()
            depth.mkdir()
            with (
                (depth / "words").open("wb") as words,
                (depth / "meta").open("wb") as meta,
            ):
                q._replace(request=9).put(meta, words)
                q.put(meta, words)
            (depth / "witnesses").write_bytes(WITNESS.pack(*([2] * 31)) * 4)
            (work / "groups").write_bytes(META.pack(*item.question, item.shared))
            (work / "sites").write_bytes(
                b"".join(starmap(RECORD.pack, (*item.issued, *item.rival)))
            )
            block = (depth / "words").read_bytes()[-48:]
            (work / "words").write_bytes(block)
            self.assertEqual(list(joined(work, depth)), [pair])
            (work / "words").write_bytes(block[24:] + block[:24])
            with self.assertRaises(ValueError):
                list(joined(work, depth))


if __name__ == "__main__":
    unittest.main()
