# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]
"""Small independent checks of the two observation scans and the matched comparisons."""

from __future__ import annotations

import subprocess
import unittest
from array import array
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, ClassVar, override

from ai.training.prose.run import compile_program
from ai.training.prose.scale.reach.audit import Found, Wanted, confirm, requests
from ai.training.prose.scale.reach.contrast import Assignments
from ai.training.prose.scale.reach.exposure import Comparison, membership
from ai.training.prose.scale.reach.facts import (
    ALL,
    BITS,
    DRAWS,
    FULL,
    POOLS,
    A,
    B,
    H,
    validate,
)
from ai.training.prose.scale.reach.panels import Column, Panel, compress
from ai.training.prose.scale.reach.questions import MISSING, PROBE, pairings, work
from ai.training.prose.scale.shared import included

if TYPE_CHECKING:
    from ai.training.prose.live.names import Words
    from ai.training.prose.scale.reach.audit import Trial

TRAIN = (
    ((1, 2, 3), (8, 9)),
    ((7, 6, 3), (10, 11)),
    ((12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22),),
    ((9, 8, 8, 9, 8),),
    ((14, 13, 12),),
    ((4, 5, 3),),
    ((8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8),),
    ((11, 10),),
    ((23, 24, 25, 26, 27, 28, 29, 30, 31, 32),),
    ((34,),),
)
UNSEEN = 4_000_000_000
HELD = (
    (0, (1, 5)),
    (1, (1, 6)),
    (2, (4, 5, 3)),
    (2, (1, 5)),
    (3, (12, 13, 14, 15, 16)),
    (4, (23, 24, 25, 26, 27)),
    (5, (8, 9, 8, 8, 9, 8, 9, 9)),
    (6, (UNSEEN, 9, 10, UNSEEN, 9)),
    (7, (8, 9)),
)


def write(path: Path, values: list[int]) -> None:
    """Write a little-endian fixture in the same layout as the main file."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(array("I", values).tobytes())


def example(base: Path) -> Path:
    """Construct independent observations in all ten groups and unrelated prompts."""
    groups = base / "prose" / "scale"
    labels = base / "prose" / "train"
    data = base / "prose" / "dev"
    target = work(base, "dev")
    target.mkdir(parents=True)
    (groups / "groups").write_bytes(bytes(range(len(TRAIN))))
    train = [0, 0]
    pages = []
    for i, rows in enumerate(TRAIN):
        for row in rows:
            train.extend((*row, 0))
            pages.append(i)
    write(base / "links" / "index" / "text", train)
    write(labels / "pages", pages)
    (labels / "letters").write_bytes(bytes(max(train) + 1))
    held = [0, 0]
    starts = [2]
    with (target / "probes").open("wb") as out:
        for r, (_, w) in enumerate(HELD):
            for cut in range(1, len(w) + 1):
                answers: list[Words] = [
                    (0,),
                    (3,),
                    (3, 0),
                    (10,),
                    (10, 11),
                    (UNSEEN, 9),
                    (17, 18, 19, 20, 21, 22),
                    (28, 29, 30, 31, 32, 0),
                ]
                if r == 6:
                    answers.extend(product((8, 9), repeat=4))
                for y in answers:
                    q = len(held) + cut - r - 3
                    out.write(PROBE.pack(q, r, cut, *y, *([MISSING] * (6 - len(y)))))
            held.extend((*w, 0))
            starts.append(len(held))
    write(data / "text", held)
    write(data / "starts", starts)
    write(data / "pages", [p for p, _ in HELD])
    return target


def independently(items: list[Trial]) -> dict[str, tuple[Found, ...]]:
    """Reconstruct actual paragraph lists independently for every draw."""
    w = Wanted(items)
    tables: dict[str, tuple[Found, ...]] = {}
    for a, b, pool in zip(A, B, POOLS, strict=True):
        for key in (a, b, pool):
            rows = [
                (*row, 0)
                for i, g in enumerate(TRAIN)
                if (
                    included(key, i)
                    if key in {a, b}
                    else included(a, i) or included(b, i)
                )
                for row in g
            ]
            tables[key] = (Found(w, rows),)
    return tables


class Small(unittest.TestCase):
    """Recover every stored answer on intentionally sparse short paragraphs."""

    base: ClassVar[Path]
    observe: ClassVar[Path]
    data: ClassVar[Path]
    items: ClassVar[list[Trial]]

    @classmethod
    @override
    def setUpClass(cls) -> None:
        """Compile the native reader and collect one reference run."""
        cls.base = Path(cls.enterClassContext(TemporaryDirectory()))
        cls.data = example(cls.base)
        cls.observe = compile_program("scale/reach/observe", cls.base)
        cls.collect(1000)
        cls.items = list(requests(cls.base, "dev", pilot=True))

    @classmethod
    def collect(cls, size: int) -> None:
        """Use a fresh file-reading chunk size for both scans."""
        for name in ("pairs", "segments"):
            subprocess.run(
                [cls.observe, cls.base, "dev", cls.data, name, str(size)],
                check=True,
                capture_output=True,
            )

    def test_independent(self) -> None:
        """Check successful and failed observations on every projection."""
        for t in self.items:
            t.saved.check()
        counts = confirm(self.items, independently(self.items))
        self.assertEqual(sum(counts.values()), len(self.items) * 14 * 27)
        self.assertGreater(counts[("full", "whole", False)], 0)
        self.assertGreater(counts[("full", "whole", True)], 0)
        self.assertGreater(counts[("h", "target", True)], 0)

    def test_boundaries(self) -> None:
        """Read across buffer boundaries but never between paragraphs."""
        for size in (1, 2, 5, 9, 10, 11, 12, 32):
            self.collect(size)
            self.assertEqual(list(requests(self.base, "dev", pilot=True)), self.items)
        boundary = next(t for t in self.items if t.c == (8, 9) and t.y == (10,))
        self.assertFalse(boundary.saved.adjacent & FULL)
        self.assertFalse(boundary.saved.target & H)

    def test_pooled(self) -> None:
        """Two independent sites can support a novel pair of placements."""
        f = next(t.saved for t in self.items if t.before == ((1, 5),) and t.y == (3,))
        self.assertFalse(f.signed & (BITS["a2"] | BITS["b2"]))
        self.assertTrue(f.signed & BITS[POOLS[0]])
        self.assertFalse(f.triples & FULL)
        self.assertFalse(f.whole & FULL)
        self.assertTrue(f.adjacent & BITS["b4096"])
        h = next(
            t.saved
            for t in self.items
            if t.before == ((4, 5, 3, 0), (1, 5)) and t.y == (3,)
        )
        self.assertTrue(h.signed & BITS["a4096+h"])
        self.assertFalse(h.signed & H)
        self.assertFalse(h.whole & BITS["a4096+h"])

    def test_unknown_and_end(self) -> None:
        """Recognize large IDs as visible only and keep an earlier End distinct from a cut."""
        q = next(
            t.saved for t in self.items if t.c == (UNSEEN, 9) and t.y == (UNSEEN, 9)
        )
        self.assertTrue(q.target & H)
        self.assertFalse(q.target & FULL)
        f = next(
            t.saved
            for t in self.items
            if t.c == (23, 24, 25, 26, 27) and t.y == (28, 29, 30, 31, 32, 0)
        )
        self.assertTrue(f.whole & BITS["b8"])
        self.assertFalse(f.whole & H)
        self.assertFalse(f.reverse & FULL)

    def test_refuse_invalid(self) -> None:
        """Reject inconsistent ledgers and invalid labels before publishing counts."""
        old = self.base / "prose" / "scale" / "groups"
        original = old.read_bytes()
        try:
            old.write_bytes(bytes([10]) * len(TRAIN))
            for name in ("pairs", "segments"):
                result = subprocess.run(
                    [self.observe, self.base, "dev", self.data, name, "3"],
                    capture_output=True,
                    check=False,
                )
                self.assertNotEqual(result.returncode, 0)
                self.assertIn(b"Invalid group", result.stderr)
        finally:
            old.write_bytes(original)

    def test_bad_ledger(self) -> None:
        """Detect a single false decision in a direct comparison."""
        sample = self.items[0]
        drift = sample.saved._replace(cross=sample.saved.cross ^ FULL)
        with self.assertRaises(ValueError):
            confirm([sample._replace(saved=drift)], independently([sample]))


class Arithmetic(unittest.TestCase):
    """Test membership, retained prompts and paired counts independently of text."""

    def test_membership(self) -> None:
        """Give each candidate exactly one class, including the absent cases."""
        self.assertEqual([m & 31 for m in membership(3, 5, 15)], [1, 2, 4, 8, 16])
        with self.assertRaises(ValueError):
            membership(3, 5, 4)
        with self.assertRaises(ValueError):
            validate(FULL, atomic=False)
        validate(FULL | FULL << 16, atomic=False)
        with self.assertRaises(ValueError):
            validate(FULL | FULL << 16, atomic=True)

    def test_columns(self) -> None:
        """Check order and multiplicity in packed columns and a retained subset."""
        col = Column()
        for bit in range(len(DRAWS)):
            col.add(1 << bit)
        col.add(ALL)
        for i, tag in enumerate(DRAWS):
            self.assertEqual(col.on(tag), 1 << (i * 8) | 1 << (len(DRAWS) * 8))
        self.assertEqual(compress(0x1000001, 0x1010001), 0x10001)
        with self.assertRaises(ValueError):
            col.add(0)

    def test_assignment(self) -> None:
        """Only nine paired transitions are possible as placements accumulate."""
        before = Assignments.observe(0b100111000, 0b111000000)
        after = Assignments.observe(0b110111110, 0b111100100)
        self.assertEqual(before.counts(511), (3, 3, 2, 1))
        self.assertEqual(sum(before.steps(after, 511)), 9)
        with self.assertRaises(ValueError):
            after.steps(before, 511)

    def test_disjoint(self) -> None:
        """A shared penultimate spelling excludes the pair and prompts stay unpaired."""
        self.assertEqual(pairings({1: [(2, 4), (3, 4)]}), {})
        self.assertEqual(pairings({1: [(2, 4), (3, 5)]}), {2: 3, 3: 2})

    def test_page_signs(self) -> None:
        """A dense article can contain both a gain and a loss."""
        p = Panel(1)
        p.pages.extend((1, 1, 2, 3, 3, 5))
        comp = Comparison(0x000000010001, 0x000101000100)
        rows = 0x010101010101
        self.assertEqual(comp.counts(rows), (6, 2, 3, 3, 2))
        self.assertEqual(comp.signs(p, rows), (4, 1, 1, 2))
