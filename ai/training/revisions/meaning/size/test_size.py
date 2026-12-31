# ruff: file-ignore[pytest-unittest-assertion,pytest-unittest-raises-assertion]
"""Check page sampling, candidate restrictions and signs for the scale rehearsal."""

from __future__ import annotations

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.revisions.meaning.positions import DISTINCT, MANY, ROW
from ai.training.revisions.meaning.size.check_reveal import check
from ai.training.revisions.meaning.size.reveal import ALL, NONE, mask
from ai.training.revisions.meaning.size.run import (
    HEADER,
    Inventory,
    Record,
    Sample,
    bucket,
    key,
    projection,
    samples,
)
from ai.training.revisions.meaning.size.score import (
    Counts,
    Output,
    Target,
    conditions,
    output,
    validate,
)
from ai.training.revisions.meaning.size.trace import (
    Request,
    Support,
    Tally,
    Witness,
    groups,
    support,
)


class Draw(unittest.TestCase):
    """The restricted and expanded inventories can differ only in their evidence."""

    def test_draws(self) -> None:
        """The largest three samples partition articles, smaller ones are nested."""
        groups: dict[int, set[int]] = {}
        for sample in samples():
            seen = set(sample.buckets)
            self.assertLess(groups.get(sample.group, set()), seen)
            groups[sample.group] = seen
        self.assertEqual(set.union(*groups.values()), set(range(300)))
        self.assertEqual(sum(map(len, groups.values())), 300)

    def test_hold_pairs_constant(self) -> None:
        """A second page contributes reverse evidence and one ineligible partner."""
        draw = Sample(1, 30)
        source = next(i for i in range(1, 1000) if bucket(i) in draw.buckets)
        other = next(i for i in range(1, 1000) if bucket(i) not in draw.buckets)
        data = [
            ROW.pack(source, 12, 7, 2, 4, 5, 6, 0, 23),
            ROW.pack(source, 9, 12, 7, 1, 2, 7, 0, 34),
            ROW.pack(other, 7, 12, 2, 4, 5, 10, 0, 40),
            ROW.pack(other, 12, 8, 2, 4, 7, 5, 0, 54),
        ]
        with TemporaryDirectory() as directory:
            folder = Path(directory)
            small = folder / "small"
            larger = folder / "larger"
            (folder / "edits").write_bytes(b"".join(data))
            bank = Inventory(folder)
            with bank.rows:
                self.assertEqual(
                    bank.write(draw, small, larger), (Record(1, 2, 2), Record(2, 3, 2))
                )
            self.assertEqual(small.read_bytes(), b"".join(data[:2]))
            self.assertEqual(larger.read_bytes(), b"".join(data[:3]))
        self.assertEqual(key(12, 7), key(7, 12))
        self.assertNotEqual(key(12, 7), key(12, 8))

    def test_reject_partial_coverage(self) -> None:
        """An individual method cannot abstain when the others name alternatives."""
        with TemporaryDirectory() as directory:
            path = Path(directory) / "scores"
            path.write_text(
                " ".join(HEADER) + "\n12 0 0 2 7 0 7 7 8 8\n",
                encoding="ascii",
            )
            with self.assertRaisesRegex(ValueError, "Unequal direct coverage"):
                list(projection(path))

    def test_reveal(self) -> None:
        """The hidden rows retain both endpoints, labels and original addresses."""
        draw = Sample(1, 30)
        x = next(i for i in range(1, 1000) if bucket(i) in draw.buckets)
        y = next(i for i in range(1, 1000) if bucket(i) not in draw.buckets)
        a = ROW.pack(x, 7, 8, 1, 2, 3, 4, 65, 11)
        b = ROW.pack(y, 8, 7, 4, 3, 2, 1, 65, 31)
        u = ROW.pack(x, 7, 8, 0, 0, 0, 0, 65, 11)
        v = ROW.pack(y, 8, 7, 0, 0, 0, 0, 65, 31)
        with TemporaryDirectory() as directory:
            folder = Path(directory)
            path = folder / "masked"
            (folder / "edits").write_bytes(a + b)
            bank = Inventory(folder)
            with bank.rows:
                self.assertEqual(mask(bank, NONE, path), 0)
                self.assertEqual(path.read_bytes(), u + v)
                self.assertEqual(mask(bank, draw, path), 1)
                self.assertEqual(path.read_bytes(), a + v)
                self.assertEqual(mask(bank, ALL, path), 2)
                self.assertEqual(path.read_bytes(), a + b)
            self.assertEqual((folder / "edits").read_bytes(), a + b)

    def test_reject_unseen_partner(self) -> None:
        """Fail even if every answer gives the same invented candidate."""
        with TemporaryDirectory() as directory:
            path = Path(directory) / "scores"
            path.write_text(
                " ".join(HEADER) + "\n12 0 0 1 8 8 8 8 8 8\n",
                encoding="ascii",
            )
            with self.assertRaisesRegex(ValueError, "candidate mismatch"):
                output(path, {key(12, 7)})


class Paired(unittest.TestCase):
    """Check equal prompts, method orientation and unavailable targets."""

    target = Target(5, "left behind", 10, 11, DISTINCT | MANY)
    early = Output(10, 0, 0, 2, (11, 12, 11, 12, 11, 12))
    later = Output(10, 0, 0, 2, (12, 11, 11, 12, 11, 12))
    full = Output(10, 0, 1, 3, (11, 11, 11, 13, 11, 11))

    def test_stable_slices(self) -> None:
        """A fresh sample must have no matching immediate example even at full scale."""
        validate(self.target, self.early, self.later, self.full)
        self.assertCountEqual(
            conditions(self.target, self.early, self.full, known=True),
            ("all", "strict", "collection", "competing", "reachable"),
        )
        self.assertCountEqual(
            conditions(self.target, self.early, self.later, known=False),
            ("all", "strict", "collection", "competing", "constant_pool", "fresh"),
        )

    def test_monotone(self) -> None:
        """Growing inventories cannot lose candidates, positions or already-held prompts."""
        for more, full, error in (
            (self.full, self.full, "Constrained choices"),
            (self.later, self.full._replace(offered=1), "Constrained choices"),
            (self.later._replace(same=1), self.full, "Lost exterior"),
            (self.later, self.early, "identical decisions"),
        ):
            with (
                self.subTest(more=more, full=full),
                self.assertRaisesRegex(ValueError, error),
            ):
                validate(self.target, self.early, more, full)

    def test_gain_or_loss(self) -> None:
        """A step gain for position may coexist with a loss for the page count."""
        counts = Counts()
        counts.add(self.target, self.later, self.early, available=True)
        self.assertEqual(counts.row(), "1 1 1 1 0 1 1 0 1 0 1 0 1 0 1 0 0 1 1 0")
        counts.add(self.target, self.early, self.later, available=True)
        self.assertEqual(counts.row(), "2 2 2 2 1 1 2 0 2 0 1 1 0 0 0 0 1 1 1 1")

    def test_unavailable(self) -> None:
        """No proposal and no target in the inventory is an unanswered miss."""
        missing = Output(10, 0, 0, 0, (0, 0, 0, 0, 0, 0))
        counts = Counts()
        counts.add(self.target._replace(y=0), missing, missing, available=False)
        self.assertEqual(counts.row().split(), ["1"] + ["0"] * 19)

    def test_visibility_invariants(self) -> None:
        """Exposure changes are allowed to influence the positioned rules alone."""
        hidden = self.early._replace(answers=(11,) * 6)
        check(self.target, hidden, hidden, self.early, hidden=True)
        check(self.target, hidden, self.early, self.early, hidden=False)
        with self.assertRaisesRegex(ValueError, "Page-only"):
            check(self.target, hidden, self.later, self.early, hidden=False)
        with self.assertRaisesRegex(ValueError, "Hidden positions"):
            check(self.target, hidden, self.early, self.early, hidden=True)
        with self.assertRaisesRegex(ValueError, "lost existing evidence"):
            check(
                self.target,
                hidden._replace(adjacent=1),
                self.early,
                self.early,
                hidden=False,
            )

    def test_trace_support(self) -> None:
        """Keep article counts at the winning number of simultaneous matches."""
        witnesses = [
            Witness(1, 4, 1, 9, 9, 9),
            Witness(1, 7, 1, 2, 9, 9),
            Witness(1, 7, 9, 9, 3, 4),
            Witness(1, 4, 1, 9, 3, 9),
            Witness(1, 5, 9, 2, 9, 9),
        ]
        self.assertEqual(support((1, 2, 3, 4), witnesses), Support(2, 2))
        self.assertEqual(support((0, 0, 0, 0), witnesses), Support(0, 3))
        self.assertEqual(support((1, 2, 3, 4), []), Support(0, 0))
        self.assertIn(
            ("comparison", "equal"), set(groups(Support(2, 2), Support(2, 1)))
        )
        self.assertIn(("visible", "unseen"), set(groups(Support(1, 1), Support(0, 0))))
        for result in (Support(0, 9), Support(2, 1), Support(1, 9), Support(3, 0)):
            with self.assertRaisesRegex(ValueError, "Missing winning"):
                list(groups(result, Support(2, 1)))

    def test_trace_signs(self) -> None:
        """Neither answer correct is a separate outcome and cannot reverse a page."""
        tally = Tally()
        request = Request(3, 12, 11, (1, 2, 3, 4), key(10, 12), key(10, 11))
        tally.add(request, self.target)
        tally.add(request, self.target._replace(y=12, page=6))
        tally.add(request, self.target._replace(y=0))
        self.assertEqual(tally.values(), [3, 1, 1, 1, 1, 1, 0, 0])
