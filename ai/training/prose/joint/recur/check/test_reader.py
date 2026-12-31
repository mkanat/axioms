"""Synthetic checks for alignment, continuation, stopping and recipient identity."""

# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]
from __future__ import annotations

import unittest
from array import array
from collections import Counter
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from ai.training.prose.joint.gap.check.replay import Site

from .interval import STATUS, comparisons, trace
from .reader import ABSENT, SILENCE, Archive, Origin, confirmed, generate
from .replay import WORK

if TYPE_CHECKING:
    from collections.abc import Sequence

    from ai.training.prose.joint.gap.check.replay import Words

    from .reader import Reading

VISIBLE = (11, 55, 12)
A = (11, 21, 12, 13, 21, 14, 21, 15, 16)
B = (11, 22, 12, 13, 22, 14, 22, 15, 16)


def raw(rows: Sequence[Words], q: Words) -> tuple[int, list[int], list[Site]]:
    """Enumerate every ending on tiny paragraphs without using a posting list."""
    p = 1
    literal: list[Site] = []
    gap: list[Site] = []
    for line in rows:
        for j, _ in enumerate(line, 1):
            p += 1
            for width in range(1, min(j, len(q)) + 1):
                diff = [d for d in range(1, width + 1) if q[-d] != line[j - d]]
                if not diff:
                    literal.append(Site(p, width, 0))
                elif len(diff) == 1 and diff[0] > 1:
                    gap.append(Site(p, width, diff[0]))
        p += 1
    w = max((s.length for s in literal), default=0)
    n = max((s.length for s in gap), default=0)
    keep = [s for s in gap if s.length == n and n >= w + 2]
    return w, [s.p for s in literal if s.length == w], keep


class ReadingTests(unittest.TestCase):
    """Exercise raw rows where one differing Mass must be located by the reader."""

    def fixture(self, rows: Sequence[Words], pages: tuple[int, ...] = ()) -> Archive:
        """Construct miniature posting tables from the given row order."""
        WORK.mkdir(exist_ok=True, parents=True)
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
        return Archive(root)

    def test_every_small_ending(self) -> None:
        """Compare all exact and maximal placements with direct substring scans."""
        rows = [(1, 2, 1, 1, 2), (1, 3, 1, 2), (2, 2, 3, 1), (1,), (3, 2, 1, 3, 2)]
        src = self.fixture(rows)
        for n in range(1, 5):
            for q in product((1, 2, 3, 5), repeat=n):
                w, hits, sites = raw(rows, q)
                self.assertEqual(src.literal(q), (w, hits))
                self.assertEqual(src.placements(q, w), sites)
                generate(src, Origin(0, 1, q), {})

    def test_horizon_shift(self) -> None:
        """Split the leader at the next place outside the original six."""
        rows = [(1, 2, 3, 4, 5, 6, 7, j) for j in (10, 11, 12)] + [
            (1, 2, 8, 9, 10, 11, 12, 13)
        ] * 2
        row = generate(self.fixture(rows), Origin(1, 1, (1,)), {})
        self.assertEqual(row[8:14], (2, 3, 4, 5, 6, 7))
        self.assertEqual(row[44:50], (2, 8, 9, 10, 11, 12))
        self.assertEqual(row[14:20], row[50:56])

    def test_later_silence(self) -> None:
        """A newly supplied unknown spelling can stop subsequent realignment."""
        row = generate(self.fixture([A, B]), Origin(3, 2, VISIBLE), {})
        self.assertEqual(row[3:8], (2, 10, 55, 2, 2))
        self.assertEqual(row[32:38], (13, 55, 14, 55, 15, 16))
        self.assertEqual(row[38:44], (13, 21, 14, 21, 15, 16))
        self.assertEqual(row[68:74], (13, 55, SILENCE, SILENCE, SILENCE, SILENCE))
        self.assertEqual(row[68:74], row[74:80])

    def test_article_and_mass(self) -> None:
        """Neither more pages nor more spellings suffices alone."""
        self.assertFalse(confirmed(self.fixture([A, B], (7, 7)).ask(VISIBLE).whole))
        self.assertFalse(confirmed(self.fixture([A, A], (7, 8)).ask(VISIBLE).whole))
        self.assertTrue(
            confirmed(self.fixture([A, B, A], (7, 7, 8)).ask(VISIBLE).whole)
        )

    def test_exact_mask(self) -> None:
        """Moving only one of several marks changes the placement evidence."""
        other = (11, 22, 12, 13, 22, 14, 16, 15, 22)
        row = self.fixture([A, other]).ask(VISIBLE)
        self.assertFalse(confirmed(row.whole))
        self.assertEqual(row.replies[4], row.replies[2])

    def shift(
        self, rows: Sequence[Words], q: Words, status: str
    ) -> tuple[Counter[str], list[tuple[str, ...]]]:
        """Hold the path fixed until the first proposed transfer."""
        start = Origin(0, 2, q)
        steps: dict[Words, Reading] = {}
        source = self.fixture(rows)
        row = generate(source, start, steps)
        info = trace(start, row, steps)
        self.assertEqual(STATUS[info[3]], status)
        tally: Counter[str] = Counter()
        output = list(comparisons(source, start, row, steps, tally))
        self.assertEqual(len(output), 4)
        return tally, output

    def test_merger(self) -> None:
        """A marked and an unmarked competitor coalesce when position one is cut."""
        rows = [A, B, *[(11, y, 12, 13, 30, 31, 32, 33, 34) for y in (13, 24, 25)]]
        tally, outputs = self.shift(rows, VISIBLE, "unmarked")
        self.assertEqual(tally["old_merged_keys"], 1)
        self.assertEqual(tally["old_winner_changed"], 1)
        self.assertEqual(outputs[1][2], "1")
        self.assertEqual(outputs[1][12:14], ("30", "0"))

    def test_support_lost(self) -> None:
        """The original leader stays first but loses the second source article."""
        other = (11, 22, 12, 7, 22, 14, 22, 15, 16)
        counts, output = self.shift([A, other], VISIBLE, "support_lost")
        self.assertEqual(counts["old_winner_changed"], 0)
        self.assertEqual(output[1][12:14], ("21", "0"))

    def test_longer_alignment(self) -> None:
        """A position formerly at the last Mass becomes eligible after one step."""
        newcomer = (10, 11, 55, 99, 13, 77)
        counts, output = self.shift(
            [A, B, newcomer], (10, *VISIBLE), "longer_alignment"
        )
        self.assertEqual(counts["old_varied_no_merge"], 1)
        self.assertEqual(output[1][12:14], ("55", "1"))
        self.assertEqual(output[3][12:14], ("77", "0"))

    def test_width_limit(self) -> None:
        """A supporting placement can survive even when a new search is too long."""
        ending = tuple(range(80, 110))
        rows = [(11, y, *ending, 13, y) for y in (21, 22)]
        counts, output = self.shift(rows, (11, 55, *ending), "alignment_lost")
        self.assertEqual(counts["old_confirmed"], 1)
        self.assertTrue(all(r[12:14] == ("55", "1") for r in output))

    def test_end_and_silence(self) -> None:
        """Give End priority in a source-order tie and retain missing replies."""
        src = self.fixture([(1,), (1, 2)])
        self.assertEqual(src.ask((1,)).replies, ((0,) * 6,) * 6)
        self.assertEqual(src.ask((55,)).replies, (ABSENT,) * 6)
        for invalid in ((), (1, 0, 1), (SILENCE,)):
            with self.assertRaises(ValueError):
                src.ask(invalid)
