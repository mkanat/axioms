# ruff: file-ignore[pytest-unittest-assertion,pytest-unittest-raises-assertion]
"""Check large-panel selection and recount on synthetic paragraphs."""

from __future__ import annotations

import hashlib
import unittest
from pathlib import Path
from struct import pack
from tempfile import TemporaryDirectory

from ai.training.prose.joint.shapes.check.cells import count, prepare
from ai.training.prose.joint.shapes.check.origins import Positions, ballot
from ai.training.prose.joint.shapes.check.replay import (
    CHOICES,
    EVIDENCE,
    FRAME,
    OPTION,
)
from ai.training.prose.joint.shapes.check.sample import (
    SIZE,
    WORK,
    Panel,
    Tie,
    audit,
    recorded,
    scan,
)

VISIBLE = (1, 2, 3, 4, 5)
END = 0


class Sampling(unittest.TestCase):
    """Test the panel and the audit even where output is malformed."""

    def test_panel(self) -> None:
        """Hash sampling is independent of input order."""
        requests = range(211)
        wanted = sorted(
            requests,
            key=lambda i: hashlib.sha256(f"shape-check-v1/{i}".encode()).hexdigest(),
        )[:SIZE]
        for source in (iter(requests), reversed(requests)):
            panel = Panel()
            for i in source:
                panel.add(Tie(i, VISIBLE, (5, 0), (3, 5), (2, 2), [], ()))
            self.assertEqual(panel.seen, len(requests))
            self.assertEqual({t.request for _, t in panel.selected}, set(wanted))

    def test_visible(self) -> None:
        """Changing later words leaves both short and long prompts unchanged."""
        (WORK / "check").mkdir(parents=True, exist_ok=True)
        with TemporaryDirectory(dir=WORK / "check") as tmp:
            folder = Path(tmp)
            (folder / "starts").write_bytes(pack("<3I", 2, 6, 14))
            (folder / "pages").write_bytes(pack("<2I", 0, 1))
            for future in (5, 8):
                words = (0, 0, 1, future, future, 0, 6, 7, 1, 2, 3, 4, future, 0)
                (folder / "text").write_bytes(pack("<14I", *words))
                target = Positions(folder, pilot=True)
                self.assertEqual(target.n, 10)
                self.assertEqual(
                    target.visible({0, 3, 8}), {0: (1,), 3: (6,), 8: (7, 1, 2, 3, 4)}
                )
                sampled = Positions(folder, pilot=False)
                self.assertEqual(sampled.controls(3), {0, 1, 2})

    def test_witness(self) -> None:
        """Select tied candidates in first occurrence order before later columns."""
        sites = [
            (2, 8, 9, 0, 0, 0, 0),
            (6, 7, 0, 0, 0, 0, 0),
            (9, 8, 10, 3, 0, 0, 0),
            (14, 8, 10, 4, 0, 0, 0),
            (20, 7, 0, 0, 0, 0, 0),
            (23, 7, 0, 0, 0, 0, 0),
        ]
        self.assertEqual(ballot(sites), ((8, 7), (9, 6)))
        self.assertEqual(ballot(sites[:-1]), ((), ()))

    def test_archive(self) -> None:
        """Isolate three classes of inconsistency in a recorded tie."""
        (WORK / "check").mkdir(parents=True, exist_ok=True)
        with TemporaryDirectory(dir=WORK / "check") as tmp:
            folder = Path(tmp)
            (folder / "frames").write_bytes(FRAME.pack(1, 0, 2, *VISIBLE))
            options = OPTION.pack(1, 3) + OPTION.pack(0, 5)
            (folder / "options").write_bytes(options)
            row = EVIDENCE.pack(1, *(0,) * 29, 1, *(0,) * 14)
            (folder / "evidence").write_bytes(row + row)
            (folder / "choices").write_bytes(CHOICES.pack(*(0,) * 17))
            offsets = memoryview(pack("<3I", 0, 0, 2)).cast("I")
            (t,) = recorded(folder, offsets, 2)
            audit(t)
            with self.assertRaisesRegex(ValueError, "rank"):
                audit(t._replace(decisions=(1,) * 17))
            bad = t.cells[0]._replace(joint=(1,) * 10)
            with self.assertRaisesRegex(ValueError, "Triple"):
                audit(t._replace(cells=[bad, t.cells[1]]))
            (folder / "options").write_bytes(options + b"\0")
            with self.assertRaisesRegex(ValueError, "extra"):
                list(recorded(folder, offsets, 2))

    def test_scan(self) -> None:
        """Place a complete matching phrase across a block boundary and repeat a word."""
        rows = [(1, 2, 3, 4, 5, 6), (1,), (6,), (2, 1, 2, 1, 2), (1,), (1,)]
        questions = [
            (visible, y)
            for visible in (VISIBLE, (2, 1, 2, 1, 2), (8, 1, 1, 1, 1))
            for y in (END, 1, 2, 6)
        ]
        expected = prepare(questions)
        actual = prepare(questions)
        count(rows, expected)
        # Pad with an unrelated paragraph ending three places before the block.
        # It contributes one additional End to global frequency.
        (WORK / "check").mkdir(parents=True, exist_ok=True)
        with TemporaryDirectory(dir=WORK / "check") as tmp:
            folder = Path(tmp)
            with (folder / "text").open("wb") as text:
                text.write(pack("<2I", 0, 0))
                text.write(pack("<I", 7) * (2**20 - 6))
                text.write(pack("<I", END))
                for row in rows:
                    text.write(pack(f"<{len(row) + 1}I", *row, END))
            frequency, origins = scan(
                folder, 8, actual, {0: VISIBLE, 1: (8, 8, 8, 8, 1)}
            )
        self.assertEqual(origins[0], ((), ()))
        self.assertEqual(origins[1], ((2, 0), (2**20 - 3, 2**20 + 4)))
        self.assertEqual(frequency, {0: 7, 1: 6, 2: 4, 6: 2})
        self.assertEqual(actual, expected)
