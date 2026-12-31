"""Verify cut selection, donor gates and unchanged-branch accounting."""

# ruff: file-ignore[pytest-unittest-assertion]  # Use standard-library tests.

from __future__ import annotations

import json
import unittest
from collections import Counter
from typing import TYPE_CHECKING
from unittest.mock import patch

from ai.training.parallel.articles.admit import Direct
from ai.training.parallel.articles.breadth import outcomes
from ai.training.parallel.articles.breadth.fixed import Opening, page_openings
from ai.training.parallel.articles.breadth.literal import CUT
from ai.training.parallel.articles.breadth.outcomes import Branch, Population, levels
from ai.training.parallel.articles.breadth.targets import (
    Target,
    fresh,
    support,
    verify_route,
)
from ai.training.parallel.articles.origins import END, eligible

if TYPE_CHECKING:
    from ai.training.parallel.align import Row

OLD = "The guide called River Vale the chief station near here"
NEW = "The guide called Hill Lake the chief station near here"
PAST = OLD + " River Vale beside the white cliffs ."


def open_page(*rows: str) -> list[Opening]:
    """Construct a page of tokenized strings."""
    return list(page_openings("12", 100, (tuple(x.split()) for x in rows)))


def fake(entry: Opening, width: int, reply: Row) -> Branch:
    """Return a proposed direct control without needing the large index."""
    answers = dict.fromkeys(("whole12", "greedy12", "whole3", "greedy3"), reply)
    direct = Direct(entry.row, CUT, 3, width, answers)
    return Branch.on(entry, direct)


class Fixed(unittest.TestCase):
    """Exercise visible assignments independently of all article text."""

    def test_no_lookahead(self) -> None:
        """Include exact-boundary cuts and keep arbitrary unseen tails hidden."""
        rows = open_page("short", PAST, NEW)
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[0].row, 101)
        self.assertIsNone(rows[0].choice)
        self.assertEqual(
            rows[-1],
            open_page("short", PAST, NEW + " even with another ending", PAST)[1],
        )
        self.assertEqual(Opening.read(json.dumps(rows[-1])), rows[-1])
        self.assertIsNone(open_page(NEW)[0].choice)

    def test_window(self) -> None:
        """Require a complete three-position match at a permitted old cut."""
        self.assertIsNotNone(open_page(PAST, *([""] * 15), NEW)[-1].choice)
        self.assertIsNone(open_page(PAST, *([""] * 16), NEW)[-1].choice)
        self.assertIsNone(open_page("station near here", NEW)[-1].choice)
        self.assertIsNotNone(open_page("x " * 61 + "station near here", NEW)[-1].choice)
        self.assertIsNone(open_page("x " * 62 + "station near here", NEW)[-1].choice)
        self.assertIsNone(
            open_page(OLD.replace("near here", "here near"), NEW)[-1].choice
        )

    def test_nested_rules(self) -> None:
        """Distinguish plain, ordered and recurrent old openings."""
        weak = open_page("A station near here", NEW)[-1].choice
        strong = open_page(OLD + " a sign", NEW)[-1].choice
        strict = open_page(PAST, NEW)[-1].choice
        if weak is None or strong is None or strict is None:
            self.fail("Missing source")
        self.assertEqual(tuple(weak.routes()), ("triple",))
        self.assertEqual(tuple(strong.routes()), ("triple", "ordered"))
        self.assertEqual(tuple(strict.routes()), ("triple", "ordered", "recurs"))
        self.assertEqual(strict.proposals["copy"][:2], ("River", "Vale"))
        self.assertEqual(strict.proposals["single"][:2], ("Hill", "Lake"))
        self.assertEqual(strict.proposals["agreement"], strict.proposals["single"])

    def test_another_cut(self) -> None:
        """Detect recurrence even if a different cut in that row ranked first."""
        old = OLD + " a b c station near here River Vale"
        item = open_page(old, NEW)[-1]
        selected = list(
            eligible("12", 100, [tuple(s.split()) for s in (old, NEW)], Counter())
        )
        if item.choice is None:
            self.fail("Missing earlier cut")
        self.assertEqual(len(selected), 1)
        self.assertEqual(len(selected[0].old), 16)
        self.assertTrue(item.choice.recurs)
        self.assertEqual(item.choice.proposals["copy"][:3], ("a", "b", "c"))
        check: dict[int, Row] = {100: tuple(old.split())}
        verify_route(item, check, {100: " " + " ".join(old.split()[1:]) + " "})
        self.assertTrue(support(item.start, selected[0].old))

    def test_common_support(self) -> None:
        """Give a paragraph at most one vote for an identical proposal."""
        other = PAST.replace("River Vale", "South End")
        record = open_page(PAST, other, NEW)[-1]
        if record.choice is None:
            self.fail("Missing earlier paragraphs")
        self.assertEqual(record.choice.support, 2)
        self.assertIn("votes2", frozenset(record.choice.routes()))
        self.assertIn("longer", fake(record, 4, (END,)).methods)
        self.assertNotIn("longer", fake(record, 5, (END,)).methods)

    def test_auxiliary_counts(self) -> None:
        """Compare the independent replay and the original gate on variable widths."""
        for n in range(30):
            for suffix in ("", " River Vale", " River Vale " + OLD):
                old = "far " * n + OLD + suffix
                item = open_page(old, NEW)[-1]
                data: list[Row] = [tuple(row.split()) for row in (old, NEW)]
                selected = {q.key() for q in eligible("12", 100, data, Counter())}
                if item.choice is None:
                    self.fail("Missing row")
                self.assertEqual(item.choice.recurs, (101, CUT) in selected)
                verify_route(
                    item, {100: data[0]}, {100: " " + " ".join(data[0][1:]) + " "}
                )

    def test_lexical_novelty(self) -> None:
        """A change in punctuation alone cannot establish an unseen payload."""
        item = open_page(PAST, NEW)[-1]
        text = ("Blue", ",", "River", "43", END)
        self.assertEqual(fresh(item, text, [" blue river "]), "")
        self.assertEqual(fresh(item, text, [" blue ", " river "]), "blue river")
        self.assertEqual(fresh(item, ("Hill", "Lake"), []), "")
        self.assertEqual(fresh(item, ("Hill", END), []), "")


class Comparison(unittest.TestCase):
    """Require paired changes and denominators to use precisely the same rows."""

    def test_unconditional(self) -> None:
        """Leave all inactive paragraphs unchanged in the rate denominator."""
        a, b = open_page(PAST, NEW)
        pop = Population()
        pop.add("p", (END,), Branch.on(a, None), lead=True)
        pop.add("q", (END,), Branch.on(a, None), lead=True)
        current = fake(b, 3, (END,))
        pop.add("p", current.outputs["agreement"], current, lead=False)
        result = pop.groups["ordered"].comparisons[("agreement", "whole12")]
        self.assertEqual((result.wins, result.losses), (1, 0))
        self.assertAlmostEqual(
            result.summary(pop.pages, set())["per_10000"], 10000 / 3, places=5
        )
        self.assertEqual(result.summary(pop.pages, set())["mean_page_per_10000"], 2500)
        self.assertEqual(result.summary(pop.pages, {"p"})["minus_ten"], 0)
        self.assertEqual(pop.leads, 2)

    def test_aggregate(self) -> None:
        """Count all fixed cuts and remove a matched pair from the screened result."""
        a, b, c = open_page(PAST, NEW, NEW)
        first = Branch.on(a, None)
        win = fake(b, 3, (END,))
        loss = fake(c, 3, ("different", END))
        cases = [(a, first), (b, win), (c, loss)]
        blank = "hill lake beside the white cliffs"
        refs = [
            Target(a.row, (END,), screened=True, lead=True, query="", long_rows=False),
            Target(
                b.row,
                win.outputs["agreement"],
                screened=True,
                lead=False,
                query=blank,
                long_rows=False,
            ),
            Target(
                c.row,
                ("different", END),
                screened=False,
                lead=False,
                query="",
                long_rows=False,
            ),
        ]
        with (
            patch.object(outcomes, "decisions", return_value=iter(cases)),
            patch.object(outcomes, "targets", return_value=iter(refs)),
            patch.object(outcomes, "known", return_value={blank: False}),
        ):
            result = json.loads(json.dumps(outcomes.measure("dev", local=False)))
        self.assertEqual(result["all.exact"]["cuts"], 3)
        self.assertEqual(result["screened.exact"]["cuts"], 2)
        self.assertEqual(result["all.next6"]["cuts"], 1)
        self.assertEqual(result["screened.novel"]["cuts"], 2)
        raw = result["all.exact"]["routes"]["ordered"]
        self.assertEqual(raw["pairs"]["agreement-whole12"]["net"], 0)
        filtered = result["screened.exact"]["routes"]["ordered"]
        self.assertEqual(filtered["hits"]["agreement"], 1)
        self.assertEqual(filtered["hits"]["longest"], 1)
        self.assertEqual(filtered["hits"]["any_copy"], 0)
        self.assertEqual(filtered["pairs"]["agreement-whole12"]["per_10000"], 5000)

    def test_end(self) -> None:
        """Distinguish an End at six from six actual continuation tokens."""
        no = Branch((), {})

        def labels(ref: Row) -> set[str]:
            return {label for label, _, _ in levels(ref, no)}

        self.assertEqual(labels((END,)), {"exact", "next1"})
        at_end = labels((*("a",) * 5, END))
        self.assertIn("next6", at_end)
        self.assertNotIn("six_text", at_end)
        self.assertIn("six_text", labels(("a",) * 6))


if __name__ == "__main__":
    unittest.main()
