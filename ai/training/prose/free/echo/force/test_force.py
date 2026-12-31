# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]
"""Check the writer in temporary workspaces without opening any corpus."""

from __future__ import annotations

import subprocess
import unittest
from array import array
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, ClassVar, override
from unittest.mock import Mock

from ai.training.prose.free.echo.force.draft import pad
from ai.training.prose.free.echo.force.live import Turn, generate, nearest, take
from ai.training.prose.free.echo.force.run import NAME, verify
from ai.training.prose.free.echo.witness import Training
from ai.training.prose.free.questions import Prompt
from ai.training.prose.live.engine import Decision, Reader
from ai.training.prose.run import compile_program

if TYPE_CHECKING:
    from ai.training.prose.live.names import Words


def expected(rows: tuple[Words, ...]) -> list[int]:
    """Enumerate starts directly without using the production ring."""
    out = []
    n = 0
    for row in rows:
        for cut in range(1, len(row) + 1):
            known = row[:cut]
            for h in (3, 5):
                j = cut - h
                for i in range(cut - 6, -1, -1):
                    if j - i > 30 or known[j:] != known[i : i + h]:
                        continue
                    head = int(i == 0 or known[i - 1] != known[j - 1])
                    out.extend((n, h, j - i, head, *known[i:j], *known[i : i + 6]))
            n += 1
    return out


G = (1, 2, 3, 4, 5, 6)


class CandidateCreation(unittest.TestCase):
    """Compare exact streams, including the first opportunity after a return."""

    base: ClassVar[Path]
    binary: ClassVar[Path]

    @classmethod
    @override
    def setUpClass(cls) -> None:
        """Build into an isolated temporary folder."""
        cls.base = Path(cls.enterClassContext(TemporaryDirectory()))
        cls.binary = compile_program(NAME + "/questions", cls.base)

    def run_on(self, rows: tuple[Words, ...]) -> list[int]:
        """Send a complete stream and recover the independently posed questions."""
        text = array("I", [0, 0])
        for row in rows:
            text.extend((*row, 0))
        src = self.base / "stream"
        dest = self.base / "output"
        src.write_bytes(text.tobytes())
        subprocess.run([self.binary, src, dest], check=True, capture_output=True)
        return list(array("I", dest.read_bytes()))

    def test_tiny(self) -> None:
        """Exercise every binary sequence of length ten, plus very short rows."""
        rows = ((1,), (1, 2, 3), *product((1, 2), repeat=10))
        self.assertEqual(self.run_on(rows), expected(rows))

    def test_boundary(self) -> None:
        """Test a full ring, 30 and 31, spelling IDs beyond the signed limit."""
        special = 2**31 + 27
        rows = (
            (special,) * 41,
            G * 16,
            G + (7,) * 24 + G,
            G + (7,) * 25 + G,
            G,
            G[:3],
            G[:5],
            (special,) * 34 + G * 3,
        )
        self.assertEqual(self.run_on(rows), expected(rows))

    def test_unseen(self) -> None:
        """Stop before End or append arbitrary different answers to identical openings."""
        prefix = (*G, 8, 9, *G[:3])
        before = self.run_on((prefix,))
        self.assertEqual(before, expected((prefix,)))
        for rest in (G[3:], (123, 26, 1), G * 7):
            self.assertEqual(self.run_on((prefix + rest,))[: len(before)], before)

    def test_votes(self) -> None:
        """Check collisions, displacement ties, support, End, deletion and article votes."""
        binary = compile_program(NAME + "/test_native", self.base)
        result = subprocess.run([binary], check=True, capture_output=True)
        self.assertEqual(result.stdout, b"ok\n")

    def test_manifest(self) -> None:
        """Refuse a missing seal entry and changed contents."""
        (self.base / "inputs.sha256").write_text("", encoding="ascii")
        with self.assertRaises(ValueError):
            verify(self.base, "inputs", ("data",))
        (self.base / "data").write_bytes(b"\x07")
        (self.base / "inputs.sha256").write_text(
            f"bad  {self.base}/data\n", encoding="ascii"
        )
        with self.assertRaises(ValueError):
            verify(self.base, "inputs", ("data",))


class Reopening(unittest.TestCase):
    """A later decision can use the received text or the growing draft."""

    def test_nearest(self) -> None:
        """The nearest writer-generated site can replace a more distant observed one."""
        words = (*G, 1, 2, 3, 7, 8, 9, 1, 2, 3)
        recent = nearest(words, len(words))
        original = nearest(words, 6)
        if recent is None or original is None:
            self.fail("Expected two possible origins")
        self.assertEqual((recent.d, recent.suffix), (6, (7, 8, 9)))
        self.assertEqual((original.d, original.suffix), (12, G[3:]))
        self.assertIsNone(nearest(words, 5))

    def test_later(self) -> None:
        """An exact displacement does not override the ordinary immediate End."""
        t = Mock(spec=Training)
        t.test = Mock(return_value=Mock(exact=True))
        site = nearest(G + G[:3], 6)
        turn = Turn("repeat", 3, 6)
        self.assertEqual(take(turn, Decision((0,), "x"), site, t).after, (0,))
        self.assertEqual(take(turn, Decision((), "x"), site, t).after, G[3:])
        t.test = Mock(return_value=Mock(exact=False))
        self.assertEqual(take(turn, Decision((2, 0), "x"), site, t).after, (2, 0))
        self.assertNotEqual(pad((0,)), pad(()))

    def test_feedback(self) -> None:
        """At offset six the only qualifying G may come from the writer itself."""
        r = Mock(spec=Reader)
        r.inspect = Mock(side_effect=tuple)

        def decide(v: Words, _rule: str, _earlier: tuple[Words, ...]) -> Decision:
            if len(v) == 9:
                reply = (9, 9, 9, 1, 2, 3)
            elif len(v) == 12:
                reply = (1, 2, 3, 0)
            else:
                reply = (7, 0)
            return Decision(reply, "x")

        r.decide = Mock(side_effect=decide)
        t = Mock(spec=Training)
        t.test = Mock(return_value=Mock(exact=True))
        prompt = Prompt((), G + G[:3])
        cycle = generate(r, t, prompt)
        self.assertEqual(cycle["repeat"].result.words, (4, 5, 6, 1, 2, 3) * 6)
        self.assertEqual(cycle["repeat"].result.stop, "limit")

        def support(span: Words) -> Mock:
            return Mock(exact=span == G + G)

        t.test = Mock(side_effect=support)
        out = generate(r, t, prompt)
        self.assertEqual(out["received"].result, out["once"].result)
        self.assertEqual(out["three"].result.words, (9, 9, 9, 1, 2, 3, 7))
        self.assertEqual(out["once"].result.words, (4, 5, 6, 1, 2, 3, 7))
        self.assertEqual(out["repeat"].result.words, (4, 5, 6, 1, 2, 3, 4, 5, 6, 7))
        self.assertTrue(out["repeat"].steps[2].generated)
        self.assertFalse(out["received"].steps[2].generated)
