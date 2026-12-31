# ruff: file-ignore[pytest-unittest-assertion,pytest-unittest-raises-assertion]
"""Test tie order, exposure counts, width checks and page-level pairing."""

from __future__ import annotations

import tempfile
import unittest
from contextlib import redirect_stdout
from io import StringIO
from itertools import product
from pathlib import Path

from ai.training.completion.index import build
from ai.training.recurrence.single.checks import (
    boundary,
    effects,
    events,
    evidence,
    issued,
    literal,
    verify,
)


def fixture() -> evidence.Turn:
    """Give the two donor sites different returns, both distinct from One."""
    page = evidence.Page(
        3, 152, clear=True, tokens=(8, 9, 1, 2, 3, 4, 5, 1, 8, 9, 6, 7, 2)
    )
    site = evidence.Donor.recover(
        (0, 6, 1, 1), (10, 1, 2, 3, 4, 5, 1, 10, 6, 7, 2, 0), (8, 9)
    )
    other = evidence.Donor.recover(
        (1, 6, 1, 3), (10, 1, 2, 3, 4, 5, 1, 6, 7, 10, 2, 0), (8, 9)
    )
    one = (4, 4, 3, 2, 1, 2)
    d = evidence.Aligned(
        (8, 9),
        5,
        exact=True,
        site=site,
        literal=other,
        reverse=one,
        votes=2,
        tied=False,
        present=True,
        literal_tied=False,
    )
    return evidence.Turn(
        page,
        7,
        5,
        2,
        tied=False,
        prior=False,
        new=True,
        one=one,
        aligned=d,
        truth=page.tokens[7:],
    )


class Ballots(unittest.TestCase):
    """Compare grouped occurrence searches with independent enumeration."""

    def test_origin(self) -> None:
        """Verify all matches, including repeated short paragraphs and rare triples."""
        with tempfile.TemporaryDirectory() as td:
            folder = Path(td)
            f = folder / "training"
            f.write_text(
                "a b a b a b c\na b c\nb a b\nc a a\na b c\nb c a b c\na b c a b c\n",
                encoding="ascii",
            )
            with redirect_stdout(StringIO()):
                build(f, folder / "index")
            study = literal.Search(folder / "index")
            text = tuple(study.text)
            for width in (3, 4, 5, 6):
                for s in product((1, 2, 3), repeat=width):
                    found = [
                        i + width - 1
                        for i in range(len(text))
                        if text[i : i + width] == s
                    ]
                    self.assertEqual(list(study.occurrences(s)), found)

    def test_reverse(self) -> None:
        """Allow a tie when both extremal sites favor the same reply."""
        line = (0, 0, 1, 2, 3, 8, 0, 1, 2, 3, 9, 0, 1, 2, 3, 9, 0, 1, 2, 3, 8, 0)
        self.assertEqual(
            literal.count(line, iter((4, 9, 14, 19)), 3, set()), (4, 2, 4, 19, True)
        )
        self.assertEqual(
            literal.count(line, iter((4, 9)), 3, set()), (2, 1, 4, 9, True)
        )

    def test_full_exposure(self) -> None:
        """Find a six across different vocabularies without crossing paragraph edges."""
        with tempfile.TemporaryDirectory() as td:
            folder = Path(td)
            f = folder / "training"
            f.write_text("c b a b c a b c\nc b a b c\na\n", encoding="ascii")
            with redirect_stdout(StringIO()):
                build(f, folder / "index")
            words = ["", "b", "c", "d", "a"]
            z = (4, 1, 2, 4, 1, 2)
            absent = (2, 1, 4, 1, 2, 2)
            spanning = (1, 2, 2, 1, 4, 1)
            queries: set[tuple[int, ...]] = {z, absent, spanning, (3, 1, 2, 4, 1, 2)}
            self.assertEqual(issued.locate(folder / "index", words, queries), {z: 4})

    def test_prediction_counts(self) -> None:
        """Count an issued six even when the author stops at an earlier position."""
        words = (1, 2, 3, 1, 2, 3)
        c = issued.Case(1, clear=True, truth=(0,), move=words, after=(0,))
        cases = [c, c._replace(row=2, truth=words, after=words)]
        rows = StringIO()
        with redirect_stdout(rows):
            issued.report(cases, {words})
        self.assertIn("all move 2 1 1 1 1 1", rows.getvalue())
        self.assertIn("same after 1 1 1 1 1 1", rows.getvalue())
        self.assertIn("alone move 1 1 0 0 0 0", rows.getvalue())

    def test_dense_triples(self) -> None:
        """Even four frequent triples need all six positions in one row."""
        with tempfile.TemporaryDirectory() as td:
            folder = Path(td)
            f = folder / "training"
            f.write_text(
                "a a b b a b\n" * 40 + "b a b a b b\n" * 40 + "a b a b a b\n" * 40,
                encoding="ascii",
            )
            with redirect_stdout(StringIO()):
                build(f, folder / "index")
            alphabet = ["", "a", "b"]
            queries: set[tuple[int, ...]] = set(product((1, 2), repeat=6))
            matches = issued.locate(folder / "index", alphabet, queries)
            self.assertEqual(
                matches,
                {
                    (1, 1, 2, 2, 1, 2): 2,
                    (2, 1, 2, 1, 2, 2): 282,
                    (1, 2, 1, 2, 1, 2): 562,
                },
            )

    def test_longer(self) -> None:
        """Refuse to skip a longer visible suffix or count duplicate sites."""
        with self.assertRaisesRegex(ValueError, "longer matching"):
            literal.count((0, 0, 6, 1, 2, 3, 0), iter((5,)), 3, {6})
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            literal.count((0, 0, 6, 1, 2, 3, 0), iter((5, 5)), 3, {8})

    def test_disjoint(self) -> None:
        """Cap the two matching lengths by the shorter side."""
        a = (1, 2, 2, 4, 5)
        self.assertEqual(evidence.matching(a, a), 5)
        self.assertEqual(evidence.matching(a, (1, 2, 2, 2, 4, 5)), 5)
        self.assertEqual(evidence.matching(a, (1, 8, 9, 2, 4, 5)), 4)
        self.assertEqual(evidence.matching(a, (8, 1, 2, 4)), 0)

    def test_shift(self) -> None:
        """Keep all trailing positions after changing width."""
        turn = fixture()
        d = turn.aligned
        if not d:
            self.fail("Missing origin")
        self.assertEqual(d.site.plain, (1, 10, 6, 7, 2, 0))
        self.assertEqual(d.site.changed, turn.truth)
        self.assertEqual(effects.shift(d), "different")
        self.assertEqual(d.literal.changed, (1, 6, 7, 8, 9, 2))
        z = evidence.Donor.recover(
            (0, 2, 2, 5), (8, 4, 3, 3, 3, 3, 3, 8, 4, 0), (6, 7, 9)
        )
        self.assertEqual(z.changed, (3, 3, 3, 3, 3, 6))
        with self.assertRaisesRegex(ValueError, "Changed return"):
            evidence.Donor.recover((0, 2, 2, 5), (8, 4, 3, 3, 3, 3, 3, 8, 0), (6, 7, 9))


class Scoring(unittest.TestCase):
    """Check distinct meanings of completion and page replication."""

    def test_ends(self) -> None:
        """Count silence as a miss even with no real positions available."""
        pair = verify.Pair()
        t = fixture()
        pair.add(t._replace(truth=(0,), one=()), (0,))
        pair.add(t._replace(truth=(1, 2, 0), one=(1, 2, 0)), (1, 2, 3, 0))
        self.assertEqual(pair.a, [1, 1, 0, 0, 1])
        self.assertEqual(pair.b, [2, 1, 0, 0, 1])
        self.assertEqual(
            (pair.pages, pair.n, pair.two, pair.three, pair.six), (1, 2, 1, 0, 0)
        )
        self.assertEqual((pair.d1, pair.w1, pair.l1, pair.d6), (1, 1, 0, 0))

    def test_page(self) -> None:
        """Count changed answers independently and cancel gains on the same page."""
        t = fixture()
        pair = verify.Pair()
        pair.add(t, t.truth)
        pair.add(t._replace(one=t.truth), t.one)
        self.assertEqual(pair.totals()[-5:], (2, 1, 1, 0, 0))
        pair.add(t._replace(page=t.page._replace(number=4)), t.truth)
        self.assertEqual(pair.totals()[-5:], (3, 2, 1, 1, 0))

    def test_first(self) -> None:
        """Mark the first switch before screening for a long reference."""
        t = fixture()
        d = t.aligned
        if not d:
            self.fail("Invalid fixture")
        seen = effects.First()
        choice = d._replace(site=d.site._replace(delay=6))
        self.assertEqual(list(seen.take(t, choice)), ["first.eligible"])
        labels = list(seen.take(t._replace(truth=(1, 0)), d))
        self.assertIn("first.switch", labels)
        self.assertIn("first.event", labels)
        self.assertEqual(
            list(
                seen.take(t._replace(cut=8), d._replace(site=d.site._replace(delay=0)))
            ),
            [],
        )
        self.assertEqual(list(seen.take(t._replace(cut=9), d)), ["first.event"])

    def test_width(self) -> None:
        """Require strict width superiority unless the vote returns X."""
        t = fixture()
        d = t.aligned
        if not d:
            self.fail("Invalid fixture")
        self.assertTrue(verify.switch(t, d))
        literal_only = d._replace(site=d.site._replace(delay=6))
        self.assertFalse(verify.switch(t, literal_only))
        self.assertTrue(verify.switch(t._replace(width=4), literal_only))

    def test_events(self) -> None:
        """Treat two widths at one return site as distinct proposals."""
        t = fixture()
        d = t.aligned
        if not d:
            self.fail("Invalid fixture")
        data = events.Counts()
        data.add(t, d)
        data.add(
            t._replace(cut=8, truth=(3, 4, 5, 6, 7, 8)),
            d._replace(site=d.site._replace(delay=0)),
        )
        data.add(t._replace(cut=6), d._replace(site=d.site._replace(delay=2), x=(8,)))
        self.assertEqual(data.totals(), (3, 2, 1, 1, 2, 2, 1, 1, 1, 0, 0, 0, 0))

    def test_boundary(self) -> None:
        """Give the simpler rule an equal-width case and the primary rule a return."""
        t = fixture()
        d = t.aligned
        if not d:
            self.fail("Invalid fixture")
        pair = boundary.Difference()
        pair.add(t._replace(width=7), d)
        self.assertEqual(pair.totals(), (1, 1, 1, 0, 1, 0, 1, 1, 0, 1, 1))
        pair.add(t, d._replace(site=d.site._replace(delay=6)))
        self.assertEqual(pair.totals(), (2, 2, 1, 1, 1, 1, 1, 0, 0, 0, 0))
