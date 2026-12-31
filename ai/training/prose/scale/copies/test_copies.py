# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]
"""Check order, article labels, activation of support tests and short answers."""

from __future__ import annotations

import filecmp
import io
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.completion.index import build
from ai.training.prose.prepare import page_rows
from ai.training.prose.scale.copies.demo import PROMPTS, compute, material
from ai.training.prose.scale.copies.prepare import duplicate
from ai.training.prose.scale.copies.report import Tally
from ai.training.prose.scale.copies.run import ANSWER, MISSING, decode, encode


class Copies(unittest.TestCase):
    """Challenge the copy controls without downloading any English."""

    def test_artificial(self) -> None:
        """Repetition alone can change proposals through three different checks."""
        base = Path(self.enterContext(TemporaryDirectory()))
        cases = compute(base)
        station, terminal, opening, road = (cases[k] for k in PROMPTS)
        self.assertEqual(station["same8"].info.whole, 17)
        self.assertEqual(station["new8"].info.whole, 27)
        self.assertEqual(
            station["same8"].replies["text"], "orzel was closed to visitors ."
        )
        self.assertEqual(
            station["new8"].replies["text"], "new keled was closed to visitors"
        )
        self.assertEqual(terminal["new64"].info.sites, 320)
        self.assertEqual(
            terminal["same8"].replies["text"], "lake rivul reopened for travelers ."
        )
        self.assertEqual(
            terminal["same64"].replies["text"], "daran reopened for travelers . <End>"
        )
        self.assertEqual(opening["once"].replies["three"], "each morning . <End>")
        self.assertEqual(opening["same8"].replies["three"], "each morning . <End>")
        self.assertEqual(opening["new8"].replies["three"], "at sunset . <End>")
        self.assertEqual(road["once"].replies["text"], "lakes . <End>")
        self.assertEqual(road["same8"].replies["text"], "forest . <End>")
        for group in cases.values():
            for method in (
                "earliest",
                "one",
                "short_one",
                "history",
                "one_col",
                "short_one_col",
            ):
                self.assertEqual(len({q.replies[method] for q in group.values()}), 1)

    def test_stable(self) -> None:
        """Compare projecting copies to indexing all their words afresh."""
        dest = Path(self.enterContext(TemporaryDirectory()))
        source = dest / "training"
        material(source)
        duplicate(source, dest, 8)
        path = source / "links"
        lines = (path / "train.txt").read_bytes().splitlines(keepends=True)
        rows = dest / "again.txt"
        with (
            (path / "train.pages").open(encoding="utf-8") as pages,
            rows.open("wb") as out,
        ):
            n = 0
            for _, _, k in page_rows(pages):
                out.writelines(lines[n : n + k] * 8)
                n += k
        with redirect_stdout(io.StringIO()):
            build(rows, dest / "rebuilt")
        for name in ("text", "starts", "words", "positions", "counts"):
            same = dest / "same8/links/index" / name
            self.assertTrue(same.samefile(dest / "new8/links/index" / name))
            self.assertTrue(filecmp.cmp(same, dest / "rebuilt" / name, shallow=False))
        self.assertFalse(
            filecmp.cmp(
                dest / "same8/prose/train/pages",
                dest / "new8/prose/train/pages",
                shallow=False,
            )
        )

    def test_ledger(self) -> None:
        """Abstention, immediate End and all six real positions remain distinct."""
        for xs in ((), (0,), (1, 0), (1, 2, 3, 4, 5, 0), (1, 2, 3, 4, 5, 6)):
            self.assertEqual(decode(ANSWER.unpack(encode(xs))), xs)
        with self.assertRaises(ValueError):
            encode((1,))
        with self.assertRaises(ValueError):
            decode((1, 0, 2, 0, 0, 0))
        with self.assertRaises(ValueError):
            decode((1, MISSING, 2, 0, 0, 0))

    def test_scores(self) -> None:
        """An exact ending at six positions can use only five real Masses."""
        c = Tally()
        c.add((1, 2, 3, 4, 5, 0), (), (1, 2, 3, 4, 5, 0))
        c.add((0,), (0,), ())
        c.add((1, 2, 3, 4, 5, 6), (1, 2, 3, 4, 5, 6), (1, 2, 3, 4, 5, 0))
        self.assertEqual((c.gained_next, c.lost_next, c.changes_next), (1, 1, 2))
        self.assertEqual((c.gained_through, c.lost_through, c.changes), (1, 2, 3))
        self.assertEqual((c.sixes, c.gained_six, c.lost_six), (1, 0, 1))
