"""Check signed distances, assignment controls and independent first witnesses."""

# ruff: file-ignore[pytest-unittest-assertion]

from __future__ import annotations

import subprocess
import unittest
from array import array
from itertools import combinations, permutations
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, ClassVar, override

from ai.training.prose.overlap.pairs.audit import FIELDS, matrix, oriented, read, replay
from ai.training.prose.overlap.pairs.compare import (
    ACROSS,
    IDENTITY,
    Choice,
    Ranking,
    add,
    orders,
    score,
)
from ai.training.prose.overlap.pairs.prepare import (
    CUT,
    EXCHANGE,
    SIX,
    Opening,
    exchanges,
    sparse,
)
from ai.training.prose.overlap.run import compile_scan

if TYPE_CHECKING:
    from ai.training.prose.overlap.pairs.audit import Answer


def direct(words: Answer, train: list[Answer]) -> Answer:
    """Count support without masks, precomputed offsets, or changing origins."""
    nearby: set[tuple[int, int, int]] = set()
    for row in train:
        for i, x in enumerate(row):
            for j, y in enumerate(row):
                if 0 < abs(j - i) <= 5:
                    nearby.add((x, y, j - i))
    result = [0] * 6
    for i, j in combinations(range(6), 2):
        x, y = words[i], words[j]
        exact = (x, y, j - i) in nearby
        reverse = (x, y, i - j) in nearby
        result[0] += exact
        result[1] += exact and j == i + 1
        result[2] += exact or reverse
        result[3] += any((x, y, d) in nearby for d in range(1, 6))
        result[4] += reverse
        result[5] += any((x, y, d) in nearby for d in range(-5, 6))
    return tuple(result)


class Cells(unittest.TestCase):
    """Test the production training search and score every distinct arrangement."""

    exe: ClassVar[Path]

    @classmethod
    @override
    def setUpClass(cls) -> None:
        """Compile the same executable used for the larger tables."""
        temp = TemporaryDirectory()
        cls.addClassCleanup(temp.cleanup)
        work = Path(temp.name)
        (work / "pairs").mkdir()
        cls.exe = compile_scan("pairs/observe", work)

    def collect(self, raw: array[int], a: Answer, b: Answer) -> Path:
        """Give two valid openings, their real continuations, and one exchange."""
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        work = Path(temp.name)
        (work / "cuts").write_bytes(
            CUT.pack(4, 0, 0, 1, 11, 8, 3, 4, 5) + CUT.pack(15, 1, 1, 1, 8, 9, 10, 4, 5)
        )
        (work / "author").write_bytes(SIX.pack(*a) + SIX.pack(*b))
        (work / "exchanges").write_bytes(EXCHANGE.pack(2, 0, 1, 1))
        (work / "text").write_bytes(raw.tobytes())
        subprocess.run(
            [self.exe, work / "text", work, "author"], check=True, capture_output=True
        )
        return work

    def test_all_orders(self) -> None:
        """Repeated and distinct replies admit twelve and twenty-four orders."""
        a = (5, 6, 1, 7, 1, 2)
        b = (2, 3, 4, 5, 6, 1)
        train: list[Answer] = [
            a,
            (5, 6, 1, 2),
            (3, 8),
            (6, 1, 6, 5, 7),
            (11, 77, 78, 79, 80, 5),
        ]
        raw: array[int] = array("I", (0, 0))
        for line in train:
            raw.extend(line)
            raw.append(0)
        work = self.collect(raw, a, b)
        replay(work / "text", work / "witnesses")
        data = matrix(work / "witnesses")
        self.assertEqual(oriented(data, 1, 1), (1 << 1) | (1 << 6))
        self.assertEqual(oriented(data, 8, 3), 1 << 5)
        first, second = read(FIELDS, work / "author.cells")
        for words, masks in ((a, first), (b, second)):
            ids = dict.fromkeys(permutations(words[1:-1]))
            expected = [direct((words[0], *perm, words[-1]), train) for perm in ids]
            self.assertEqual(orders(words, masks[:15]), expected)
            self.assertEqual(score(masks[:15], IDENTITY), expected[0])
        swapped = next(read(FIELDS, work / "author.exchanges"))
        own = add(score(first[15:], ACROSS), score(second[15:], ACROSS))
        moved = add(score(swapped[:15], ACROSS), score(swapped[15:], ACROSS))
        self.assertEqual(own[1], moved[1])
        self.assertNotEqual(own[0], moved[0])

    def test_boundary(self) -> None:
        """A fixed-size training read must look five positions into the next."""
        n = 4_194_304
        a = (1, 2, 3, 4, 5, 6)
        b = (6, 5, 4, 3, 2, 1)
        raw: array[int] = array("I", (0, 0))
        raw.extend(array("I", [11]) * (n - 6))
        raw.extend((0, *a, 0, 4, 0))
        work = self.collect(raw, a, b)
        data = matrix(work / "witnesses")
        self.assertEqual(oriented(data, 1, 6), 1 << 4)
        self.assertEqual(oriented(data, 6, 1), 1 << 9)
        self.assertEqual(oriented(data, 6, 4), 1 << 6)
        first, second = read(FIELDS, work / "author.cells")
        self.assertEqual(score(first, IDENTITY), (15, 5, 15, 15, 0, 15))
        self.assertEqual(score(second, IDENTITY), (0, 0, 15, 0, 15, 15))

    def test_structural_pairing(self) -> None:
        """Use different pages and exact suffix lengths, without replacement."""
        cuts = [Opening(i, i, i // 3, (i, i, i, i, 4)) for i in range(1, 61)]
        single = sparse(cuts)
        self.assertEqual({cuts[i].page for i in single}, {c.page for c in cuts})
        self.assertEqual(len(single), 21)
        seen: set[int] = set()
        pages: set[int] = set()
        for i, j, once in exchanges(cuts, 1):
            a, b = cuts[i], cuts[j]
            self.assertNotIn(i, seen)
            self.assertNotIn(j, seen)
            seen.update((i, j))
            self.assertNotEqual(a.page, b.page)
            self.assertEqual(a.left[-1], b.left[-1])
            self.assertNotEqual(a.left[-2], b.left[-2])
            if once:
                self.assertNotIn(a.page, pages)
                self.assertNotIn(b.page, pages)
                pages.update((a.page, b.page))
        self.assertGreater(len(seen), 40)
        self.assertEqual(list(exchanges(cuts, 2)), [])

    def test_ties(self) -> None:
        """Credit the provided order only its equal share in a tie."""
        reference = (15, 5, 15, 15, 5, 15)
        alternative = (13, 5, 15, 15, 7, 15)
        rank = Ranking()
        rank.record([reference, alternative, reference])
        self.assertEqual(rank.credit, [0.5, 1 / 3, 1 / 3, 1 / 3, 0, 1 / 3])
        self.assertEqual(rank.alone, 0)
        self.assertEqual(rank.other_full, 1)
        choice = Choice()
        choice.record(reference, alternative, 15)
        self.assertEqual(choice.win, [1, 0, 0, 0, 0, 0])
        self.assertEqual(choice.lose, [0, 0, 0, 0, 1, 0])
        self.assertEqual(choice.original, 1)
