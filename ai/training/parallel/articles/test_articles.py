"""Check visible alignment, signed transfers, stopping and comparison assignments."""

# ruff: file-ignore[pytest-unittest-assertion]  # Standard library tests.

from __future__ import annotations

import unittest
from collections import Counter
from typing import TYPE_CHECKING

from ai.training.parallel.articles.adapt import alternatives, contributors, local
from ai.training.parallel.articles.admit import Contest, Direct
from ai.training.parallel.articles.blind import Item, lines
from ai.training.parallel.articles.choices import requests
from ai.training.parallel.articles.endings import predict as complete
from ai.training.parallel.articles.forecast import Forecast, folded
from ai.training.parallel.articles.gaps import Seed
from ai.training.parallel.articles.history.run import predict
from ai.training.parallel.articles.origins import END, Prompt, eligible
from ai.training.parallel.articles.positions import query
from ai.training.parallel.articles.propose import alone, slots

if TYPE_CHECKING:
    from ai.training.parallel.align import Row
    from ai.training.parallel.articles.placements import Summary, Table

OLD = "Port Alia included Oak , Pine , and Fir , with the meeting at Port Alia on Oak ."
NEW = "Moss included Reed , Fen , Birch , and Elm , with the meeting at"
SIX = "A is the current code for"


def row(text: str) -> Row:
    """Split these already tokenized examples."""
    return tuple(text.split())


def prompt(old: str, opening: str, unseen: str = "") -> Prompt:
    """Expose exactly one old row and the opening of another one."""
    rows = [row(old), row(opening) + row(unseen)]
    return next(
        q
        for q in eligible("a", 12, rows, Counter())
        if q.key() == (13, len(row(opening)))
    )


def seed(q: Prompt) -> Seed:
    """Produce the actual interval projection from the visible evidence."""
    return Seed(q, alone(q, slots(q))["reuse"])


class Articles(unittest.TestCase):
    """Test that an opening remains the sole source of new symbols."""

    def test_prefix_and_boundary(self) -> None:
        """The next Mass and all later rows may change independently."""
        expected = prompt(OLD, NEW)
        self.assertEqual(expected, prompt(OLD, NEW, "entirely different text"))
        self.assertEqual(expected, Prompt.read(expected.show()))
        rows = [row(OLD), row(NEW), row(OLD)]
        trials = eligible("a", 12, rows, Counter())
        self.assertIn(expected, list(trials))
        outside = [row(OLD), *[()] * 16, row(NEW)]
        self.assertEqual(list(eligible("a", 12, outside, Counter())), [])

    def test_transferred_origin(self) -> None:
        """A newly placed word decides between two candidates from the prefix."""
        q = prompt(OLD, NEW)
        current = seed(q)
        self.assertEqual(current.answer, row("Moss on Reed , Fen ."))
        cells = dict.fromkeys(requests(q), 0)
        cells[query(q.start[-3:], row("Moss on Fen"))] = 2
        result = local(current, cells)
        self.assertEqual(result["projected"], (*row("Moss on Fen ."), END))
        self.assertEqual(result["unmoved"], current.answer)
        self.assertEqual(result["reverse"], current.answer)

    def test_two_contributors(self) -> None:
        """Demand two necessary, visible lexical changes even after folding."""
        old = "Old Bay follows Green Road by the boat after Old Bay and Green Road ."
        q = prompt(old, "New Port follows Silver Lake by the boat after")
        self.assertEqual(contributors(seed(q)), 2)
        case = prompt(old, "old bay follows Silver Lake by the boat after")
        self.assertEqual(contributors(seed(case)), 1)
        far = prompt(
            old.replace(" and ", " in the hills and "),
            "New Port follows Silver Lake by the boat after",
        )
        self.assertEqual(contributors(seed(far)), 1)

    def test_second_interval(self) -> None:
        """Check page thresholds, crossed pairs and the far boundary."""
        q = prompt(SIX + " A , Pine , County .", "B is the current code for")
        item = seed(q)
        change = next(x for x in item.explore() if x.previous == ("Pine",))
        self.assertEqual(change.after.fixed, row("B ,"))
        self.assertEqual(change.after.outside, row(", County"))
        witness = (2, 0, 2, 0, 1, 3, 5, -1, -1, -1, 4, 6, 7, -1, -1, -1)
        after: dict[str, Summary] = {"grove": witness}
        evidence: Table = {
            change.after.line(): after,
            change.before.line(): {"pine": witness},
        }
        proposals = list(alternatives(change, evidence))
        self.assertEqual([v.level for v in proposals], [0, 2])
        self.assertEqual(proposals[-1].new.first, (4, 6, 7))
        self.assertIn("two", list(proposals[-1].rules()))
        self.assertEqual(
            change.place(item.full(), ("Grove",)), row("B , Grove , County .")
        )
        after["pine"] = (1, 0, 0, 0, *witness[4:])
        crossed = list(alternatives(change, evidence))
        self.assertNotIn("two", list(crossed[-1].rules()))

    def test_complete_remainder(self) -> None:
        """A transfer after six positions still applies before the real End."""
        old = SIX + " A with a longer description than A ."
        q = prompt(old, "B is the current code for")
        result = complete(q, {q.previous: row(old)})
        self.assertEqual(
            result["vote_both"], (*row("B with a longer description than B ."), END)
        )
        self.assertEqual(result["origin_copy"][-3:], ("A", ".", END))

    def test_longer_evidence(self) -> None:
        """Require agreement of both direct constructions and independent witnesses."""
        q = prompt(SIX + " A leads here .", "B is the current code for")
        p = predict(q, {q.previous: q.old + q.tail})
        original = p.answers["agreement"]
        f = Forecast(
            p.row, p.cut, p.source, 5, 1, 1, 0, {"agreement": original, "two": original}
        )
        literal = Direct.read(
            "13\t6\t. <paragraph-end>\t. <paragraph-end>\t. <paragraph-end>\t. <paragraph-end>\n",
            "13\t6\t3\t6\n",
        )
        trial = Contest(q, f, p, literal)
        cells = dict.fromkeys(trial.needed(), 0)
        replacement = (".", END)
        cells[trial.key(6, replacement)] = 1
        self.assertEqual(trial.longer(cells)["confirmed"], original)
        cells[trial.key(6, replacement)] = 2
        self.assertEqual(trial.longer(cells)["confirmed"], replacement)
        cells[trial.key(6, original)] = 1
        self.assertEqual(trial.longer(cells)["confirmed"], original)

    def test_assignment(self) -> None:
        """No reader receives a second version. Identical completions share ratings."""
        q = prompt(OLD, NEW)
        outcome = " ".join(folded(seed(q).answer))
        item = Item(
            q, {"single": "x", "agreement": outcome, "whole12": "y", "author": outcome}
        )
        assignments = list(lines([item], "dev"))
        self.assertEqual(len(assignments), 6)
        self.assertEqual(len({r for r, _, _ in assignments}), 6)
        counts = Counter(k for _, _, methods in assignments for k in methods)
        self.assertEqual(counts, dict.fromkeys(item.options, 2))


if __name__ == "__main__":
    unittest.main()
