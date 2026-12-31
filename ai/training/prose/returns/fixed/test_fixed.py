# ruff: file-ignore[pytest-unittest-assertion]
"""Compare direct, shared and row-by-row tests of the same placement."""

from __future__ import annotations

import io
import subprocess
import unittest
from array import array
from contextlib import redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.completion.index import build
from ai.training.prose.prepare import encoded, letters, vocabulary
from ai.training.prose.returns.fixed import batch, run
from ai.training.prose.returns.fixed.live import Counts
from ai.training.prose.run import compile_program


def source(base: Path) -> None:
    """Use a very common triple and a multiword return at the end of a paragraph."""
    locations = [
        (0, "white cedar grows next to the white cedar"),
        (0, "next to the silver birch"),
        (1, "silver birch grows next to the white cedar"),
        (1, "white cedar grows next to the white cedar"),
        (2, "next to the white cedar"),
        (3, "next to the white cedar"),
        (4, "silver birch grows next to the silver birch"),
        (5, "next to the"),
        (6, "white cedar next to the old white cedar"),
        (6, "next to the white cedar"),
        *((6, "next to the") for _ in range(130)),
        (7, " ".join(["it"] * 80000)),
    ]
    raw = base / "lines"
    raw.write_text("".join(line + "\n" for _, line in locations), encoding="utf-8")
    index = base / "links" / "index"
    with redirect_stdout(io.StringIO()):
        build(raw, index)
    train = base / "prose" / "train"
    train.mkdir(parents=True)
    (train / "pages").write_bytes(array("I", (p for p, _ in locations)).tobytes())
    labels = vocabulary(index)
    letters(labels, train / "letters")
    path = base / "prose" / "returns"
    path.mkdir()
    subprocess.run(
        [compile_program("returns/previous", base), base],
        check=True,
        capture_output=True,
    )
    dev = base / "prose" / "dev"
    dev.mkdir()
    encoded(
        ["silver birch grows next to the", "redwood grows next to the"], labels, dev
    )
    letters(labels, dev / "letters")
    output = bytearray()
    for n, width in ((5, 2), (10, 1)):
        # The two origins are 2 (white) and 7 (the). Keep the sixes compact.
        x = ("silver", "birch") if width == 2 else ("redwood",)
        ids = [labels[w] for w in x]
        six = [*ids, *([0] * (6 - width))]
        old = [labels["white"], labels["cedar"], 0, 0, 0, 0]
        output.extend(
            run.RESULT.pack(n, 7, 0, 2, 0, 1, width, 2, 0, 3, 1, 1, 1, *six, *old, *six)
        )
    for mode in run.MODE.values():
        (path / f"dev.one.{mode}").write_bytes(output)


class TestFixed(unittest.TestCase):
    """Capture threshold, overlap and article exclusion behavior."""

    def test_majority(self) -> None:
        """Test equality at each strict bound."""
        self.assertTrue(Counts(5, 3, 3, 0, 2).retain())
        self.assertFalse(Counts(6, 3, 3, 0, 0).retain())
        self.assertFalse(Counts(5, 3, 3, 0, 3).retain())
        self.assertFalse(Counts(3, 3, 2, 2, 0).retain())

    def test_counts(self) -> None:
        """An article can contribute once in each of several distinct sets."""
        with TemporaryDirectory() as folder, redirect_stdout(io.StringIO()):
            base = Path(folder)
            source(base)
            run.run(base, "dev", list(run.MODE))
            rows = list(run.ballots(base, "dev", "whole"))
            self.assertEqual(
                [r.counts for r in rows], [Counts(6, 4, 4, 1, 1), Counts(6, 4, 4, 1, 0)]
            )
            for r in rows:
                self.assertTrue(r.counts.retain())
            # Frequency of the new recipient was zero at training time.
            self.assertEqual(rows[1].extra[-1], 0)
            self.assertEqual(rows[0].extra[10], 1)
            self.assertEqual(rows[1].extra[10], 0)
            batch.run(base, "dev", compare=True)
            run.replay(base, "dev", "whole", 1)
