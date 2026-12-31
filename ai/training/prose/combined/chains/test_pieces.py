# ruff: file-ignore[pytest-unittest-assertion]
"""Check training and supplied candidates for one changed Mass, including both edges."""

from __future__ import annotations

import subprocess
import unittest
from itertools import accumulate
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.prose.combined.chains.pieces import QUERY
from ai.training.prose.combined.chains.run import records
from ai.training.prose.combined.chains.test_chains import save
from ai.training.prose.run import compile_program

TARGET = tuple(range(1, 13))


def changed(i: int) -> tuple[int, ...]:
    """Replace one of the twelve positions by Mass 13."""
    return (*TARGET[:i], 13, *TARGET[i + 1 :])


def training(root: Path) -> None:
    """Allow every single replacement except a misleading zero at the paragraph break."""
    index = root / "links/index"
    text = [0, 0]
    for j in range(12):
        if j == 5:
            text.extend((*TARGET[:5], 0, *TARGET[6:], 0))
        else:
            text.extend((*changed(j), 0))
    entries = [[] for _ in range(14)]
    for i, w in enumerate(text):
        if w:
            entries[w].append(i)
    for sites in entries:
        sites.sort(key=lambda p: (text[p - 1], text[p - 2] if text[p - 1] else 0))
    save(index / "text", text)
    save(index / "counts", accumulate(map(len, entries), initial=0))
    save(index / "positions", (p for group in entries for p in group))


def data(root: Path) -> None:
    """Ask for a known sequence and versions with an unseen first or last word."""
    earlier = (changed(0), changed(11))
    rows = (
        *earlier,
        changed(3) + TARGET,
        (99, *TARGET[:11], 99),
        (99, 99, *TARGET[1:]),
    )
    text = [0, 0]
    starts = [2]
    widths: list[int] = []
    for row in rows:
        text.extend((*row, 0))
        starts.append(len(text))
        for j in range(len(row)):
            width = 0
            for h in range(1, j + 2):
                candidate = row[j - h + 1 : j + 1]
                if not any(
                    candidate == changed(gap)[p : p + h]
                    for gap in range(12)
                    if gap != 5
                    for p in range(13 - h)
                ):
                    break
                width = h
            widths.append(width)
    folder = root / "prose"
    save(folder / "dev/starts", starts)
    save(folder / "dev/pages", (0, 0, 0, 1, 2))
    save(folder / "dev/text", text)
    save(
        folder / "literal/dev.one",
        (value for w in widths for value in (w, 0, 0, 0, 0, 0, 0, 0)),
    )
    sixes = [0] * len(widths)
    for n in (35, 48):
        sixes[n] = 2 + 11 * 13
    for n in (35, 61):
        sixes[n + 6] = 2 + 6
    save(folder / "overlap/dev.six", sixes)
    (root / "queries").write_bytes(
        QUERY.pack(35, 2, 12, 12) + QUERY.pack(48, 3, 1, 12) + QUERY.pack(61, 4, 1, 12)
    )


class TestPieces(unittest.TestCase):
    """Check every returned position mask against the constructed sources."""

    def test_templates(self) -> None:
        """Confirm both searching and direct enumeration, ignoring a shifted End."""
        with TemporaryDirectory() as folder:
            root = Path(folder)
            training(root)
            data(root)
            program = compile_program("combined/chains/pieces", root)
            subprocess.run(
                [program, root, "dev", "pilot", root / "queries", root / "out"],
                check=True,
                capture_output=True,
            )
            rows = list(records(root / "out"))
            self.assertEqual([int(r["T"]) for r in rows], [4095 - 32, 2048, 1])
            self.assertEqual([int(r["E"]) for r in rows], [2049, 0, 0])
            self.assertEqual([int(r["P"]) for r in rows], [8, 0, 0])
            for r in rows:
                self.assertEqual(int(r["parts"]), 2)
                self.assertEqual(int(r["largest"]), 11)
