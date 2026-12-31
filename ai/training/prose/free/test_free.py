# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]
"""Isolated checks of stopping, visibility and feedback on a local corpus."""

from __future__ import annotations

import io
import struct
import unittest
from contextlib import redirect_stderr
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import ClassVar, override

from ai.training.prose.free.continue_text import Writer, advance
from ai.training.prose.free.metrics import (
    LIMIT,
    Result,
    cycle,
    measure,
    reference,
    repeated,
)
from ai.training.prose.free.questions import Prompt, Surface
from ai.training.prose.free.replay import MISSING, Trace, decode, verify_step
from ai.training.prose.free.run import single
from ai.training.prose.free.sample import Opening
from ai.training.prose.live.engine import Reader
from ai.training.prose.live.local import local


class Scoring(unittest.TestCase):
    """End is an observed position. Silence predicts nothing."""

    def test_immediate(self) -> None:
        """Predicting End at a full paragraph is a next hit but no real six."""
        goal = reference(())
        self.assertEqual(goal.through, (0,))
        c = measure(goal, goal, set(), ())
        self.assertEqual(
            [c[x] for x in ("through6", "next", "correct1", "n1")], [1, 1, 0, 0]
        )
        d = measure(goal, Result((), "abstain"), set(), ())
        self.assertEqual((d["next"], d["end"], d["abstain"]), (0, 0, 1))

    def test_cap(self) -> None:
        """A writer using up the last real position has no prediction of End."""
        words = tuple(range(1, LIMIT + 1))
        goal = reference(words)
        self.assertEqual(goal, reference((*words, 1)))
        self.assertEqual(goal.stop, "limit")
        shorter = reference(words[:-1])
        self.assertEqual(shorter.stop, "End")
        c = measure(goal, shorter, set(), ())
        self.assertEqual(c["through36"], 0)
        self.assertEqual(c["real_correct"], LIMIT - 1)
        self.assertEqual(c["early"], 1)
        d = measure(shorter, goal, set(), ())
        self.assertEqual(d["late"], 1)

    def test_wrong_text(self) -> None:
        """A correct length does not entail a correct text through End."""
        c = measure(reference((1, 2)), reference((1, 3)), set(), ())
        self.assertEqual(
            (c["end_at_target"], c["end_with_text"], c["real_correct"]), (1, 0, 1)
        )

    def test_repetition(self) -> None:
        """Count cycles at the tail separately from an overlapping earlier repeat."""
        a = (1,) * 7 + (2,)
        self.assertTrue(repeated(a))
        self.assertFalse(cycle(a))
        self.assertEqual(cycle((1,) * 5), 0)
        self.assertEqual(cycle((1,) * 6), 1)
        self.assertEqual(cycle((3,) + (2, 3) * 3), 2)
        self.assertEqual(cycle((1, 2, 3) * 2), 0)
        b = (1, 2, 3, 4, 5, 6)
        self.assertEqual(cycle((2,) + b * 3), 6)
        r = reference(b * 3)
        c = measure(r, r, {b}, b)
        self.assertEqual(
            (c["copied_sixes"], c["possible_sixes"], c["echo"]), (3, 13, 1)
        )

    def test_decode(self) -> None:
        """Reject memory padding errors or a different committed length."""
        self.assertEqual(decode((0,) * 6), (0,))
        self.assertFalse(decode((MISSING,) * 6))
        with self.assertRaises(ValueError):
            decode((1, 0, 1, 0, 0, 0))
        good = Trace(0, 0, 1, (11, 0))
        w = Writer("a", "one", 1)
        verify_step(good, 0, w, reference((11,)))
        with self.assertRaises(ValueError):
            verify_step(good._replace(count=2), 0, w, reference((11,)))
        with self.assertRaises(ValueError):
            verify_step(good, 0, w, reference((12,)))


class Feedback(unittest.TestCase):
    """Use only the reader calls available to the writer on unrelated user prose."""

    reader: ClassVar[Reader]

    @classmethod
    @override
    def setUpClass(cls) -> None:
        """Make a separate position index from a single local document."""
        base = Path(cls.enterClassContext(TemporaryDirectory()))
        root = base / "training"
        root.write_text(
            "it was a sunny day on the hill\nit was a cold evening\n", encoding="utf-8"
        )
        with redirect_stderr(io.StringIO()):
            local([root], base)
        cls.reader = cls.enterClassContext(Reader(prepared=base))

    def test_future_and_ids(self) -> None:
        """The author's unseen words and their file numbers cannot influence a choice."""
        names = self.reader.names
        k = names.known
        # Offset zero and one are reserved by this corpus format.
        question = Opening(4, 0, 1, 2)
        visible = names.number("was")
        expected = names.encode("Quendov was")
        earlier = names.encode("Quendov was sunne")
        w = Writer("old", "history", 6)
        for book, (index, future) in enumerate(((0, visible), (1, k), (2, 1))):
            with TemporaryDirectory() as t:
                path = Path(t)
                vocab = ["sunne", "glint"]
                vocab.insert(index, "quendov")
                u = k + index
                y = k + vocab.index("sunne")
                (path / "new").write_text("\n".join(vocab) + "\n", encoding="utf-8")
                (path / "pages").write_bytes(struct.pack("<2I", 0, 0))
                (path / "starts").write_bytes(struct.pack("<3I", 2, 6, 10))
                (path / "text").write_bytes(
                    struct.pack("<10I", 0, 0, u, visible, y, 0, u, visible, future, 0)
                )
                surface = Surface(path, names)
                p = surface.show(question)
                self.assertEqual(p, Prompt((earlier,), expected), book)
                self.assertEqual(set(surface.inward), {u, y})
                draft = advance(self.reader, p, [w])["old"]
                self.assertEqual(surface.original(draft.words), (y,))
                self.assertEqual(draft.stop, "End")

    def test_order(self) -> None:
        """Two strides part ways. Both still agree exactly with the isolated CLI path."""
        r = self.reader
        p = Prompt((), r.names.encode("it was a sunny"))
        a = Writer("a", "one", 6)
        b = Writer("b", "one", 1)
        c = Writer("c", "one_col", 1)
        together = advance(r, p, [a, b, c])
        self.assertEqual(together, advance(r, p, [c, b, a]))
        for w in (a, b, c):
            self.assertEqual(together[w.name], single(r, p, w))
        self.assertLess(len(together["a"].steps), len(together["b"].steps))
        self.assertEqual(together["a"].words, together["b"].words)
        self.assertEqual(together["a"].stop, "End")
        self.assertEqual(
            advance(r, p, [a], limit=2)["a"].words, r.names.encode("day on")
        )
        with self.assertRaises(ValueError):
            advance(r, p, [a, a])
        with self.assertRaises(ValueError):
            advance(r, Prompt((), ()), [a])
