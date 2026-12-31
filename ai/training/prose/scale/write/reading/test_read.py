# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]
"""Synthetic checks of independent displays and the four-reader control."""

from __future__ import annotations

import csv
import io
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.prose.free.reading.checks import Display
from ai.training.prose.free.reading.design import Form, Panel, Trial
from ai.training.prose.free.reading.material import Answer
from ai.training.prose.free.reading.packets import Book, arrange
from ai.training.prose.free.reading.ratings import Ratings
from ai.training.prose.free.sample import Opening
from ai.training.prose.scale.write.reading.design import (
    Drafts,
    Study,
    choose,
    eligible,
    second,
)
from ai.training.prose.scale.write.reading.run import prepare
from ai.training.prose.scale.write.reading.score import score


def repeat() -> Study:
    """Three labels share one response with two different windows."""
    q = Opening(8, 0, 0, 9)
    a = Answer(tuple(range(1, 9)), "End")
    f = Form((3,) * 9, a)
    d = Drafts(q, a, a, "a64", 1, 1)
    items = dict.fromkeys(("small", "full", "author"), f)
    trial = Trial(q, items, clean=True)
    panel = Panel("same", 1, 1, 1, [trial])
    short = Display("an unseen bird", "emerged quietly from the left bank", "open")
    long = Display(
        "an unseen bird", "emerged quietly from the left bank again .", "end"
    )
    views = {("same", q.n, k, w): v for k in items for w, v in ((6, short), (36, long))}
    pages = {short: {0}, long: {0}}
    book = Book([panel], views, [*arrange(pages, 0), *arrange(pages, 1)])
    return Study(book, second(book), {q.n: d})


class TestDesign(unittest.TestCase):
    """Exercise draw eligibility, packet binding and matched reliability."""

    def test_eligibility(self) -> None:
        """An End just after six and a continued word differ at 36 only."""
        a = Answer((1,) * 7, "End")
        q = Opening(8, 0, 0, 9)
        d = Drafts(q, a, a, "b64", 3, 5)
        self.assertTrue(eligible("same", d))
        self.assertFalse(eligible("late", d))
        b = d._replace(full=Answer((1,) * 6, "End"))
        self.assertTrue(eligible("late", b))
        self.assertFalse(eligible("same", b))
        c = d._replace(full=Answer((1,) * 5, "End"))
        self.assertFalse(eligible("late", c))
        self.assertTrue(eligible("sample", c))
        blank = d._replace(full=Answer((), "abstain"), small=Answer((), "abstain"))
        self.assertFalse(eligible("same", blank))

    def test_disjoint(self) -> None:
        """Draw order must be independent of order in the input file."""
        a = Answer((1,) * 7, "End")
        b = Answer((1,) * 8, "End")
        files = [
            Drafts(Opening(k, k, k, 1), a, a if k % 2 else b, "a64", 2, 3)
            for k in range(80)
        ]
        targets = {"sample": 6, "late": 8, "same": 12}
        first = choose(files, targets)
        second_draw = choose(files[::-1], targets)
        self.assertEqual(first, second_draw)
        self.assertEqual(len({d.q.page for g in first.values() for d in g}), 26)

    def test_binding(self) -> None:
        """Deduplicate displays and repeat the same words with distinct readers."""
        s = repeat()
        self.assertEqual(len(s.main.packets), 4)
        self.assertEqual(len(s.repeat.packets), 4)
        self.assertEqual(len({p.name for p in (*s.main.packets, *s.repeat.packets)}), 8)
        folder = Path(self.enterContext(TemporaryDirectory()))
        with redirect_stdout(io.StringIO()):
            prepare(folder, s, issue=True)
            prepare(folder, s, issue=False)
            path = folder / "packets" / (s.main.packets[0].name + ".tsv")
            path.write_text("changed", encoding="ascii")
            with self.assertRaises(ValueError):
                prepare(folder, s, issue=False)

    def test_agreement(self) -> None:
        """Disagreement on the extra pair cannot change the shared primary marks."""
        s = repeat()
        a = Ratings(dict.fromkeys(s.main.views.values(), ("22U0", "22U0")), [])
        b = Ratings(dict.fromkeys(s.repeat.views.values(), ("22U0", "02U0")), [])
        folder = Path(self.enterContext(TemporaryDirectory()))
        score(folder, s, a, b)
        with (folder / "paired.tsv").open(encoding="ascii") as f:
            rows = [
                r
                for r in csv.DictReader(f, delimiter="\t")
                if r["window"] == "36"
                and r["measure"] == "usable"
                and r["subset"] == "all"
            ]
        self.assertEqual(
            [(r["b"], r["a_only"], r["both"]) for r in rows],
            [("small", "0", "1"), ("reread", "1", "0")],
        )
