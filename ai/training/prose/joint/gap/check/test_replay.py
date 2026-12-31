"""Exhaust and perturb small raw examples independently of the pilot corpus."""

# ruff: file-ignore[pytest-unittest-assertion,pytest-unittest-raises-assertion]

from __future__ import annotations

import unittest
from contextlib import redirect_stdout
from io import StringIO
from itertools import product, starmap
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, override

from ai.training.completion.index import build

from .bounds import literal
from .policies import rules
from .replay import (
    DECISION,
    EMPTY,
    HEADER,
    INFO,
    LIMIT,
    SCRATCH,
    SITE,
    Audit,
    Site,
    Training,
    affordable,
    ballots,
)
from .sample import Source, Sparse

if TYPE_CHECKING:
    from .replay import Words


def naive(train: Training, q: Words) -> tuple[int, list[Site]]:
    """Scan every position without any indexes and count backwards to Start."""
    width = 0
    result: list[Site] = []
    for p in range(2, len(train.text)):
        seen: list[int] = []
        length = 0
        for d, symbol in enumerate(reversed(q), 1):
            actual = train.text[p + 1 - d]
            if not actual:
                break
            if actual != symbol:
                seen.append(d)
            if len(seen) > 1:
                break
            length = d
            if not seen:
                width = max(width, d)
        if seen:
            result.append(Site(p, length, seen[0]))
    return width, result


class RawExamples(unittest.TestCase):
    """Exercise the independent index, boundary conditions and election logic."""

    def test_exhaustive(self) -> None:
        """Use all short binary training rows and all short ternary prompts."""
        train = Training(row for n in range(1, 6) for row in product("ab", repeat=n))
        for length in range(1, 7):
            for row in product("abc", repeat=length):
                q = train.encode(row)
                w, sites = naive(train, q)
                self.assertEqual(train.width(q), w)
                for lower in range(w + 2, len(q) + 1):
                    self.assertEqual(
                        train.sites(q, lower),
                        [s for s in sites if s.length >= lower],
                    )

    def test_budget(self) -> None:
        """The exact bound qualifies, and a longer match can make a search fit."""
        train = Training([("a",)] * LIMIT)
        self.assertEqual(affordable(train, train.encode(("a", "?")), 0), (2, LIMIT))
        train = Training([("a",)] * LIMIT + [("x", "a", "b")])
        q = train.encode(("x", "a", "?"))
        self.assertEqual(affordable(train, q[1:], 0), (0, 0))
        self.assertEqual(affordable(train, q, 0), (3, 1))
        self.assertEqual(train.sites(q, 3), [Site(2 * LIMIT + 4, 3, 1)])

    def test_unbounded(self) -> None:
        """Extend beyond the 32-position limit on choosing the lower length."""
        prefix = tuple(str(i) for i in range(40))
        train = Training([(*prefix, "x", "a")])
        q = train.encode((*prefix, "y", "a"))
        self.assertEqual(train.width(q), 1)
        self.assertEqual(train.sites(q, 3), [Site(43, 42, 2)])

    def test_nearest(self) -> None:
        """At equal length prefer the gap preserving more contiguous final words."""
        train = Training([tuple("abxdu"), tuple("aycdv")])
        q = train.encode(tuple("abcd"))
        w = train.width(q)
        self.assertEqual(w, 2)
        sites = train.sites(q, w + 2)
        outer, inner, final, joint, nearest = ballots(train, sites, w)
        self.assertEqual(outer.distance, 3)
        self.assertEqual(inner.distance, 2)
        self.assertEqual(final.n, 0)
        self.assertEqual(joint.flags, 7)
        self.assertEqual(joint.distance, 0)
        self.assertEqual(joint.whole, inner.whole)
        self.assertEqual(outer, nearest)

    def test_ties(self) -> None:
        """Whole replies can disagree with voting one column at a time."""
        train = Training(tuple(row) for row in ("zay", "zax", "zaw", "zbp", "zbp"))
        d = literal(train, train.encode(("z",)))
        self.assertEqual((d.n, d.first_votes, d.votes, d.flags), (5, 3, 2, 2))
        self.assertEqual(train.reply(d.column)[:2], train.encode(("a", "y")))
        self.assertEqual(train.reply(d.whole)[:2], train.encode(("b", "p")))

    def test_end_tie(self) -> None:
        """The earliest tied End is a real vote even if other rows follow."""
        train = Training([("z",), ("z", "a")])
        d = literal(train, train.encode(("z",)))
        self.assertEqual((d.column, d.whole, d.flags), (2, 2, 7))
        self.assertEqual(train.reply(d.whole), (0,) * 6)

    def test_order_over_id(self) -> None:
        """Even immediate End loses to a preceding physical tie."""
        train = Training([("z", "x"), ("z",)])
        d = literal(train, train.encode(("z",)))
        self.assertEqual((d.whole, d.column, d.flags), (2, 2, 7))
        self.assertEqual(train.reply(d.whole)[0], train.ids["x"])

    def test_unknown_final(self) -> None:
        """Only the two repair variants borrow an immediate End on a short gap."""
        train = Training([("a", "x")])
        q = train.encode(("a", "new"))
        group = tuple(ballots(train, train.sites(q, 2), 0))
        for whole in (False, True):
            origins = rules(group, EMPTY, whole=whole)
            self.assertEqual(origins["main"], 0)
            self.assertEqual(origins["carry"], 0)
            self.assertEqual(origins["repair"], 3)
            self.assertEqual(origins["selective"], 3)
            self.assertEqual(train.reply(3), (0,) * 6)

    def test_bad_membership(self) -> None:
        """A duplicated, omitted or invented occurrence must fail the audit."""
        train = Training([("a", "x")])
        q = train.encode(("a", "new"))
        site = Site(3, 2, 1)
        expected = HEADER.pack(0, 2) + b"".join(
            starmap(DECISION.pack, ballots(train, [site], 0))
        )
        for count, actual in ((0, site), (2, site), (1, Site(2, 2, 1))):
            raw = INFO.pack(0, 2, 1, 1, 2, 1, 1, count) + count * SITE.pack(*actual)
            with self.assertRaisesRegex(ValueError, "Duplicate, missing or extra"):
                Audit(raw, bytes([2]), expected).verify(train, q)


class MappedExamples(unittest.TestCase):
    """Check the larger audit on tiny on-disk data, including failures."""

    @classmethod
    @override
    def setUpClass(cls) -> None:
        """Keep every temporary table inside the audit work area."""
        SCRATCH.mkdir(parents=True, exist_ok=True)

    def test_numeric_positions(self) -> None:
        """Compare every mapped placement with the independently indexed rows."""
        rows = [row for n in range(1, 5) for row in product("ab", repeat=n)]
        train = Training(rows)
        with TemporaryDirectory(dir=SCRATCH) as temp:
            directory = Path(temp)
            path = directory / "train.txt"
            path.write_text(
                "".join(" ".join(row) + "\n" for row in rows), encoding="utf-8"
            )
            with redirect_stdout(StringIO()):
                build(path, directory)
            source = Source(directory)
            for n in range(1, 6):
                for row in product("abc", repeat=n):
                    q = train.encode(row)
                    w = train.width(q)
                    p = literal(train, q[-w:]).whole if w else 0
                    source.check_width(q, w, p)
                    self.assertEqual(affordable(source, q, w), affordable(train, q, w))
                    for lower in range(w + 2, len(q) + 1):
                        self.assertEqual(source.align(q, lower), train.sites(q, lower))
            with self.assertRaisesRegex(ValueError, "Nonmaximal"):
                source.check_width(train.encode(("a", "a")), 1, 2)
            with self.assertRaisesRegex(ValueError, "Bad literal"):
                source.check_width(train.encode(("b",)), 1, 2)

    def test_sparse(self) -> None:
        """Verify active and absent queries, truncated and duplicate records."""
        with TemporaryDirectory(dir=SCRATCH) as temp:
            path = Path(temp)
            left, right = HEADER.pack(0, 4), HEADER.pack(8, 2)
            (path / "good").write_bytes(left + right)
            ledger = Sparse(path / "good", HEADER.size)
            self.assertEqual(ledger.lookup(0), left)
            self.assertEqual(ledger.lookup(1), b"")
            self.assertEqual(ledger.lookup(8), right)
            self.assertEqual(ledger.lookup(9), b"")
            (path / "bad").write_bytes(left + left)
            with self.assertRaisesRegex(ValueError, "Duplicate"):
                Sparse(path / "bad", HEADER.size).lookup(0)
            (path / "short").write_bytes(right[:4])
            with self.assertRaisesRegex(ValueError, "Incomplete"):
                Sparse(path / "short", HEADER.size)


if __name__ == "__main__":
    unittest.main()
