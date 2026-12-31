# ruff: file-ignore[pytest-unittest-assertion]
"""Validate anonymous recognition with small exact counts and interchanged alternatives."""

from __future__ import annotations

import unittest
from typing import TYPE_CHECKING

from ai.training.prose.prompts.masked import Gold, Problem
from ai.training.prose.prompts.observe import COLUMNS
from ai.training.prose.prompts.rank import Measurements, choose
from ai.training.prose.prompts.recognition import evaluate

if TYPE_CHECKING:
    from ai.training.prose.prompts.observe import Cells, Matrix


def fixture() -> Measurements:
    """At only the fourth distance, the candidate has an informative occurrence."""
    p = Problem(tuple("xabc"), tuple("yabc"), "u", "v")
    extension = {
        "width": (2, 2, 2, 2),
        "sites": (32, 16, 32, 16),
        "pages": (10, 5, 10, 5),
    }
    cells = []
    for d in range(1, 5):
        table: Matrix = dict.fromkeys(COLUMNS, (0, 0, 0, 0))
        table["tokens"] = (300, 100, 200, 100)
        table["pages"] = (180, 90, 120, 60)
        table["exact"] = (20, 10, 20, 10) if d != 4 else (15, 5, 8, 8)
        table["reverse"] = (20, 10, 20, 10) if d != 4 else (4, 4, 18, 1)
        cells.append(table)
    return Measurements(p, extension, cells)


def swap(counts: Measurements, *, targets: bool) -> Measurements:
    """Exchange two inputs and update the corresponding margins and observations."""
    p = counts.problem
    q = p._replace(a=p.b, b=p.a) if targets else p._replace(left=p.right, right=p.left)

    def exchange(row: Cells) -> Cells:
        a, b, c, d = row
        return (b, a, d, c) if targets else (c, d, a, b)

    def margin(row: Cells) -> Cells:
        a, b, c, d = row
        return (a, b, d, c) if targets else (b, a, c, d)

    return Measurements(
        q,
        {k: exchange(v) for k, v in counts.extension.items()},
        [
            {
                k: margin(v) if k in {"pages", "tokens"} else exchange(v)
                for k, v in t.items()
            }
            for t in counts.positions
        ],
    )


class TestDecisions(unittest.TestCase):
    """Judge which observations may break an assignment tie."""

    def test_signed(self) -> None:
        """The reverse control deliberately favors the opposite alternative."""
        test = fixture()
        result = choose(test)
        self.assertEqual(result.direct["literal"], (1, 1))
        self.assertEqual(result.direct["raw"], (1, 1))
        self.assertEqual(result.direct["exact"], (1, -1))
        self.assertEqual(result.direct["reverse"], (-1, 1))
        self.assertEqual(result.paired["exact"], 1)
        self.assertEqual(result.paired["reverse"], -1)
        self.assertEqual(result.paired["occupied"], 0)
        self.assertEqual(result.paired["mutual"], 0)
        gold = Gold("pairs", "fake", test.problem, 1)
        labels = evaluate(gold, list(result.lines(test.problem.code())))
        self.assertEqual(labels["single/exact"].direct, (1, 1))
        self.assertEqual(labels["single/literal"].result, 0)
        self.assertEqual(labels["joint/reverse"].result, -1)

    def test_sides(self) -> None:
        """A masked input order can have no effect on content preferences."""
        base = fixture()
        normal = choose(base)
        for x in (True, False):
            answer = choose(swap(base, targets=x))
            for m, decision in normal.paired.items():
                self.assertEqual(answer.paired[m], -decision)
            for m, (a, b) in normal.direct.items():
                self.assertEqual(answer.direct[m], (-a, -b) if x else (b, a))

    def test_margins(self) -> None:
        """Ignore competitor-specific evidence in one-prompt choices."""
        base = fixture()
        before = choose(base)
        for table in base.positions:
            table["matched"] = table["equal"] = (1, 88, 100, 0)
            for name in COLUMNS:
                a, b, _, _ = table[name]
                table[name] = (a, b, 10, 1)
        for name in base.extension:
            a, b, _, _ = base.extension[name]
            base.extension[name] = (a, b, 1, 2)
        after = choose(base)
        self.assertNotEqual(before.paired["exact"], after.paired["exact"])
        for name, (a, _) in before.direct.items():
            self.assertEqual(a, after.direct[name][0])


if __name__ == "__main__":
    unittest.main()
