# ruff: file-ignore[pytest-unittest-assertion]
"""Cross-check the optimized scans, withholding and the writer on small known books."""

from __future__ import annotations

import tempfile
import unittest
from collections import Counter, defaultdict
from pathlib import Path
from typing import ClassVar, override
from unittest.mock import patch

from ai.training.completion.index import Index, build
from ai.training.interval_end.collect import WORK, collect
from ai.training.interval_end.discover import discover, flags
from ai.training.interval_end.ledger import cases
from ai.training.interval_end.observations import Column, Columns, Pairs, position
from ai.training.interval_end.overlap import Scan
from ai.training.interval_end.population import Document
from ai.training.interval_end.roles import (
    Evidence,
    Places,
    Roles,
    columns,
    load,
    origins,
    save,
)
from ai.training.interval_end.roles import collect as role_counts
from ai.training.interval_end.write import Winner, continue_all, decide

WORDS = ("leaf", "apple", "blue", "reed", "rose")


def fixture(book: int, i: int) -> str:
    """Vary gap width and interior independently across four books."""
    before = "gate" if i % 19 == 0 else "front"
    inner = [WORDS[(book + i + j) % len(WORDS)] for j in range(1 + i % 4)]
    if i % 9 == 0:
        inner[0] = "gate"
    if i % 7 == 0:
        inner.append(",")
    final = "gate" if i % 13 else "road"
    return " ".join([before, "quiet", "pond", *inner, final, "gate", "."])


def slow(rows: list[tuple[int, list[int]]], zs: int, d: int) -> Column:
    """Inspect all rows directly. Every row contains exactly one quiet pond."""
    raw = first = available = pending = 0
    books = set()
    preceding = set()
    for book, words in rows:
        other = words[3:] if d > 0 else words[:1][::-1]
        k = abs(d) - 1
        if len(other) < k:
            continue
        available += 1
        open_now = zs not in other[:k]
        pending += open_now
        if len(other) == k or other[k] != zs:
            continue
        raw += 1
        first += open_now
        if k:
            books.add(book)
            preceding.add(other[k - 1])
    return Column(
        raw, first, available, pending, min(3, len(books)), min(3, len(preceding))
    )


class Fixture(unittest.TestCase):
    """Construct a fresh small B with alphabetic words, marks and real row ends."""

    out: ClassVar[Path]
    observations: ClassVar[list[tuple[int, list[int]]]]
    c: ClassVar[Columns]
    pairs: ClassVar[Pairs]
    a: ClassVar[int]
    b: ClassVar[int]
    z: ClassVar[int]

    @classmethod
    @override
    def setUpClass(cls) -> None:
        """Build a deliberately independent table of book and paragraph positions."""
        WORK.mkdir(parents=True, exist_ok=True)
        temp = tempfile.TemporaryDirectory(dir=WORK)
        cls.addClassCleanup(temp.cleanup)
        cls.out = Path(temp.name)
        raw = [(book, fixture(book, j)) for book in range(4) for j in range(96)]
        source = cls.out / "input"
        source.write_text("".join(line + "\n" for _, line in raw), encoding="utf-8")
        index = cls.out / "index"
        build(source, index)
        tab = Index(index)
        cls.observations = [(book, tab.encode(line.split())) for book, line in raw]
        collect(index, cls.out, [tab.starts[j] for j in range(0, len(raw), 96)])
        discover(cls.out)
        group = origins(cls.out)
        evidence = role_counts(tab, group)
        save(evidence, cls.out)
        columns(Roles(tab, load(cls.out)), group, cls.out)
        cls.c = Columns(index, cls.out)
        cls.pairs = Pairs(cls.out)
        cls.a, cls.b, cls.z = tab.encode(["quiet", "pond", "gate"])

    def counts(self) -> list[int]:
        """Locate the requested spelling row in the unfiltered scanner output."""
        for line in (self.out / "counts.tsv").read_text(encoding="utf-8").splitlines():
            vals = list(map(int, line.split()))
            if vals[:3] == [self.a, self.b, self.z]:
                return vals
        raise AssertionError("Missing origin")

    def test_scanner(self) -> None:
        """Compare all distances, first arrivals, blocked counts and witnesses."""
        row = self.counts()
        for d in range(1, 10):
            for sign in (1, -1):
                self.assertEqual(
                    position(row, sign * d), slow(self.observations, self.z, sign * d)
                )
        self.assertEqual(
            sum(row[11:58:6]),
            sum(self.z in w[4:] and w[3] != self.z for _, w in self.observations),
        )
        self.assertEqual(flags(row)[0], 1)
        self.check_suffix()

    def check_suffix(self) -> None:
        """Check arbitrary marks, endings and the direct second column too."""
        total: Counter[int] = Counter()
        far: Counter[int] = Counter()
        direct = set()
        for _, words in self.observations:
            total[words[3]] += 1
            far[words[4]] += 1
            direct.update(zip(words, [*words[1:], 0], strict=True))
        self.assertEqual(self.c.final[self.b].hits, max(total.values()))
        self.assertEqual(self.c.second[self.b].hits, max(far.values()))
        self.assertEqual(self.c.nearest([self.c.table.ids["."]])[1].word, 0)
        for x in range(1, len(self.c.table.words)):
            for y in range(len(self.c.table.words)):
                self.assertEqual(self.pairs.contains(x, y), (x, y) in direct)

    def test_no_leakage(self) -> None:
        """Exercise three disjoint withholding rules."""
        row = self.counts()
        hidden = flags(row)[3]
        for j in range(8):
            r = row[:]
            for base in (10, 64):
                start = base + 6 * j
                r[start : start + 6] = [0] * 6
            self.assertEqual(flags(r)[3] & (1 << j), hidden & (1 << j))
        self.role_independence()
        self.check_ledger()

    def role_independence(self) -> None:
        """Even multiple occurrences earlier in a span ending with z must vanish."""
        x, y = self.c.table.encode(["apple", "rose"])
        e = Evidence(
            Places(), defaultdict(Places), defaultdict(Places), defaultdict(Places)
        )
        for _ in range(10):
            e.record(x, y, first=False, last=True)
            e.record(y, y, first=True, last=False)
            e.record(y, y, first=False, last=True)
        a = Roles(self.c.table, e)
        before = a.categories(x, self.z)
        for _ in range(100):
            e.record(x, self.z, first=True, last=False)
        after = a.categories(x, self.z)
        self.assertEqual(before[:4], after[:4])
        self.assertNotEqual(before[4], after[4])

    def check_ledger(self) -> None:
        """Round-trip identical prefixes followed by a mark or by End."""
        given = self.c.table.encode(["front", "quiet", "pond", "rose"])
        answer = decide(self.c, given)
        local, once, repeated = continue_all(self.c, given, answer)
        self.assertEqual(local[0], answer.local)
        self.assertEqual(once[0], answer.word("firm"))
        self.assertEqual(repeated[0], answer.word("firm"))
        actual = [self.c.table.ids["."], 0]
        lines = Document(
            "fiction", [[*given, actual[0]], given], [[True] * 4 + [False], [True] * 4]
        )
        path = self.out / "ledger"
        path.write_bytes(b"".join(answer.pack(i, 4, given[-1]) for i in (0, 1)))
        read = list(cases(lines, path))
        self.assertEqual([c.answer for c in read], actual)
        self.assertEqual(read[0].actions, read[1].actions)
        self.assertEqual(read[0].word("firm"), answer.word("firm"))


class Controls(unittest.TestCase):
    """Check duplicate screening and exact tie behavior."""

    def test_overlap(self) -> None:
        """Runs of 31 must match across block offsets. Runs cannot cross books."""
        with (
            patch("ai.training.interval_end.overlap.books", return_value=[]),
            patch("ai.training.interval_end.overlap.training", return_value=[]),
        ):
            scan = Scan()
        words = [str(i) for i in range(100)]
        scan.add(words)
        scan.add(words[:10])
        for i in range(16):
            sample = [scan.ids[w] for w in words[i : i + 31]]
            self.assertEqual(scan.find(sample), [(0, i + 1, 31)])
        crossing = [scan.ids[w] for w in words[-30:] + words[:10]]
        self.assertEqual(scan.find(crossing), [(0, 71, 30)])

    def test_ties(self) -> None:
        """Ignore a masked raw count, even at exact equality."""
        a = Winner(16, 8, 2, -4, -3, 0)
        self.assertFalse(a.preferred(a._replace(witnesses=99)))
        self.assertFalse(a._replace(witnesses=99).preferred(a))
        self.assertTrue(a._replace(width=2).preferred(a._replace(width=1)))
        self.assertTrue(a._replace(size=32, hits=16).preferred(a))
        self.assertTrue(a._replace(size=7, hits=4).preferred(a))


if __name__ == "__main__":
    unittest.main()
