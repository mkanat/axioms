"""Synthetic tapes for repeated origins, controls, transfers and stopping."""

# ruff: file-ignore[pytest-unittest-assertion]
from __future__ import annotations

import unittest
from array import array
from collections import Counter
from itertools import combinations, product
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, ClassVar, override

from ai.training.prose.joint.gap.check.replay import compile_cpp
from ai.training.prose.joint.recur.check.reader import Archive

from .reader import NONE, Group, groups, project
from .replay import (
    HERE,
    OUTPUT,
    WORK,
    Opening,
    inserted,
    isolated,
    rebuild,
)
from .retained import audit

if TYPE_CHECKING:
    from collections.abc import Iterable, Sequence

    from ai.training.prose.joint.gap.check.replay import Words

    from .replay import Row

X = 55
Q = (11, X, 12, X)
A = (11, 21, 12, 21)
B = (11, 22, 12, 22)


def exhaustive(rows: Sequence[Words], q: Words, w: int) -> Group:
    """Read every ending of small tapes where all fixed intervals are cheap."""
    if sum(map(len, rows)) > 1024 or len(q) > 32:
        raise ValueError("Require every interval to be affordable")
    for n in range(len(q), 0, -1):
        s = q[-n:]
        diff = {k for k, a in enumerate(s) if a == q[-1]}
        fixed = set(range(n)) - diff
        if len(diff) < 2 or len(fixed) <= max(w, 1):
            continue
        offset = 2
        tied: list[int] = []
        loose: list[int] = []
        additional: list[int] = []
        for line in rows:
            for stop in range(n, len(line) + 1):
                t = line[stop - n : stop]
                if any(t[k] == s[k] for k in diff) or any(
                    t[k] != s[k] or t[k] == t[-1] for k in fixed
                ):
                    continue
                p = offset + stop - 1
                loose.append(p)
                pattern = all(
                    (s[j] == s[k]) == (t[j] == t[k])
                    for j, k in combinations(range(n), 2)
                )
                (tied if pattern else additional).append(p)
            offset += len(line) + 1
        if tied:
            return Group(n, tuple(tied), tuple(loose), tuple(additional))
    return NONE


class Shared(unittest.TestCase):
    """Compare raw scans, independent projections and the actual C++ writer."""

    exe: ClassVar[Path]

    @classmethod
    @override
    def setUpClass(cls) -> None:
        """Compile once in a private temporary directory."""
        WORK.mkdir(exist_ok=True, parents=True)
        cls.exe = Path(cls.enterClassContext(TemporaryDirectory(dir=WORK))) / "probe"
        compile_cpp(HERE / "probe.cpp", cls.exe)

    def tape(self, rows: Sequence[Words], pages: Words = ()) -> tuple[Archive, Path]:
        """Pack the tiny rows using the posting convention of the realignment check."""
        root = Path(self.enterContext(TemporaryDirectory(dir=WORK)))
        index = root / "links" / "index"
        index.mkdir(parents=True)
        directory = root / "prose" / "train"
        directory.mkdir(parents=True)
        text, starts = [0, 0], [2]
        for row in rows:
            text.extend((*row, 0))
            starts.append(len(text))
        sites = sorted(
            (p for p, x in enumerate(text) if x),
            key=lambda p: (text[p], text[p - 1], text[p - 2] if text[p - 1] else 0, p),
        )
        counts = Counter(text[p] for p in sites)
        offsets = [0]
        for i in range(max(text) + 1):
            offsets.append(offsets[-1] + counts[i])
        for name, values in (
            ("text", text),
            ("starts", starts),
            ("positions", sites),
            ("counts", offsets),
        ):
            (index / name).write_bytes(array("I", values).tobytes())
        (directory / "pages").write_bytes(
            array("I", pages or range(len(rows))).tobytes()
        )
        return Archive(root), root

    def checked(
        self, rows: Sequence[Words], queries: Iterable[Words], pages: Words = ()
    ) -> tuple[Archive, list[Row]]:
        """Compare every decision field on isolated inputs and every tiny site."""
        source, root = self.tape(rows, pages)
        records = []
        for i, q in enumerate(queries):
            source.cache.clear()
            literal = source.literal_ballot(q)
            w = literal[0].length
            if sum(map(len, rows)) <= 1024 and len(q) <= 32:
                projected = groups(source, q, project(source, q, w))
                self.assertEqual(projected, exhaustive(rows, q, w), q)
            row, _ = rebuild(source, Opening(i, 0, 1, q), literal)
            records.append(row)
        data = isolated(
            self.exe, root, root, ((r.opening.q, r.one.length) for r in records)
        )
        for actual, r in zip(OUTPUT.iter_unpack(data), records, strict=True):
            self.assertEqual(actual, r.fields()[12:], r.opening.q)
        return source, records

    def test_exhaustive(self) -> None:
        """Check all 5,460 nonempty prompts through width six on four symbols."""
        rows = [
            (1, 2, 1, 2, 3, 2),
            (1, 3, 1, 2),
            (3, 2, 1, 3, 1),
            (1, 2, 2, 3, 3),
            (2, 2, 3, 2, 1),
            (3, 2, 3, 2),
        ]
        prompts = (q for n in range(1, 7) for q in product((1, 2, 3, 5), repeat=n))
        _, cases = self.checked(rows, prompts)
        self.assertEqual(len(cases), 5460)
        self.assertTrue(any(r.comparison.other.n for r in cases))

    def test_boundaries(self) -> None:
        """A boundary cannot supply a loose donor and observed End wins a tie."""
        rows = [(11,), (12, 21, 9), A, (*B, 9)]
        source, (case,) = self.checked(rows, [Q])
        v = case.comparison
        self.assertEqual((v.bound.n, v.loose.n, v.other.n), (2, 2, 0))
        self.assertEqual(source.reply(v.bound.whole), (0,) * 6)
        self.assertEqual(v.bound.flags, 7)

    def test_all_changes(self) -> None:
        """Require every X to change and prohibit Y in any fixed slot."""
        rows = [
            (21, *A, 7),
            (24, *B, 8),
            (21, 11, X, 12, 21, 9),
            (11, 11, 11, 12, 11, 9),
        ]
        source, (case,) = self.checked(rows, [(X, *Q)])
        v = case.comparison
        self.assertEqual((v.minimum, v.length, v.repeats), (4, 5, 3))
        self.assertEqual((v.bound.n, v.loose.n, v.other.n), (1, 2, 1))
        self.assertEqual(source.reply(v.other.whole)[0], 8)
        self.assertEqual((v.pages, v.varied), (0, 0))

    def test_control_width(self) -> None:
        """A looser donor extending beyond the bound maximum still contributes."""
        rows = [(*A, 7), (15, 11, 24, 12, 22, 8)]
        _, (case,) = self.checked(rows, [(15, *Q)])
        v = case.comparison
        self.assertEqual((v.length, v.other.length, v.other.n), (4, 4, 1))

    def test_fixed_width(self) -> None:
        """Count only positions outside X when exceeding the literal width."""
        _, (short, long) = self.checked([(12, X), (33, *A)], [Q, (33, *Q)])
        self.assertEqual((short.one.length, short.comparison.minimum), (2, 0))
        self.assertEqual((long.one.length, long.comparison.minimum), (2, 5))

    def test_capacity(self) -> None:
        """An affordable interval may require one more visible position."""
        rows = [(11, 12)] * 1023 + [(33, *A)]
        _, (equal,) = self.checked(rows, [Q])
        self.assertEqual(equal.comparison.visits, 1024)
        _, (short, long) = self.checked([*rows, (11, 12)], [Q, (33, *Q)])
        self.assertEqual(short.comparison.minimum, 0)
        self.assertEqual((long.comparison.visits, long.comparison.minimum), (1, 5))

    def test_width_cap(self) -> None:
        """Apply the cap only to the initial search for a viable ending."""
        middle = tuple(range(100, 131))
        rows = [(21, *middle, 21), (*middle, *A)]
        _, (old, extended) = self.checked(rows, [(X, *middle, X), (*middle, *Q)])
        self.assertEqual(old.comparison.nearest, 0)
        self.assertEqual(extended.comparison.length, 35)

    def test_distinct_support(self) -> None:
        """A majority continuation need not have two independent witnesses."""
        rows = [(*A, 41, 42), (*B, 43, 44), (11, 23, 12, 23, 43, 45)]
        source, (case,) = self.checked(rows, [Q])
        v = case.comparison
        self.assertEqual((v.pages, v.varied), (1, 1))
        self.assertEqual(source.reply(v.bound.whole)[:2], (41, 42))
        self.assertEqual(source.reply(v.bound.column)[:2], (43, 44))
        self.assertEqual((v.bound.votes, v.bound.flags), (1, 3))
        _, (same_page,) = self.checked(rows, [Q], (7, 7, 7))
        _, (same_y,) = self.checked([A, A], [Q])
        self.assertEqual(same_page.comparison[5:7], (0, 1))
        self.assertEqual(same_y.comparison[5:7], (1, 0))

    def test_unavailable(self) -> None:
        """Adjacent repeated unknowns defeat both controls on this tape."""
        source, (case,) = self.checked([(11, 12, 21, 21, 7)], [(11, 12, X, X)])
        self.assertEqual((case.one.n, case.final.n), (0, 0))
        self.assertEqual(source.reply(case.comparison.bound.whole)[0], 7)

    def shifted(self, rows: Sequence[Words]) -> tuple[Archive, Row, Counter[str]]:
        """Use only the original writer's proposal to supply the new prefix."""
        q = (11, X, 12)
        origin = Opening(0, 0, 1, q)
        source, _ = self.tape(rows)
        move = source.ask(q).whole
        if move is None:
            self.fail("Expected a marked proposal")
        tally: Counter[str] = Counter()
        extended = inserted(source, origin, move, tally)
        source, (case,) = self.checked(rows, [extended.q])
        return source, case, tally

    def test_transfer(self) -> None:
        """Regain both original donors after marking a position in their replies."""
        rows = [(12, 13, 35, 90)] * 3 + [
            (11, y, 12, 13, y, 14, y, 15, 16) for y in (21, 22)
        ]
        source, case, _ = self.shifted(rows)
        tally: Counter[str] = Counter()
        audit(source, (11, X, 12), tally)
        self.assertEqual(case.opening.q, (11, X, 12, 13, X))
        self.assertEqual(case.one.n, 0)
        self.assertEqual(source.reply(case.final.whole)[0], 90)
        self.assertEqual(case.comparison.bound.n, 2)
        self.assertEqual(
            source.reply(case.comparison.bound.whole), (14, 21, 15, 16, 0, 0)
        )
        self.assertEqual(tally["remaining_later_marks"], 1)
        self.assertEqual(tally["last_survives"], 1)
        self.assertEqual(tally["last_winner"], 0)

    def test_extra_x(self) -> None:
        """Changing a third X can introduce a previously ineligible donor."""
        rows = [
            (X, 11, 21, 12, 13, 21, 14),
            (X, 11, 22, 12, 13, 22, 14),
            (23, 11, 23, 12, 13, 23, 15),
        ]
        source, (case,) = self.checked(rows, [(X, 11, X, 12, 13, X)])
        tally: Counter[str] = Counter()
        audit(source, (X, 11, X, 12), tally)
        self.assertEqual(tally["two_x"], 0)
        self.assertEqual(tally["old_sites"], 2)
        self.assertEqual(tally["same_width"], 1)
        self.assertEqual(tally["new_at_width"], 1)
        self.assertEqual(source.reply(case.comparison.bound.whole)[0], 15)

    def test_extension(self) -> None:
        """Another X outside the old interval can break a surviving tie."""
        rows = [
            (27, 11, 21, 12, 13, 21, 14),
            (22, 11, 22, 12, 13, 22, 14),
            (23, 11, 23, 12, 13, 23, 14),
        ]
        source, (case,) = self.checked(rows, [(X, 11, X, 12, 13, X)])
        tally: Counter[str] = Counter()
        audit(source, (X, 11, X, 12), tally)
        self.assertEqual(tally["two_x"], 1)
        self.assertEqual(tally["longer"], 1)
        self.assertEqual(tally["old_at_width"], 3)
        self.assertEqual(tally["old_retained_sites"], 2)
        self.assertEqual(tally["primary_survives"], 0)
        self.assertEqual(case.comparison.length, 6)

    def test_y_collision(self) -> None:
        """A fixed Y can prevent the original donor's reentry."""
        rows = [(21, y, 12, 13, y, 14) for y in (21, 22)]
        source, (case,) = self.checked(rows, [(21, X, 12, 13, X)])
        tally: Counter[str] = Counter()
        audit(source, (21, X, 12), tally)
        self.assertEqual(tally["old_primary_possible"], 0)
        self.assertEqual(tally["two_x"], 1)
        self.assertEqual(tally["old_at_width"], 1)
        self.assertEqual(case.comparison.bound.n, 1)

    def test_literal_before_mark(self) -> None:
        """An already literal X before the mark is an independent occurrence."""
        rows = [(11, y, 12, X, y, 14) for y in (21, 22)]
        _, case, tally = self.shifted(rows)
        self.assertEqual(tally["earlier_literal_x"], 1)
        self.assertEqual(case.opening.q, (11, X, 12, X, X))
        self.assertEqual(case.comparison.bound.n, 0)
