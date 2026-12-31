# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]
"""Test whole-article bounds, continuation opportunities and control groups."""

from __future__ import annotations

import unittest
from itertools import combinations, product
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from ai.training.corpus.simple.ambiguity import flags
from ai.training.corpus.simple.positions import (
    components,
    directions,
    inspect_answers,
    question,
)
from ai.training.corpus.simple.scale import (
    Page,
    block,
    compare,
    increasing,
    issue,
    pages,
    score,
    swaps,
)

if TYPE_CHECKING:
    from ai.training.corpus.simple.scale import Row


def row(words: str) -> Row:
    """Split invented examples exactly at token boundaries."""
    return tuple(words.encode().split())


def subsequences(x: Row) -> set[Row]:
    """Enumerate all ordered selections for an independent small-case check."""
    return {c for n in range(len(x) + 1) for c in combinations(x, n)}


class Tests(unittest.TestCase):
    """Exercise the order bounds independently of the window checks."""

    def test_order(self) -> None:
        """Compare with literal enumeration of every pair of short binary rows."""
        choices = [c for n in range(6) for c in product((b"a", b"b"), repeat=n)]
        gold = {c: subsequences(c) for c in choices}
        for a in choices:
            for b in choices:
                self.assertEqual(increasing(a, b), max(map(len, gold[a] & gold[b])))

    def test_supply(self) -> None:
        """Multiplicity and order impose distinct restrictions across paragraphs."""
        record = score((row("a b"), row("a")), row("a a b b"))
        self.assertEqual(record.totals["available"], 3)
        self.assertEqual(record.totals["ordered"], 2)
        self.assertEqual(record.totals["complete"], 0)
        self.assertEqual(record.correct, set())

    def test_answer(self) -> None:
        """A short row or conflicting completion vetoes agreement anywhere else."""
        answer = row("a b c d e f g h")
        prompt = answer[:2]
        self.assertEqual(issue((answer, answer)).answers[prompt], answer[2:])
        self.assertIsNone(issue((answer, prompt)).answers[prompt])
        self.assertIsNone(issue((prompt, answer)).answers[prompt])
        self.assertIsNone(issue((answer, (*answer[:-1], b"i"), answer)).answers[prompt])
        self.assertEqual(score((answer,), answer).correct, {2})
        self.assertEqual(score((answer[:2], answer[2:]), answer).totals["anywhere"], 1)
        self.assertEqual(score((answer[:2], answer[2:]), answer).totals["attached"], 0)
        self.assertEqual(score((answer[:4], answer[4:]), answer).totals["anywhere"], 0)
        self.assertEqual(score((answer,), answer[:-1]).totals["answered"], 0)

    def test_control(self) -> None:
        """Use only the whole exchange for the secondary comparison."""
        x = row("a b c d e f g h")
        r = Page(2, x, row("q"), (x,), screened=True)
        s = Page(1, x, x, (), screened=False)
        t = Page(0, x, row("z"), (row("y"),), screened=True)
        self.assertEqual([a.ordinal for a in next(swaps([r, s, t]))], [1, 0, 2])
        self.assertEqual([len(g) for g in swaps([s, t, r, r, s])], [2, 3])
        with self.assertRaises(ValueError):
            list(swaps([s]))
        items = compare([r, s])
        self.assertEqual(items["screened"]["pages"], 0)
        self.assertEqual(items["all"]["gained"], 1)
        self.assertEqual(items["all"]["full_correct"], 2)
        self.assertEqual(items["all"]["swap_correct"], 1)
        self.assertEqual(items["all"]["correct_win"], 1)
        self.assertEqual(block([s._replace(later=(x[:2],)), r])["lost"], 1)

    def test_join(self) -> None:
        """Keep order and duplicate status separate from the proposed continuation."""
        fields = {
            "en.txt": "A B\nB A\n",
            "simple.txt": "b D\nC A\n",
            "spans": "0\t2\n2\t3\n",
            "overlap": "-\t-\t-\t-\t-\t0\t0\t1\t1\n" * 2,
            "marks": "0\n1\n",
            "legacy": "0\n0\n",
            "simple.all": "b D\nB A\nC A\n",
        }
        with TemporaryDirectory() as directory:
            d = Path(directory)
            for name, content in fields.items():
                (d / f"dev.{name}").write_text(content, encoding="ascii")
            x, y = pages(d, "dev")
            self.assertEqual(
                x, Page(0, row("a b"), row("b d"), (row("b a"),), screened=True)
            )
            self.assertFalse(y.screened)
            (d / "dev.simple.all").write_text("b D\nB A\nC A\nx\n", encoding="ascii")
            with self.assertRaises(ValueError):
                pages(d, "dev")

    def test_rival(self) -> None:
        """Missing and changed QIDs cannot certify that a rival lacks the flag."""
        rows = ["\n", "1\tQ1\tfoo\n", "2\tQ3\tfoo\n", "3\tQ4\tfoo\n", "4\tQ5\tfoo\n"]
        support = {1: (1, 1), 2: (3, 0), 3: (99, 1), 4: (0, 0)}
        self.assertEqual(list(flags(rows, support)), ["", "1", "0", "-", "-"])

    def test_nearest(self) -> None:
        """A veto on the nearest row cannot fall through to a more distant row."""
        x, y = row("a b c d e f g h"), row("a b i j k l m n")
        data = directions((x, y))
        counts, hits = inspect_answers(data, x)
        self.assertEqual(hits, set())
        self.assertEqual(counts["differ_first_correct"], 1)
        self.assertEqual(counts["differ_last_correct"], 0)
        self.assertEqual(counts["additional_correct"], 1)
        self.assertIsNone(directions((x[:2], x, y)).first[x[:2]])
        self.assertIsNone(directions((x, y, x[:2])).last[x[:2]])
        self.assertEqual(directions((x, x)).whole[x[:2]], x[2:])

    def test_overlap(self) -> None:
        """Keep adjacency separate, with chains of genuine overlaps merged."""
        self.assertEqual(
            components({2, 12, 18}, {7, 24}),
            [(True, True), (True, False), (False, True)],
        )
        self.assertEqual(components(set(), set()), [])
        x = row("a b c d e f g h i j k l m n")
        p = Page(1, x, (), (x,), screened=True)
        other = Page(2, x, (), (), screened=True)
        c = question(p, other)
        self.assertEqual((c["full_whole_correct"], c["full_disjoint_correct"]), (7, 2))
        self.assertEqual((c["full_passages"], c["swap_passages"]), (1, 0))
