# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]
"""Offline checks on small invented articles, never reading evaluation data."""

from __future__ import annotations

import io
import unittest
from contextlib import redirect_stderr
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import ClassVar, override

from ai.training.prose.free.metrics import Result, measure, reference
from ai.training.prose.free.questions import Prompt
from ai.training.prose.live.local import local
from ai.training.prose.scale.write.choices import Decisions, direct, fixed, issue
from ai.training.prose.scale.write.counts import Match, Pair, Totals
from ai.training.prose.scale.write.ledger import (
    Position,
    check,
    decisions,
    manifest,
    parents,
)
from ai.training.prose.scale.write.report import growth
from ai.training.prose.scale.write.run import relabel


class Counts(unittest.TestCase):
    """Check every outcome by hand and against the shared reference."""

    def test_shapes(self) -> None:
        """The two final comparisons use the same extra articles in opposite roles."""
        self.assertEqual(parents("a4096"), ())
        self.assertEqual(parents("b4096"), ())
        self.assertEqual(parents("b512"), ("b4096",))
        self.assertEqual(parents("a2"), ("a8",))
        self.assertEqual(parents("full"), ("a2", "b2"))

    def test_positions(self) -> None:
        """Widths and fixed-width counts must be monotone."""
        a = Position(1, 0, 0, 0, 0, 0, 0, 2, 1)
        b = Position(1, 2, 3, 2, 1, 2, 0, 1, 0)
        self.assertEqual(growth(a, a), "absent")
        self.assertEqual(growth(a, b), "new_last")
        self.assertEqual(growth(b, b), "same_sites")
        self.assertEqual(growth(b, b._replace(sites=4)), "same_more")
        self.assertEqual(growth(b, b._replace(sites=1, width=3, pages=1)), "wider")
        for wrong in (a, b._replace(pages=1), b._replace(sites=2), b._replace(flags=2)):
            with self.assertRaises(ValueError):
                growth(b, wrong)

    def test_through(self) -> None:
        """End, silence, wrong lengths and repetition are distinct observations."""
        goals = [
            reference(tuple(range(1, n + 1)))
            for n in (0, 1, 5, 6, 7, 11, 12, 23, 24, 35, 36, 37)
        ]
        alternatives = [
            *goals,
            Result((), "abstain"),
            Result((1,) * 8, "abstain"),
            Result((1, 2, 3) * 12, "limit"),
            Result((1,) * 36, "limit"),
        ]
        for g, a in product(goals, alternatives):
            row = Match(g, a)
            s = Totals()
            s.note(g, row, long=True)
            m = measure(g, a, set(), ())
            self.assertEqual(
                (
                    s.next,
                    s.ended,
                    s.right_length,
                    s.exact_end,
                    s.repeat,
                    s.period,
                    s.period_at_limit,
                ),
                (
                    m["next"],
                    m["end"],
                    m["end_at_target"],
                    m["end_with_text"],
                    m["six_repeated"],
                    m["period"],
                    m["period_at_cap"],
                ),
            )
            for k in ("1", "6", "12", "24", "36"):
                for name in (
                    ("n", "correct", "through") if k != "1" else ("n", "correct")
                ):
                    self.assertEqual(getattr(s, name + k), m[name + k])
            self.assertEqual(s.correct6 + s.correct_short, s.through6)
            self.assertEqual(s.next, s.correct1 + s.correct_now)
            self.assertEqual(s.ended + s.limit + s.abstain, 1)

    def test_cluster(self) -> None:
        """A second observation in the first article does not add an article."""
        goal = reference((1,))
        a = Match(goal, goal)
        b = Match(goal, reference((2,)))
        c = Pair()
        c.note(15, b, a, "next")
        c.note(15, a, a, "next")
        c.note(70, a, b, "next")
        info = c.summary()
        self.assertEqual(info["n"], 3)
        self.assertEqual(info["articles"], 2)
        self.assertEqual(info["tied"], 0)
        self.assertEqual(info["both"], 1)
        self.assertEqual(info["different"], 2)
        self.assertEqual(info["se"], "66.666667")
        self.assertEqual(info, c.summary())
        d = Pair()
        d.note(5, a, b, "next")
        self.assertEqual(d.summary()["se"], "")

    def test_files(self) -> None:
        """Changing one byte or reporting a quiet partial answer must fail."""
        p = Path(self.enterContext(TemporaryDirectory()))
        path = p / "one.tsv"
        path.write_text("0\tEnd\t\n2\tlimit\t1 2 3 4 5 6\n", encoding="ascii")
        (p / "issued.sha256").write_text(manifest(p), encoding="ascii")
        check(p)
        rows = list(decisions(p, "one"))
        self.assertEqual(rows[0][1].through, (0,))
        self.assertEqual(rows[1][1].through, (1, 2, 3, 4, 5, 6))
        path.write_text("0\tabstain\t7\n", encoding="ascii")
        with self.assertRaises(ValueError):
            check(p)
        with self.assertRaises(ValueError):
            list(decisions(p, "one"))


class Trials(unittest.TestCase):
    """Exercise the live rules on three small documents with conflicting votes."""

    r: ClassVar[Decisions]

    @classmethod
    @override
    def setUpClass(cls) -> None:
        """Provide distinct transferred names and two competing literal widths."""
        base = Path(cls.enterClassContext(TemporaryDirectory()))
        docs = []
        for i, name in enumerate(("Orzel", "Zelin", "Kepdar")):
            p = base / str(i)
            line = (
                "Amber sits below the pillar in the hall."
                if not i
                else "Bottle sits on the shelf in the shop."
            )
            p.write_text(
                f"The station at {name} was open. In the evening {name} was closed to visitors.\n"
                + line
                + "\n"
                + "Filler filler filler filler.\n" * 450,
                encoding="utf-8",
            )
            docs.append(p)
        with redirect_stderr(io.StringIO()):
            local(docs, base)
        cls.r = cls.enterClassContext(Decisions(prepared=base))

    def test_previous_width(self) -> None:
        """The larger corpus can contain an earlier leader at a different width."""
        r = self.r
        v = issue(r, Prompt((), r.names.encode("Amber sits")))
        self.assertEqual((v.evidence.one.width, v.evidence.one.sites), (2, 1))
        f = fixed(r, v.evidence, 1)
        self.assertEqual((f.evidence.one.width, f.evidence.one.sites), (1, 3))
        for k in ("one", "one_col"):
            self.assertEqual(fixed(r, v.evidence, 0).answers[k].reply, ())
            self.assertEqual(fixed(r, v.evidence, 2).answers[k], v.answers[k])
            self.assertEqual(
                r.names.show(v.answers[k].reply), "below the pillar in the hall"
            )
            self.assertEqual(
                r.names.show(f.answers[k].reply), "on the shelf in the shop"
            )
        with self.assertRaises(ValueError):
            fixed(r, v.evidence, 3)

    def test_seen(self) -> None:
        """Earlier paragraphs and words inside this paragraph are different sources."""
        r = self.r
        earlier = r.names.encode(
            "A distant city seen through rough glass from a nearby hill on Sunday"
        )
        q = Prompt((earlier,), earlier[:6])
        v = issue(r, q)
        self.assertEqual(v.answers["text"].reply, earlier[6:12])
        for k in ("alone", "no_history", "one"):
            self.assertEqual(v.answers[k].reply, ())
        self.assertEqual(v.answers["no_confirmed"].reply, earlier[6:12])
        self.assertGreater(relabel(r, q, v)[1], 0)
        self.assertEqual(v, issue(r, q))
        q = Prompt((), earlier + earlier[:6])
        v = issue(r, q)
        self.assertEqual(v.answers["alone"].reply, earlier[6:12])
        self.assertEqual(v.answers["no_history"].reply, ())

    def test_move(self) -> None:
        """Skipping Confirmed must leave the other choices available."""
        r = self.r
        q = Prompt(
            (), r.names.encode("The station at New Keled was open. In the evening")
        )
        v = issue(r, q)
        moved = "new keled was closed to visitors"
        for name in (
            "text",
            "text_col",
            "confirmed",
            "confirmed_col",
            "no_history",
            "alone",
        ):
            self.assertEqual(r.names.show(v.answers[name].reply), moved)
        for name in ("no_confirmed", "no_confirmed_col", "one", "short_one", "history"):
            self.assertNotEqual(r.names.show(v.answers[name].reply), moved)
        self.assertGreater(relabel(r, q, v)[1], 0)

    def test_final(self) -> None:
        """A real six exactly fills this horizon, with any following End untested."""
        r = self.r
        for opening, stop in (
            ("Amber sits", "limit"),
            ("the pillar in the hall", "End"),
            ("Ryuca", "abstain"),
        ):
            v = issue(r, Prompt((), r.names.encode(opening)))
            for d in v.answers.values():
                self.assertEqual(direct(v.evidence, d).stop, stop)
