# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]
"""Adversarial boundaries, displacements, offers and damaged decision records."""

from __future__ import annotations

import unittest
from array import array
from collections import Counter
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from ai.training.prose.free.echo.verify.audit import Case, Logs, Prompt
from ai.training.prose.free.echo.verify.offers import Offer, confirmed, history
from ai.training.prose.free.echo.verify.policy import (
    Ballot,
    Observed,
    Verdict,
    choose,
    local,
    pairs,
    search,
)
from ai.training.prose.free.echo.verify.shared import Shared, compare
from ai.training.prose.live.engine import Evidence, Literal

if TYPE_CHECKING:
    from ai.training.prose.free.echo.verify.offers import Words

G = (1, 2, 3, 4, 5, 6)
H = (6, 5, 4, 3, 2, 1)
EMPTY = Observed(0, 0, 0, 0)


class WitnessTests(unittest.TestCase):
    """Target the low and high displacement limits and interactions between sources."""

    def test_edges(self) -> None:
        """Exclude zero at one and include 31 only in the adjacent test at 30."""
        self.assertEqual(local(((7,) * 6,), (7,) * 7).permits(1), (1, 0, 0, 0, 1, 0))
        self.assertEqual(local(((7,) * 7,), (7,) * 7).permits(1), (1, 1, 1, 0, 1, 1))
        long = local((G + (9,) * 25 + G,), G + (9,) * 24 + G)
        self.assertEqual(long.permits(30), (1, 0, 0, 1, 0, 0))
        self.assertEqual(local((G, G), (*G, 9, *G)).permits(7), (1, 0, 0, 0, 0, 0))

    def test_all_shifts(self) -> None:
        """Compare the independent text reader to pairwise subtraction at all shifts."""
        questions: set[Words] = set()
        rows: list[Words] = [G, G, H, G + (8,) * 25 + G, (3,) * 6]
        for d in range(1, 31):
            a = tuple(2**31 + d + i for i in range(d))
            full = (a * 7)[: d + 6]
            questions.add(full)
            rows.append(full)
            questions.add(G + (7,) * d + G if d <= 24 else (6,) * d + (6,) * 6)
            if d > 6:
                questions.add(full[:6] + (123,) * (d - 6) + full[-6:])
            rows.extend((H + (6,) * d + G, (9,) * d))
            questions.add((9,) * (d + 6))
        with TemporaryDirectory() as tmp:
            text = Path(tmp) / "text"
            numbers = array("I", (0, 0))
            for row in rows:
                numbers.extend((*row, 0))
            text.write_bytes(numbers.tobytes())
            result = search(text, questions)
        self.assertEqual(result, {q: local(tuple(rows), q) for q in questions})

    def test_separate_halves(self) -> None:
        """Allow different sites but disallow one half from each source."""
        x, y = G[:3], G[3:]
        a = x + (9,) * 3 + x
        b = y + (9,) * 3 + y
        first = Offer("prefix", 0, G)
        fallback = Offer("short_one", 10, H)
        ballot = Ballot(
            (first, fallback), (pairs(G, G), ()), {G + G: local((a,), G + G)}
        )
        split: dict[Words, Observed] = {G + G: local((b,), G + G)}
        together: dict[Words, Observed] = {G + G: local((a, b), G + G)}
        self.assertEqual(
            choose("halves", ballot, frozenset(), split), Verdict(1, "halves", 1)
        )
        self.assertEqual(choose("halves", ballot, frozenset(), together), Verdict(0))
        self.assertEqual(
            choose("signed", ballot, frozenset(), together), Verdict(1, "signed", 1)
        )

    def test_overlaps(self) -> None:
        """Each occurrence is counted when the second six becomes complete."""
        self.assertEqual(pairs(G, (0,)), ())
        self.assertEqual(
            [(x.start, x.distance) for x in pairs((1,) * 7, (1, 0))], [(2, 1), (2, 2)]
        )
        self.assertEqual(len(pairs((1,) * 30, (1,) * 6)), 165)


class ChoiceTests(unittest.TestCase):
    """Check the unusual cases in recording a decision separately from its output."""

    def test_article(self) -> None:
        """Check the exact first generated position and a source-order tie."""
        q = (1, 2, 3, 4, 5, 6, 7, 1, 2)
        reply = q[2:8]
        self.assertEqual(history((), q, 8, 3), Offer("prefix", 0, reply))
        self.assertEqual(history((), q, 7, 3), Offer("prefix", 0, reply, "copied"))
        self.assertIsNone(history((), q, 7, 4))
        self.assertEqual(history(((1, 2, 3),), q, 7, 2), Offer("earlier", 0, (3, 0)))
        self.assertIsNone(history((), G + G, 6, 2))

    def test_confirmed(self) -> None:
        """Move X across the supplied boundary at its exact final position."""
        data = memoryview(array("I", (0, 0, 9, 4, 7, 4, 5, 6, 0)))
        literal = Literal(1, 1, 1, 4, 1, 4, 1, 0)
        record = [0] * 36
        record[:12] = [4, 1, 3, 1, 0, 2, 1, 0, 3, 1, 1, 1]
        record[12:18] = [8, 2, 5, 6, 0, 0]
        record[35] = 1
        e = Evidence((9, 8, 2, 7), {}, literal, literal, {"one": record}, ())
        self.assertEqual(
            confirmed(e, data, 2), Offer("confirmed", 4, (8, 2, 5, 6, 0), "moved")
        )
        self.assertEqual(confirmed(e, data, 3), Offer("confirmed", 4, (8, 2, 5, 6, 0)))
        record[35] = 0
        with self.assertRaisesRegex(ValueError, "confirmation"):
            confirmed(e, data, 2)

    def test_sources(self) -> None:
        """Keep the origin history separate even on reconverging word streams."""
        a = Offer("confirmed", 47, G, "moved")
        b = Offer("prefix", 0, H, "copied")
        c = Offer("short_one", 47, G)
        options = Ballot((a, b, c), ((), (), ()), {})
        seen = frozenset({47})
        self.assertEqual(choose("origin", options, seen, {}), Verdict(1, "origin", 1))
        self.assertEqual(choose("origin", options, frozenset(), {}), Verdict(0))
        self.assertEqual(
            choose("observed", options, seen, {}), Verdict(2, "moved+origin", 2)
        )
        self.assertEqual(choose("copied", options, seen, {}), Verdict(0))

    def test_decline(self) -> None:
        """Keep the original after exhausting alternatives. Reject a missing log."""
        b = Ballot(
            (Offer("prefix", 0, G), Offer("short_one", 15, G)),
            (pairs(G, G),) * 2,
            {G + G: EMPTY},
        )
        t: dict[Words, Observed] = {G + G: EMPTY}
        self.assertEqual(choose("never", b, frozenset(), t), Verdict(0, "never", 2, 1))
        self.assertEqual(choose("literal", b, frozenset(), t), Verdict(1, "literal", 1))
        record = "never\t2\t1\tprefix\t0\t1 2 3 4 5 6\t0\tprefix\t6,6" + ",0" * 12
        c = Case(25, "never", 6, b, frozenset(), b.choices[0], record)
        totals: Counter[str] = Counter()
        c.check(t, totals)
        self.assertEqual(totals["exhausted"], 1)
        with self.assertRaises(ValueError):
            c._replace(log="").check(t, totals)
        with self.assertRaises(ValueError):
            c._replace(chosen=b.choices[1]).check(t, totals)
        with self.assertRaises(ValueError):
            c._replace(log=record[:-1] + "1").check(t, totals)

    def test_fixed_ballot(self) -> None:
        """Test the need for one specific source in permitting the signed response."""
        offers = (Offer("prefix", 0, G), Offer("short_one", 25, H))
        b = Ballot(offers, (pairs(G, G), ()), {G + G: local((G + G,), G + G)})
        data = compare(b, frozenset(), {G + G: EMPTY})
        self.assertEqual(data["signed_training"]["signed_only"], 1)
        self.assertEqual(data["signed_supplied"]["vs_signed"], 0)
        self.assertEqual(data["never"]["changed"], 1)
        shared = Shared()
        for panel, k in [("move", 8), ("move", 8), ("random", 8)]:
            shared.observe(panel, k, data)
        self.assertEqual(shared.counts[("move", "first", "never")]["steps"], 1)
        self.assertEqual(shared.counts[("move", "all", "never")]["steps"], 2)
        self.assertEqual(shared.counts[("random", "first", "never")]["steps"], 1)

    def test_visibility(self) -> None:
        """Never admit unseen words by virtue of their numerical labels."""
        p = Prompt(
            ((3, 7, 5), (1, 6, 7)), 5, memoryview(bytes([0, 1, 1, 1, 1, 1, 0, 0, 1]))
        )
        self.assertEqual(p.fresh, {6: 5, 5: 8, 7: 9})
        self.assertEqual(
            p.restore(Offer("prefix", 0, p.translate((5, 6, 7)))),
            Offer("prefix", 0, (5, 6, 7)),
        )
        with self.assertRaises(KeyError):
            p.translate((8,))

    def test_stop(self) -> None:
        """A final End even at position 36 differs from cutoff and from abstention."""
        stream = Logs(StringIO(), StringIO("2\tlimit\t" + " ".join(["5"] * 35) + "\n"))
        with self.assertRaisesRegex(ValueError, "final draft"):
            stream.finish(2, (5,) * 35 + (0,))
