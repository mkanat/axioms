# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]
"""Exercise the independent discovery without external files."""

from __future__ import annotations

import sqlite3
import tempfile
import unittest
from contextlib import closing
from itertools import product
from pathlib import Path

from ai.training.simple.mobility.check.observe import Index, line, observe, unique
from ai.training.simple.mobility.check.replay import (
    Stage,
    claims,
    encode,
    placements,
    run,
    verify,
)

type Rows = list[tuple[str, str]]


def chain() -> Rows:
    """Establish a three-step path with disjoint teachers at each step."""
    return [
        ("a port near", "a harbor near"),
        ("the major port today", "the large harbor today"),
        ("a major project at", "a large plan at"),
        ("their port on", "their harbor on"),
        ("was major port today", "was large harbor today"),
        ("a major project in", "a large plan in"),
        ("my port in", "my harbor in"),
        ("our major port today", "our large harbor today"),
        ("a major project from", "a large plan from"),
    ]


class ReplayTest(unittest.TestCase):
    """Check cumulative and intervened lessons on tiny paired rows."""

    def replay(self, rows: Rows) -> sqlite3.Connection:
        """Build independent facts without the publisher."""
        db = sqlite3.connect(":memory:")
        self.addCleanup(db.close)
        run(db, lambda: rows)
        return db

    def test_chain(self) -> None:
        """Isolate the third round from a first-round multiword match."""
        with closing(sqlite3.connect(":memory:")) as db:
            stages = run(db, chain)
            self.assertEqual(
                stages,
                [Stage(1, 9, 9, 3, 0), Stage(2, 9, 3, 1, 3), Stage(3, 9, 3, 1, 4)],
            )
            self.assertEqual(
                list(claims(db)),
                [
                    ("major", "large", 2, 3),
                    ("major port", "large harbor", 1, 3),
                    ("major project", "large plan", 1, 3),
                    ("port", "harbor", 1, 3),
                    ("project", "plan", 3, 3),
                ],
            )
            self.assertIn(("project", "plan", 8, 2, 2, 3), list(placements(db)))

    def test_ancestors(self) -> None:
        """A disjoint immediate teacher can still leak through a shared ancestor."""
        # Move every project into the class that supplied every port.
        revised = chain()
        for i in (2, 5, 8):
            revised.extend((revised[i], ("", ""), ("", "")))
            revised[i] = ("", "")
        result = list(claims(self.replay(revised)))
        self.assertIn(("major", "large", 2, 3), result)
        self.assertFalse(any(x == "project" for x, *_ in result))

    def test_cross_class_origins(self) -> None:
        """Two observations can jointly teach without either class qualifying alone."""
        rows = chain()
        rows[0] = ("", "")
        rows[2] = ("your port in", "your harbor in")
        rows[3] = ("", "")
        result = list(claims(self.replay(rows)))
        self.assertIn(("major", "large", 2, 3), result)
        self.assertNotIn(("port", "harbor", 1, 3), result)

    def test_later_evidence(self) -> None:
        """Save the original support even if other articles supply more later."""
        rows = [
            *chain(),
            ("our major road", "our large road"),
            ("one major park", "one large park"),
            ("a major city", "a large city"),
        ]
        db = self.replay(rows)
        self.assertIn(("major", "large", 1, 3), list(claims(db)))
        where = [r[-1] for r in placements(db) if r[:2] == ("major", "large")]
        self.assertCountEqual(where, [1, 1, 1, 2, 2, 2])

    def test_both_frames(self) -> None:
        """Variation on the ordinary side alone is insufficient."""
        rows = [
            ("a port in", "a harbor in"),
            ("the major port .", "the large harbor ."),
            ("a dock in", "a harbor in"),
            ("our port on", "our harbor on"),
            ("the major dock .", "the large harbor ."),
            ("my dock near", "my harbor near"),
            ("", ""),
            ("the major dock today", "the large harbor today"),
        ]
        db = self.replay(rows)
        n = db.execute(
            "SELECT count(*) FROM evidence WHERE x='major' AND y='large'"
        ).fetchone()
        self.assertEqual(n, (3,))
        self.assertFalse(any(x == "major" for x, *_ in claims(db)))

    def test_ledger(self) -> None:
        """Enforce unique physical keys, witness rounds and sorted release order."""
        db = self.replay(chain())
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            exchange = root / "exchanges.tsv"
            files = root / "witnesses.tsv"
            lines = list(map(encode, claims(db)))
            witnesses = list(map(encode, placements(db)))
            exchange.write_text("".join(lines), encoding="utf-8")
            files.write_text("".join(reversed(witnesses)), encoding="utf-8")
            verify(db, root)
            other = self.replay(chain())
            files.write_text("".join(witnesses[:-1]), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Missing witness"):
                verify(other, root)
            exchange.write_text("".join(reversed(lines)), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Different proposal"):
                verify(self.replay(chain()), root)


class PlacementTest(unittest.TestCase):
    """Exercise lexical, positional and overlap checks before aggregation."""

    def test_unique(self) -> None:
        """Count complete phrases, including repetitions across overlapping intervals."""
        store = unique(line("BaY bay BAY new york rise"), line("NEW land york"))
        self.assertEqual(store[("bay", "bay")], 0)
        self.assertEqual(store[("bay", "bay", "bay")], 1)
        self.assertEqual(store[("new",)], 0)
        self.assertNotEqual(store[("new", "york")], 0)

    def test_marker(self) -> None:
        """Casefold precedes alphabetic checking, and Start and End are real edges."""
        result = list(
            observe(line("STRAẞE . 2 was red"), line("TrAck . 3 was green"), 2, 1, None)
        )
        self.assertIn(
            ("strasse", "track", 2, 0, 0, "START .", "START .", 1, 240), result
        )
        self.assertIn(("red", "green", 2, 4, 4, "was END", "was END", 1, 240), result)
        self.assertFalse(any(r[0] == "2" for r in result))
        self.assertEqual(list(observe(line("a"), line(""), 0, 1, None)), [])

    def test_one_literal(self) -> None:
        """A learned pair on each side cannot supply the missing literal origin."""
        index = Index.build({("port",): {("harbor",): 1 << 6}})
        result = list(
            observe(line("port major port"), line("harbor large harbor"), 0, 2, index)
        )
        self.assertFalse(any(r[:2] == ("major", "large") for r in result))
        result = list(
            observe(
                line("port the major port"),
                line("harbor the large harbor"),
                0,
                2,
                index,
            )
        )
        self.assertIn(
            ("major", "large", 0, 2, 2, "the port", "the harbor", 2, 128), result
        )

    def test_cross_overlap(self) -> None:
        """A word of X cannot also belong to the Simple teacher phrase."""
        index = Index.build({("port",): {("harbor",): 1 << 6}})
        result = list(
            observe(
                line("the major harbor port"),
                line("the large place harbor"),
                0,
                2,
                index,
            )
        )
        self.assertFalse(any(r[:2] == ("major harbor", "large place") for r in result))
        both = list(
            observe(
                line("the major new port"), line("the large new harbor"), 0, 1, None
            )
        )
        self.assertFalse(
            any(r[:2] == ("major new port", "large new harbor") for r in both)
        )

    def test_all_teachers(self) -> None:
        """Preserve both disjoint paths, even when one interval can start either way."""
        index = Index.build(
            {
                ("port",): {("harbor",): (1 << 6) | (1 << 2)},
                ("port", "city"): {("harbor", "town"): (1 << 6) | (1 << 4)},
            }
        )
        result = list(
            observe(
                line("the major port city"), line("the large harbor town"), 0, 2, index
            )
        )
        selected = [r[-1] for r in result if r[:2] == ("major", "large")]
        self.assertEqual(selected, [(1 << 7) | (1 << 3) | (1 << 5)])

    def test_unequal(self) -> None:
        """Shift both edges of an interval by different amounts."""
        index = Index.build({("north", "pier"): {("harbor",): 1 << 6}})
        result = list(
            observe(
                line("north pier cool in"), line("harbor very good in"), 0, 2, index
            )
        )
        self.assertIn(
            ("cool", "very good", 0, 2, 1, "pier in", "harbor in", 2, 128), result
        )

    def test_every_width(self) -> None:
        """Move either edge independently over every combination of widths."""
        for a, b, c, d in product(range(1, 4), repeat=4):
            x, y = ("ice", "cold", "water")[:a], ("snow", "fed", "streams")[:b]
            u, v = ("far", "from", "summer")[:c], ("near", "the", "sea")[:d]
            index = Index.build({u: {v: 1 << 6}})
            for i, j, p, q in ((x + u, y + v, 0, 0), (u + x, v + y, c, d)):
                result = list(
                    observe(line(" ".join(i)), line(" ".join(j)), 0, 2, index)
                )
                self.assertIn(
                    (" ".join(x), " ".join(y), 0, p, q), [r[:5] for r in result]
                )
