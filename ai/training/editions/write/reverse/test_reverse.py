# ruff: file-ignore[pytest-unittest-assertion,pytest-unittest-raises-assertion]
"""Check reverse votes, exposure boundaries, same-size proposals and exact grading."""

from __future__ import annotations

import subprocess
import tempfile
import unittest
from pathlib import Path
from typing import ClassVar, override

from ai.training.editions.write.reverse.choose import MATCHED, Plan
from ai.training.editions.write.reverse.drafts import (
    Back,
    Draft,
    Stamp,
    compile_program,
)
from ai.training.editions.write.reverse.local import Boundaries, Comparisons, Event
from ai.training.editions.write.reverse.score import Row
from ai.training.editions.write.run import END

TRAIN = (
    ["he can mark .\the will mark ."] * 3
    + ["he may walk .\the will walk ."] * 2
    + ["she may mark .\tshe will mark ."] * 4
    + ["old trees\tyoung green trees"] * 2
    + ["the rain\tthe rain now"] * 2
)


class ReverseTest(unittest.TestCase):
    """Read the production reverse votes under a controlled set of changes."""

    exe: ClassVar[Path]

    @classmethod
    @override
    def setUpClass(cls) -> None:
        """Build the reverse checker once."""
        folder = tempfile.TemporaryDirectory()
        cls.addClassCleanup(folder.cleanup)
        cls.exe = compile_program(Path(folder.name))

    def examine(self, *examples: str) -> list[tuple[int, ...]]:
        """Read the four approval conditions in order."""
        p = self.exe.with_name("train")
        p.write_text("\n".join(TRAIN) + "\n", encoding="utf-8")
        execution = subprocess.run(
            [self.exe, p],
            input="\n".join(examples) + "\n",
            capture_output=True,
            encoding="utf-8",
            check=True,
        )
        return [
            tuple(map(int, row.split(",")[4:8]))
            for row in execution.stdout.splitlines()
        ]

    def test_recovery(self) -> None:
        """The same changed word, known prior X, and true draft context can disagree."""
        a, b, c, d = self.examine(
            "he can mark .\the will mark .\t1 1 1 1",
            "he may walk .\the will walk .\t1 1 1 1",
            "he may mark .\the will mark .\t1 1 1 1",
            "he can mark .\tshe will mark .\t1 1 1 1",
        )
        self.assertEqual(a, (1, 1, 1, 0))
        self.assertEqual(b, (1, 1, 0, 1))
        self.assertEqual(c, (0, 0, 0, 1))
        self.assertEqual(d, (1, 0, 1, 0))

    def test_collections(self) -> None:
        """Require the same span in both directions, including at the boundary."""
        a, b, c = self.examine(
            "old trees\tyoung green trees\t0 0 1 2",
            "old trees\tyoung green trees\t0 0 1 1",
            "the rain\tthe rain now\t2 2 1 2",
        )
        self.assertEqual(a, (1, 1, 1, 1))
        self.assertEqual(b, (0, 0, 0, 0))
        self.assertEqual(c, (1, 1, 1, 1))


class ChoicesTest(unittest.TestCase):
    """Verify the controls on a toy draft with three genuine changes."""

    def test_quotas(self) -> None:
        """Preserve change size and introduced occurrences within an utterance."""
        changes = (
            Stamp(0, 0, ("can",), ("will",), 2, 8, 4),
            Stamp(1, 1, ("you",), ("thou",), 2, 2, 3),
            Stamp(3, 3, ("soon",), ("this", "day"), 2, 3, 2),
        )
        a = ("can", "you", "come", "soon", "?", END)
        b = ("will", "thou", "come", "this", "day", "?", END)
        yes = Back(1, 1, 1, 1, 2, 5, 2, 1)
        no = Back(0, 0, 0, 0, 0, 0, 0, -1)
        plan = Plan.prepare(13, Draft(a, b, changes), (yes, no, yes))
        row = Row.evaluate(plan, ("will", "you", "come", "this", "day", "?", END))
        self.assertEqual(row.sent["all"], b)
        self.assertEqual(row.sent["copy"], a)
        self.assertTrue(row.values["full"].exact)
        self.assertFalse(row.values["share"].exact)
        self.assertEqual(row.values["share"].matched, 2)
        for m in MATCHED:
            self.assertEqual(row.values[m].edits, 2)
            self.assertEqual(row.values[m].issued, 3)
            self.assertEqual(len(row.sent[m]), len(b))
        with self.assertRaises(ValueError):
            Plan.prepare(13, Draft(a, b, changes), (yes,))

    def test_boundaries(self) -> None:
        """An ambiguous flank is unknown even if one interval is exact."""
        a = Boundaries.make(("red", "leaves", "fall", "on", "me", END))
        b = Boundaries.make(("red", "leaves", "drop", "on", "me", END))
        c = Boundaries.make(("red", "leaves", "drop", "on", "me", "red", "leaves", END))
        s = Stamp(2, 2, ("fall",), ("drop",), 2, 2, 4)
        self.assertEqual(a.bracket(s, b), ("drop",))
        self.assertIsNone(a.bracket(s, c))
        t = Stamp(5, 5, (END,), ("now", END), 3, 4, 2)
        d = Boundaries.make(("on", "me", "now", END))
        self.assertEqual(a.bracket(t, d), ("now",))

    def test_matched(self) -> None:
        """Match each accepted cut at most once under a criterion."""
        data = Comparisons()
        for d in range(2, 5):
            change = Stamp(0, 0, ("did",), ("has",), 3, 4, min(d, 3))
            event = Event(bytes([d]), d == 4, d == 2, d == 4)
            data.add((1, 1, 1, 1, 1), change, event)
        found = {k: (a.tie, b.tie) for k, a, b in data.pairs()}
        self.assertEqual(found["same"], (b"\x04", b"\x02"))
        self.assertEqual(found["both"], (b"\x04", b"\x03"))
        self.assertEqual(found["both"], found["votes"])
