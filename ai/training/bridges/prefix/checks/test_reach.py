"""Test complete continuations, missed endings and the three donor branches."""

# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]  # Standard library tests.

from __future__ import annotations

import tempfile
import unittest
from collections import Counter
from pathlib import Path

from ai.training.bridges.prefix.checks.reach import END, Case, Scan, decode

EXAMPLE = Case(
    "blue",
    "fox",
    ("cat", "dog", "lynx"),
    (2, 1, 0),
    ("walks", "home", END),
    {
        "earlier": ("sleeps", END),
        "swap0": ("walks", "home", END),
        "swap2": ("sleeps", END),
        "swapall": ("walks", "away", END),
    },
)


def scan(q: Case) -> Scan:
    """Keep one duplicate in a book, another across two books."""
    ledger = Scan()
    ledger.ask(q)
    ledger.observe(0, ["blue", "cat", "walks", "home"])
    ledger.observe(0, ["blue", "cat", "runs"])
    ledger.observe(0, ["blue", "dog", "walks", "away"])
    ledger.observe(0, ["fox", "sleeps"])
    ledger.observe(1, ["fox", "sleeps"])
    ledger.observe(1, ["blue", "bird", "sings"])
    return ledger


class Reach(unittest.TestCase):
    """Exercise the positional ceilings without reading the large corpus."""

    def test_transfer(self) -> None:
        """An available donor can supply a whole ending never following x."""
        data = scan(EXAMPLE)
        counts: Counter[str] = Counter()
        data.verify(EXAMPLE, counts)
        self.assertEqual(counts["verified"], 4)
        self.assertEqual(counts["swap0_new_full"], 1)
        self.assertEqual(counts["swap2_borrowed"], 0)
        self.assertEqual(data.exact.get(("blue", "cat")).books, 1)
        result = data.ceiling(EXAMPLE, 3)
        self.assertEqual(result["x"], 0)
        self.assertEqual(result["donor"], 1)
        self.assertEqual(result["swap0"], 1)
        self.assertEqual(result["new_hit"], 1)
        self.assertEqual(result["new_hit_all"], 0)
        self.assertEqual(result["gap"], 1)
        with self.assertRaisesRegex(ValueError, "Short target"):
            data.ceiling(EXAMPLE, 6)

    def test_lost_direct(self) -> None:
        """Requiring an active donor can also discard an obtainable answer."""
        q = EXAMPLE._replace(target=("sleeps", END))
        result = scan(q).ceiling(q, 2)
        self.assertEqual(result["x_two_books"], 1)
        self.assertEqual(result["swap0"], 0)
        self.assertEqual(result["either"], 1)
        absent = q._replace(u="unknown", counts=(0, 0, 0))
        self.assertEqual(scan(absent).ceiling(absent, 2)["swap0"], 1)

    def test_other_origins(self) -> None:
        """Distinguish a pooled donor from the unrestricted one-token gap."""
        q = EXAMPLE._replace(target=("walks", "away"))
        result = scan(q).ceiling(q, 2)
        self.assertEqual(result["donor"], 0)
        self.assertEqual(result["swapall"], 1)
        self.assertEqual(result["new_hit_all"], 1)
        q = q._replace(target=("sings", END))
        result = scan(q).ceiling(q, 2)
        self.assertEqual(result["either_any"], 0)
        self.assertEqual(result["gap"], 1)

    def test_checks(self) -> None:
        """Reject an invented donor path, a wrong fallback and a seen pair."""
        for method, tail, error in (
            ("swap0", ("walks", "away"), "lost its source"),
            ("swapall", ("runs", "away"), "lost its source"),
            ("swap2", ("sleeps",), "wrong fallback"),
        ):
            q = EXAMPLE._replace(replies={**EXAMPLE.replies, method: tail})
            with self.assertRaisesRegex(ValueError, error):
                scan(q).verify(q, Counter())
        data = scan(EXAMPLE)
        with self.assertRaisesRegex(ValueError, "Wrong donor counts"):
            data.verify(EXAMPLE._replace(counts=(1, 1, 0)), Counter())
        data.observe(2, ["blue", "fox"])
        with self.assertRaisesRegex(ValueError, "Visible pair"):
            data.verify(EXAMPLE, Counter())

    def test_boundaries(self) -> None:
        """Complete the final book while keeping separate rows separate."""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "train.txt").write_text("u\nx\nu y\nu x\n", encoding="utf-8")
            (root / "train.ids").write_text("a\nb\nb\nc\n", encoding="utf-8")
            (root / "books.tsv").write_text(
                "train a 1 1 x\ntrain b 2 3 y\ntrain c 1 2 z\n", encoding="utf-8"
            )
            data = Scan()
            crossed = data.exact.request(("u", "x"))
            end = data.exact.request(("u", END))
            gap = data.gap.request(("u", END))
            extra = data.gap.request(("u", "x"))
            data.books(root, limit=2)
            self.assertEqual(
                (crossed.count, end.count, gap.count, extra.count), (0, 1, 1, 0)
            )

    def test_decode(self) -> None:
        """Prevent an unknown spelling ID from silently indexing the last word."""
        keys = {"last", "backward", "earlier", "keep"}
        for prefix in ("boost", "align", "concur", "swap"):
            keys.update(prefix + k for k in ("0", "1", "2", "all"))
        data = {k: [1, 0] for k in keys}
        self.assertEqual(decode(data, [END, "word"])["last"], ("word", END))
        for invalid in ([-1, 0], [0, 0], [1], [2, 0]):
            with self.assertRaisesRegex(ValueError, "Invalid continuation"):
                decode({**data, "last": invalid}, [END, "word"])
