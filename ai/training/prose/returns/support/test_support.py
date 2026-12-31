# ruff: file-ignore[pytest-unittest-assertion]
"""Exercise agreement of two placements independently of spelling the reply."""

from __future__ import annotations

import subprocess
import unittest
from pathlib import Path
from struct import Struct
from tempfile import TemporaryDirectory
from typing import NamedTuple

from ai.training.prose.returns.fixed.run import LEDGER, MODE, RESULT
from ai.training.prose.returns.test_controls import save, six
from ai.training.prose.returns.test_returns import PAIR
from ai.training.prose.run import compile_program

REPORT = Struct("<6I")


class Example(NamedTuple):
    """Each site permits one proposed exchange, starting at the given offset."""

    page: int = 1
    y: tuple[int, ...] = (21, 22)
    x: int = 3
    w: int = 2
    h: int = 1
    flags: int = 0
    end: int = 41


def fixture(root: Path) -> tuple[list[tuple[int, ...]], list[int]]:
    """Hand count both sorts of corroboration on small tables."""
    sites = [
        # Two articles, only one Y.
        ([Example(), Example(2)], (2, 1, 2, 1, 0), False),
        # Different Y on one page.
        ([Example(), Example(y=(21, 23))], (2, 2, 2, 2, 0), False),
        # Two independent differences, neither held by the same challenger.
        ([Example(), Example(y=(21, 23)), Example(2)], (3, 3, 3, 3, 0), True),
        # Disagree after returning X to the same position.
        ([Example(), Example(2, (21, 23), end=42)], (1, 0, 2, 3, 0), True),
        # The distinguishing word of Y lies beyond the horizon.
        ([Example(h=5), Example(2, (21, 23), h=5)], (2, 3, 2, 3, 0), True),
        # Likewise for the distinguishing position of X. Same vote,
        # different complete placement.
        ([Example(h=5), Example(2, (21, 23), w=3, h=5)], (2, 3, 1, 0, 0), False),
        # Different return positions for the same earlier X.
        ([Example(), Example(2, (30,), h=2)], (1, 0, 1, 0, 1), False),
        # Different earlier positions.
        ([Example(), Example(2, (30,), x=1)], (1, 0, 1, 0, 0), False),
        ([Example(flags=1)], (1, 0, 1, 0, 0), True),
        ([Example(flags=2)], (1, 0, 1, 0, 0), True),
        ([Example(w=1, flags=1)], (1, 0, 1, 0, 0), False),
        ([Example(w=1, flags=2)], (1, 0, 1, 0, 0), False),
        ([Example(w=1, flags=3)], (1, 0, 1, 0, 0), True),
    ]
    words = [0, 0]
    starts = [2]
    pages = []
    pairs = bytearray()
    receipts = bytearray()
    expected: list[tuple[int, ...]] = []
    approved = []
    for i, (items, row, selected) in enumerate(sites):
        expected.append((i, *row))
        if selected:
            approved.append(i)
        for j, d in enumerate(items):
            pages.append(3 * i + d.page)
            y = len(words)
            words.extend((*d.y, 7, 8, 9))
            p = len(words) - 1
            tail = (4,) * d.h
            words.extend((*tail, *d.y, d.end, 0))
            starts.append(len(words))
            pair = (i, p, d.x, y, 1, 1, d.w, len(d.y), d.h, d.flags)
            pairs.extend(PAIR.pack(*pair))
            if not j:
                changed = six((*tail, *range(51, 51 + d.w), d.end))
                raw = six((*tail, *d.y, d.end))
                receipts.extend(
                    RESULT.pack(*pair, len(items), row[0], 1, *changed, *raw, *changed)
                )

    save(root / "links" / "index" / "text", words)
    save(root / "links" / "index" / "starts", starts)
    save(root / "prose" / "train" / "pages", pages)
    dest = root / "prose" / "returns"
    dest.mkdir(parents=True, exist_ok=True)
    (dest / "dev.one.pairs").write_bytes(pairs)
    for method in MODE.values():
        (dest / f"dev.one.{method}").write_bytes(receipts)
    return expected, approved


class TestSupport(unittest.TestCase):
    """Read and write decisions without supplying an author or any later text."""

    def test_placement(self) -> None:
        """A matching truncated vote need not be a matching placement or vice versa."""
        with TemporaryDirectory() as folder:
            base = Path(folder)
            expected, approved = fixture(base)
            observe = compile_program("returns/support/observe", base)
            issue = compile_program("returns/support/issue", base)
            a, b = base / "a", base / "b"
            subprocess.run(
                [observe, base, "dev", a, b], check=True, capture_output=True
            )
            self.assertEqual(a.read_bytes(), b.read_bytes())
            self.assertEqual(list(REPORT.iter_unpack(a.read_bytes())), expected)
            written = base / "out"
            subprocess.run(
                [issue, base, "dev", "all", a, written], check=True, capture_output=True
            )
            self.assertEqual(
                [r[0] for r in LEDGER.iter_unpack(written.read_bytes())], approved
            )
