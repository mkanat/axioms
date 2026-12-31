# ruff: file-ignore[pytest-unittest-assertion,pytest-unittest-raises-assertion]
"""Verify the effects of reserving competitors and recounting the remaining rows."""

from __future__ import annotations

import itertools
import unittest
from array import array
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.simple.align import ledger, prepare, remainder, score
from ai.training.simple.align.test_align import data


class TestRemainder(unittest.TestCase):
    """Create an initially too-common shared spelling and remove its other occurrences."""

    def test_recount(self) -> None:
        """A word on 65 pages becomes an eligible singleton in round two."""
        with TemporaryDirectory() as p:
            root = Path(p)
            work = root / "work"
            examples = [
                f"topic cites four words label{x}{y} . bright"
                for x, y in itertools.product("abcdefgh", repeat=2)
            ]
            for lang in ("en", "simple"):
                data(root, "train", lang, examples)
            data(root, "dev", "en", ["ordinary writer now uses bright"])
            data(root, "dev", "simple", ["another author chose instead bright"])
            folder = prepare.prepare("dev", root, work)
            prepare.write(folder, prepare.compile_program("match", work))
            ledger.export("dev", work)
            score.run("dev", root, work)
            remainder.run("dev", work)
            for mode in ("visible", "hidden"):
                trial = remainder.Study(folder, "dev", mode)
                trial.run()
                for lang in ("en", "simple"):
                    frozen = trial.totals[(mode, "same", lang, "frozen", 3)]
                    second = trial.totals[(mode, "same", lang, "recount", 2)]
                    third = trial.totals[(mode, "same", lang, "recount", 3)]
                    self.assertEqual(frozen.after, 0)
                    self.assertEqual(second.never_proposed, 1)
                    self.assertEqual(second.gain, 1)
                    self.assertEqual(third.after, 1)
                    self.assertEqual(third.active, 0)

    def test_occupied(self) -> None:
        """Reject any new nomination whose destination has already been assigned."""
        offered = memoryview(array("I", [1, 0, 1, 1]))
        ballots: remainder.Ballots = {"en": offered, "simple": offered}
        state = remainder.fresh(1)
        assigned = remainder.verify(ballots, state, 4)
        self.assertEqual(assigned["simple"][0], 1)
        with self.assertRaisesRegex(ValueError, "removed endpoint"):
            remainder.verify(ballots, assigned, 4)
