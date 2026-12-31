# ruff: file-ignore[pytest-unittest-assertion,pytest-unittest-raises-assertion]
"""Exercise donor overlap, position reversal, width matching and page exclusion."""

from __future__ import annotations

import unittest
from pathlib import Path
from struct import Struct
from tempfile import TemporaryDirectory
from unittest.mock import patch

from ai.training.revisions.meaning.assign import SAMPLE
from ai.training.revisions.meaning.contexts import Gather, Panel, Site, Task, proposals
from ai.training.revisions.meaning.positions import ROW
from ai.training.revisions.meaning.review_transfer import review
from ai.training.revisions.meaning.transfer import (
    Choice,
    History,
    Partner,
    predict,
    prefer,
)

NAMES = ["", "stone", "river", "pearl", "canal", "prior to", "before", "prior"]
FIRST = Partner(1, 3, 4, 3, 5, 2, 0)
SECOND = Partner(2, 4, 3, 4, 6, 2, 2)
A = Site(11, 23, 2, 1, "past", "the", "to", "go")
B = Site(13, 26, 2, 2, "down", "the", "to", "eat")


def simulate(folder: Path, extra: int = 0) -> None:
    """Contaminate the first 16 donor pages with their own source and the wrong pattern."""
    (folder / "partners").write_text(
        "".join(f"arcs {' '.join(map(str, p))}\n" for p in (FIRST, SECOND)),
        encoding="ascii",
    )
    (folder / "edits").write_bytes(ROW.pack(5, 1, 3, 20, 21, 22, 23, 1, 0))
    offset = Struct("<II")
    with (
        (folder / "samples").open("wb") as out,
        (folder / "ranges").open("wb") as ranges,
    ):
        ranges.write(offset.pack(0, 0))
        for term in range(1, 5):
            ranges.write(offset.pack((term - 1) * 64, 64))
            for n in range(64):
                page = term * 100 + n
                left, right = 40, 41
                if term in {3, 4}:
                    alt = term == 4
                    if n < 16 + extra:
                        page -= 200
                        alt = not alt
                    left, right = (12, 13) if alt else (10, 11)
                out.write(SAMPLE.pack(page, left, 2, 3, right))
        ranges.write(offset.pack(256, 0))


class TransferTests(unittest.TestCase):
    """Exercise crossed assignments and the required independence restrictions."""

    def test_choose(self) -> None:
        """A repeated unique leader can disagree with the signed and exposure controls."""
        best = Choice(3, 5, 1, 99, 0)
        rival = Choice(4, 1, 4, 64, 0)
        self.assertEqual(prefer(1, [rival, best]), FIRST)
        self.assertIsNone(prefer(1, [rival]))
        self.assertIsNone(prefer(1, [best, rival._replace(support=5)]))

    def test_contamination(self) -> None:
        """Swapping candidates or contexts must exactly reverse every nonzero claim."""
        with TemporaryDirectory() as td:
            folder = Path(td)
            simulate(folder)
            history = History(folder)
            a, b = (10, 11), (12, 13)
            self.assertTrue(history.fresh(1, a, b))
            self.assertTrue(history.entirely_new(1, a, b))
            self.assertFalse(history.entirely_new(1, (10, 21), b))
            self.assertFalse(history.entirely_new(1, (10, 40), b))
            self.assertTrue(history.fresh(1, (10, 40), b))
            self.assertFalse(history.fresh(1, b, (20, 11)))
            self.assertFalse(history.fresh(1, (40, 13), b))
            votes = history.answer("arcs", 1, 2, a, b)
            self.assertEqual(votes["transfer"], 4)
            self.assertEqual(votes["both_transfer"], 4)
            self.assertEqual(votes["local_then_transfer"], 4)
            unilateral = history.answer("arcs", 1, 2, a, (76, 92))
            self.assertEqual(unilateral["transfer"], 2)
            self.assertEqual(unilateral["both_transfer"], 0)
            # Crossed donors retain visits to the other source so both frames fit.
            self.assertEqual(votes["ordinary"], 0)
            self.assertEqual(votes["own"], 0)
            self.assertEqual(votes["mirror"], 0)
            self.assertEqual(votes["same_row"], 2)
            for reply in (
                history.answer("arcs", 1, 2, b, a),
                history.answer("arcs", 2, 1, a, b),
            ):
                self.assertEqual(reply, {k: -v for k, v in votes.items()})

    def test_too_few_visits(self) -> None:
        """An extra shared page must invalidate a donor sample of less than 48."""
        with TemporaryDirectory() as td:
            folder = Path(td)
            simulate(folder, 1)
            with self.assertRaisesRegex(ValueError, "Lost independent"):
                History(folder).get(3, 1)

    def test_report(self) -> None:
        """Verify the orientation against the original sites and permit an empty panel."""
        with TemporaryDirectory() as td:
            folder = Path(td)
            simulate(folder)
            (folder / "centers").write_text("\n".join(NAMES) + "\n", encoding="ascii")
            forms = [str(i) for i in range(10)] + ["past", "go", "down", "eat"]
            (folder / "forms").write_text("\n".join(forms) + "\n", encoding="ascii")
            query, key = folder / "contexts", folder / "contexts.key"
            articles = [
                (11, 23, "past the stone to go"),
                (13, 26, "down the river to eat"),
            ]
            with patch(
                "ai.training.revisions.meaning.review_transfer.ordinary",
                return_value=articles,
            ):
                query.touch()
                key.touch()
                predict(folder, folder)
                self.assertEqual(len(review("pilot", folder, folder).splitlines()), 1)
                flip = Task(A, B, 3, 4).code("placement")[0] % 2
                order = "12 13 10 11" if flip else "10 11 12 13"
                query.write_text(f"arcs 1 2 {order}\n", encoding="ascii")
                key.write_text(f"fresh 11 23 2 13 26 2 {flip}\n", encoding="ascii")
                predict(folder, folder)
                result = review("pilot", folder, folder)
                self.assertIn("arcs fresh all transfer 1 2 2 1 0 0 100.0000", result)
                self.assertIn("arcs fresh all own 1 2 2 0 1 0 50.0000", result)

    def test_positions(self) -> None:
        """Allow two asymmetric term widths at the same starting point."""
        data = Gather({5, 7}, NAMES)
        visits = list(data.positions(2, 9, "this was prior to the change"))
        self.assertEqual([s.x for s in visits], [7, 5])
        self.assertEqual((visits[1].r1, visits[1].r2), ("the", "change"))

    def test_pairing(self) -> None:
        """Require distinct pages and spelling, both changing outer positions and equal near words."""
        group = {1: FIRST, 2: SECOND}
        self.assertEqual(len(proposals([A, B], group, NAMES)), 1)
        for other in (
            B._replace(page=A.page),
            B._replace(l1="a"),
            B._replace(x=A.x),
            B._replace(r2=A.r2),
            B._replace(l2=NAMES[3]),
        ):
            self.assertEqual(proposals([A, other], group, NAMES), [])
        first = Task(A, B, 3, 4)
        second = Task(A._replace(page=42), B._replace(page=51), 3, 4)
        unique = Panel(unique=True)
        self.assertTrue(unique.admit(first))
        self.assertFalse(unique.admit(second))
        full = Panel(unique=False)
        self.assertTrue(full.admit(first))
        self.assertFalse(full.admit(first))
        self.assertTrue(full.admit(second))
