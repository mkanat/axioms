# ruff: file-ignore[pytest-unittest-assertion,pytest-unittest-raises-assertion]
"""Verify rival ballots and assignments on small independent populations."""

from __future__ import annotations

import unittest
from collections import Counter
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from ai.training.simple.mobility.direct import direct, eligible, flanks, uses
from ai.training.simple.mobility.positions import compile_reader, entries, issue
from ai.training.simple.mobility.rivals import (
    ORIGINS,
    Rival,
    Trial,
    assignments,
    ballots,
    sign,
    valid,
)
from ai.training.simple.mobility.test_controls import example
from ai.training.simple.mobility.train import encode

if TYPE_CHECKING:
    from ai.training.simple.mobility.positions import Entry
    from ai.training.simple.mobility.train import Paired, Row


def compare(
    train: list[Paired], prompts: list[Row], dictionary: list[Entry]
) -> list[Rival]:
    """Require every alternative absent on the teaching side and two on each query."""
    result = []
    for k, e in enumerate(dictionary):
        family = [alternative for alternative in dictionary if alternative.x == e.x]
        seen = []
        for a, b in train:
            i = eligible(a, e)
            if i is not None and all(eligible(a, q) == i for q in family):
                status = int(bool(uses(b, e.x))) + 2 * bool(uses(b, e.y))
                seen.append((flanks(a, i, e), status))
        for page, row in enumerate(prompts):
            i = eligible(row, e)
            if i is None or sum(eligible(row, q) == i for q in family) < 2:
                continue
            outcomes = direct(flanks(row, i, e), seen)
            counts = []
            for name in ORIGINS:
                s = outcomes[name]
                counts.extend((s.y, s.neither + s.y, s.total))
            result.append(Rival(k, page, i, tuple(counts)))
    return result


def trial(page: int, preferred: int, votes: tuple[int, int]) -> Trial:
    """Construct a question with two denominators shared by both offers."""
    offers = {
        k: Rival(k, page, 3, (4 - k, 11, 12, n, 2 + page, 9 - page))
        for k, n in enumerate(votes)
    }
    return Trial(offers[preferred], offers)


class TestRivals(unittest.TestCase):
    """Keep assignment, occupancy, denominator and abstention rules distinct."""

    def test_ballots(self) -> None:
        """Compare all short prompts against the direct count for each competing X."""
        folder = Path(self.enterContext(TemporaryDirectory()))
        program = compile_reader(folder)
        examples = (
            ("a", "b"),
            ("p a q", "b c"),
            ("q a p", "a"),
            ("a a", "c"),
            ("p a a q", "b b"),
            ("a a a", "b"),
            ("q a d", "d"),
            ("p a q", "a b"),
            ("p q a", "p q"),
            ("a q", "b b"),
            ("b p a", "b"),
            ("d a a", "c d"),
        )
        pairs: list[Paired] = [
            (tuple(a.split()), tuple(b.split())) for a, b in examples
        ]
        encode(pairs, folder)
        table = folder / "table"
        table.write_text(
            "a\tb\t1\t3\na\tc\t2\t5\na\td\t3\t3\na a\tb b\t1\t3\n"
            "a a\tc\t2\t4\na a\td\t1\t3\nd\ta\t1\t3\nd\tc\t1\t3\np\tb\t1\t3\n",
            encoding="utf-8",
        )
        prompts: list[Row] = [p for n in range(5) for p in product("abcdpq", repeat=n)]
        questions, result = folder / "query", folder / "offers.bin"
        questions.write_text(
            "".join(" ".join(p) + "\n" for p in prompts), encoding="utf-8"
        )
        issue(program, folder, table, (questions, result), rivals=True)
        actual = list(ballots(result))
        self.assertEqual(actual, compare(pairs, prompts, entries(table)))
        self.assertEqual({r.k for r in actual}, set(range(8)))
        self.assertTrue(all(not any(r.counts) for r in actual if r.k >= 6))

    def test_populations(self) -> None:
        """Keep blank, both, retained, unoffered and single responses separate."""
        folder = Path(self.enterContext(TemporaryDirectory()))
        table = folder / "choices"
        table.write_text("a\tb\t1\t3\na\tc\t2\t4\na\td s\t3\t3\n", encoding="utf-8")
        dictionary = entries(table)
        texts = ("", "b a", "b c", "e", "b", "d s", "c", "d s", "c")
        rows = [example("a", y)._replace(order=bytes([i])) for i, y in enumerate(texts)]
        ballots_by_page = [
            Rival(k, i, 0, ())
            for i in range(len(rows))
            for k in range(3)
            if (i, k) != (4, 2)
        ]
        counts: Counter[str] = Counter()
        ready = valid(ballots_by_page, dictionary, rows, counts)
        self.assertEqual(
            counts,
            {
                "questions": 26,
                "active": 9,
                "blank": 1,
                "kept": 1,
                "many": 1,
                "none": 1,
                "one": 5,
            },
        )
        answers = [
            (a.chosen.row, b.chosen.row) for a, b in assignments(ready, dictionary)
        ]
        self.assertEqual(answers, [(4, 6), (5, 8)])

    def test_shares(self) -> None:
        """Test both denominators including ties, disfavored answers and absent evidence."""
        a = trial(0, 0, (2, 1))
        b = trial(1, 1, (2, 1))
        self.assertEqual(sign(a, b, 0, 1), 0)
        self.assertEqual(sign(a, b, 1, 1), 1)
        self.assertEqual(sign(a, b, 1, 2), -1)
        c = trial(2, 1, (2, 0))
        self.assertEqual(sign(a, c, 1, 1), 0)
        blank = {k: r._replace(counts=(0,) * 6) for k, r in b.offers.items()}
        self.assertEqual(sign(a, Trial(blank[1], blank), 1, 1), 2)
        with self.assertRaises(ValueError):
            sign(a, Trial(b.chosen, blank), 1, 1)
