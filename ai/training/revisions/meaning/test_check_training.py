# ruff: file-ignore[pytest-unittest-assertion,pytest-unittest-raises-assertion]
"""Exercise asymmetric tables, deliberate corruption and tie cases in the audit."""

from __future__ import annotations

from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import override
from unittest import TestCase

from ai.training.revisions.meaning import check_training as audit
from ai.training.revisions.meaning.check_matrix import occupied
from ai.training.revisions.meaning.evidence import (
    NA,
    POSITIONS,
    SIZES,
    Arc,
    Pathway,
    choices,
)
from ai.training.revisions.meaning.positions import DISTINCT, LOWER, ROW

FLAGS = 1 | DISTINCT
FRAME = (10, 11, 12, 13)
WORDS = ["", "river", "stone", "plant"]


def fixture(folder: Path) -> None:
    """Make a one-way path from river through plant to stone with four pages."""
    (folder / "centers").write_text("\n".join(WORDS) + "\n", encoding="utf-8")
    events = [(10, 1, 3), (10, 3, 1), (20, 1, 3), (30, 3, 2), (40, 3, 2)]
    (folder / "edits").write_bytes(
        b"".join(
            ROW.pack(p, x, y, *FRAME, FLAGS | LOWER, i)
            for i, (p, x, y) in enumerate(events)
        )
    )
    direct = [
        Arc(1, 3, FLAGS, 2, 3, 2, 1, 0, 0, 2, 1, 1, 0, 2, 0, 0, 1),
        Arc(2, 3, FLAGS, 2, 2, 0, 2, 0, 0, 2, 1, 1, 0, 2, 0, NA, 3),
    ]
    path = Pathway(1, 2, FLAGS, 1, 2, 1, 0, 0, 1, 1, 0, 3)
    frames: list[dict[int, tuple[int, int, int, int]]] = [
        {},
        {101: FRAME, 102: (9, 10, 11, 12)},
        {102: (9, 6, 7, 8)},
        {103: FRAME},
    ]
    start = 0
    with (
        (folder / "ranges").open("wb") as counts,
        (folder / "samples").open("wb") as sample,
    ):
        for frame in frames:
            counts.write(audit.RANGE.pack(start, len(frame)))
            start += len(frame)
            for page, words in frame.items():
                sample.write(audit.SAMPLE.pack(page, *words))
        counts.write(audit.RANGE.pack(start, 0))
    for kind, rows in (("arcs", direct), ("pathways", [path])):
        with (
            (folder / kind).open("wb") as records,
            (folder / (kind + ".positions")).open("wb") as usage,
        ):
            for row in rows:
                records.write(SIZES[kind].pack(*row))
                usage.write(POSITIONS.pack(*occupied(frames[row.x], frames[row.y])))
        choices(folder, kind)


def damage(path: Path, integer: int) -> None:
    """Change one low-order byte in a private temporary test fixture."""
    data = bytearray(path.read_bytes())
    data[integer * 4] ^= 1
    path.write_bytes(data)


class AuditTest(TestCase):
    """Verify detection of asymmetric field, sample, direction and decision errors."""

    @override
    def setUp(self) -> None:
        """Allocate fresh, non-overlapping observations for each test."""
        scratch = TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.folder = Path(scratch.name)
        fixture(self.folder)
        self.buffer = StringIO()
        self.enterContext(redirect_stdout(self.buffer))

    def test_all(self) -> None:
        """Reconstructed counts distinguish directional and reciprocal votes."""
        audit.links(self.folder)
        audit.usage(self.folder)
        audit.choices(self.folder)
        result = self.buffer.getvalue().splitlines()
        self.assertIn("direct 2 0 1 1 0 1 1", result)
        self.assertIn("indirect 1 1 0 0 0 0 0", result)

    def test_unrecorded_reverse(self) -> None:
        """Corrupt the reverse witness count without changing any source spelling."""
        damage(self.folder / "arcs", 6)
        with self.assertRaises(ValueError):
            audit.links(self.folder)

    def test_indirect(self) -> None:
        """A direction observed through a third spelling cannot be read backwards."""
        damage(self.folder / "pathways", 5)
        with self.assertRaises(ValueError):
            audit.links(self.folder)

    def test_overlap(self) -> None:
        """The common ordinary article of the endpoints must be removed."""
        damage(self.folder / "pathways.positions", 0)
        with self.assertRaises(ValueError):
            audit.usage(self.folder)

    def test_support(self) -> None:
        """Keep direction when the candidate lookup flips the underlying pair."""
        damage(self.folder / "pathways.scores", 3 + 2)
        with self.assertRaisesRegex(ValueError, "Support disagreement"):
            audit.choices(self.folder)

    def test_abstention(self) -> None:
        """A positive tie and unanimous absence both require abstention."""
        rows: list[audit.Ballot] = [
            (1, 3, FLAGS, (4, 2, 0, 7)),
            (1, 2, FLAGS, (1, 2, 0, 8)),
        ]
        self.assertEqual(audit.winners(rows), (3, 0, 0, 2))
        damage(self.folder / "arcs.choices", 3)
        with self.assertRaises(ValueError):
            audit.choices(self.folder)
