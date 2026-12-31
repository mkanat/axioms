# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]
"""Tiny paragraphs with known positions, including overlapping repeats."""

from __future__ import annotations

import unittest
from array import array
from contextlib import ExitStack
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING
from unittest.mock import Mock

from ai.training.prose.free.echo.alternatives import POLICIES, approved, source_checks
from ai.training.prose.free.echo.report import compare, first
from ai.training.prose.free.echo.run import Trials
from ai.training.prose.free.echo.witness import (
    Evidence,
    Return,
    Supplied,
    Training,
    repeats,
)
from ai.training.prose.free.metrics import Result
from ai.training.prose.free.questions import Prompt
from ai.training.prose.live.engine import Decision, Literal, Reader
from ai.training.prose.live.engine import Evidence as Visible
from ai.training.prose.live.write import Step

if TYPE_CHECKING:
    from ai.training.prose.live.names import Words


def indexed(r: Reader, rows: tuple[Words, ...]) -> None:
    """Build the native index independently by sorting positions in tiny paragraphs."""
    path = r.base / "links" / "index"
    path.mkdir(parents=True)
    text = [0, 0]
    for row in rows:
        text.extend((*row, 0))
    positions = sorted(
        (i for i, x in enumerate(text) if x),
        key=lambda i: (text[i], text[i - 1], text[i - 2] if text[i - 1] else 0),
    )
    counts = [sum(text[i] < v for i in positions) for v in range(max(text) + 2)]
    for k, a in (("positions", positions), ("text", text), ("counts", counts)):
        (path / k).write_bytes(array("I", a).tobytes())


G = (1, 2, 3, 4, 5, 6)
ABSENT = Evidence(
    seen=False, any=False, exact=False, near=False, halves=False, literal=False
)
ALL = Evidence(seen=True, any=True, exact=True, near=True, halves=True, literal=True)


def shown(prompt: Words) -> Visible:
    """Arrange for a confirmed return with recipient X at [4, 7)."""
    one = Literal(1, 1, 1, 42, 1, 42, 1, 0)
    return Visible(prompt, {}, one, one, {"one": [42, 4, 0, 0, 0, 3]}, ())


class Echo(unittest.TestCase):
    """Test both kinds of evidence and their effect on continued writing."""

    def test_scores(self) -> None:
        """Keep the loss of an intended repetition even if the new answer is shorter."""
        author = Result(G + G, "End")
        new = Result(G, "End")
        c = compare(new, author, author)
        self.assertEqual(c["lost_exact_repeat"], 1)
        self.assertEqual(c["first_change_on_path"], 1)
        self.assertEqual(c["after_repeat"], 0)
        self.assertEqual(c["before_repeat"], 0)
        self.assertEqual(c["common_six"], 0)
        self.assertEqual(compare(author, new, new)["whole_first_before"], 1)
        self.assertEqual(compare(author, new, new)["on_path_six_real"], 0)
        with self.assertRaises(ValueError):
            first([], new, author, author)
        log = [
            {
                "offset": "6",
                "before": "1 2 3 4 5 6",
                "changed": "1",
                "retained": "0",
                "rejected": "3",
            }
        ]
        audit = first(log, new, author, author)
        self.assertEqual(audit["correct_replaced"], 1)
        self.assertEqual(audit["offers_rejected"], 3)
        self.assertEqual(
            first(log, new, author, Result((4,), "End"))["first_rejected_on_path"], 0
        )

    def test_repeats(self) -> None:
        """Fill the last new coordinate exactly once regardless of offer boundaries."""
        for size in range(7, 37):
            row = (1,) * size
            events = list(repeats(row))
            self.assertEqual(len(events), (size - 5) * (size - 6) // 2)
            block = []
            for start in range(0, size, 6):
                block.extend(repeats(row[: start + 6], start))
            self.assertEqual(block, events)

    def test_supplied(self) -> None:
        """Do not cross boundaries. Permit separate evidence for each half."""
        h = Supplied(Prompt((G, G), G))
        self.assertEqual(h.test(G + G), ABSENT._replace(seen=True))
        h = Supplied(
            Prompt(((1, 2, 3, 7, 7, 7, 1, 2, 3),), (4, 5, 6, 7, 7, 7, 4, 5, 6))
        )
        self.assertEqual(h.test(G + G), ABSENT._replace(halves=True))
        h = Supplied(Prompt((), G + (2,) * 25 + G))
        self.assertEqual(
            h.test(G + (1,) * 24 + G), ABSENT._replace(seen=True, near=True)
        )

    def test_site(self) -> None:
        """Distinguish the supplied distance from the complete intervening wording."""
        h = Supplied(Prompt(((*G, 7, *G),), G + G))
        self.assertEqual(h.test((*G, 8, *G)), ALL._replace(literal=False))
        self.assertEqual(h.test(G + G), ALL)
        self.assertEqual(
            h.test((*G, 7, 7, *G)), ABSENT._replace(seen=True, any=True, near=True)
        )

    def test_sources(self) -> None:
        """Distinguish generated X, reuse of a training site and reuse by history."""
        r = Mock(spec=Reader)
        d = Decision(G, "confirmed", 42)
        q = Prompt((), G)
        e = shown(G + G)
        log = [Step(e, Decision(G, "joint", 42), G)]
        self.assertEqual(source_checks(r, q, e, d, log), {"moved", "origin"})
        self.assertEqual(source_checks(r, Prompt((), G + G), e, d, []), set())
        r.literal = Mock(return_value=Decision(G, "one", 42))
        # The only matching position of 6 with six following is position 5.
        self.assertEqual(source_checks(r, q, e, Decision(G, "prefix"), []), {"copied"})
        self.assertEqual(
            source_checks(r, Prompt((), G + G), e, Decision(G, "prefix"), []), set()
        )

    def test_checks(self) -> None:
        """Verify all-zero checks, exact-only and straddled inputs."""
        exact = ABSENT._replace(exact=True, any=True, halves=True, seen=True)
        supported = Return(7, 7, ABSENT, exact)
        self.assertFalse(approved("never", [supported]))
        self.assertFalse(approved("span", [supported]))
        self.assertTrue(approved("signed", [supported]))
        self.assertFalse(approved("near", [supported]))
        with self.assertRaises(ValueError):
            exact.check(6)
        with self.assertRaises(ValueError):
            ABSENT._replace(near=True, seen=True).check(29)
        self.assertFalse(approved("signed", [supported, Return(8, 7, ABSENT, ABSENT)]))

    def test_search(self) -> None:
        """Compare both independent lookups on real proposals, d=1 through 30."""
        r = Mock(spec=Reader)
        r.base = Path(self.enterContext(TemporaryDirectory()))
        r.stack = self.enterContext(ExitStack())
        rows = (
            G + G,
            G + (1,) * 25 + G,
            (1,) * 37,
            (1, 2, 3, 1, 2, 3, 1, 2, 3, 1),
            G + (2,) * 17 + G,
            (2, 2, 2, 1, 3, 4, 2, 2, 2),
            G + (1,) * 5,
            (2, 1, 1, 2, 1, 1) * 2,
        )
        indexed(r, rows)
        h = Supplied(Prompt(rows[:-1], rows[-1]))
        t = Training(r)
        for d in range(1, 31):
            for g in (
                (1,) * 6,
                G,
                (1, 2, 3) * 2,
                *product((1, 2), repeat=6),
                (2, 2, 2, 8, 9, 10),
            ):
                proposal = g[:d] + (7,) * (d - 6) + g
                if proposal[:6] == g:
                    self.assertEqual(t.test(proposal), h.test(proposal), proposal)
        for row in rows:
            for _, span in repeats(row[:36]):
                self.assertEqual(t.test(span), h.test(span))

    def test_rollout(self) -> None:
        """When the top offer repeats G, consider the next applicable one."""
        r = Mock(spec=Reader)
        r.pilot = True
        r.inspect = Mock(side_effect=shown)
        t = Mock(spec=Training)
        t.test = Mock(return_value=ABSENT)
        other = Decision((9, 0), "short_one", 21)
        regular = Decision((8, 0), "one", 21)

        def literal(_e: Visible, k: str) -> Decision:
            return other if k == "short_one" else regular

        r.literal = Mock(side_effect=literal)

        def choose(_e: Visible, k: str, _: tuple[Words, ...]) -> Decision:
            if k in {"combined", "confirmed"}:
                return Decision(G, "confirmed", 42)
            if k == "joint":
                return Decision((5, 0), "joint", 3)
            return regular

        r.decide = Mock(side_effect=choose)
        q = Prompt((), G)
        out, log = Trials(r, t).draft(q)
        self.assertEqual(set(out), set(POLICIES))
        self.assertEqual(out["combined6"].words, G * 6)
        self.assertEqual(out["literal"].words, (*G, 9))
        self.assertEqual(out["signed"].words, (*G, 5))
        self.assertEqual(out["observed"].words, (*G, 5))
        self.assertEqual(out["copied"].words, G * 6)
        self.assertEqual(out["never"].stop, "End")
        self.assertEqual({x.offset for x in log}, {6, 12})
        self.assertEqual({x.method for x in log if x.offset == 12}, {"seen"})
        self.assertTrue(all(x.pick.rejected == 1 for x in log))
