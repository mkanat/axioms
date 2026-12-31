# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]
"""Distinguish absent evidence, short alternatives and direct contradictions."""

from __future__ import annotations

import csv
import unittest
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.simple.write.checks.competition import (
    CONTROLS,
    Advisors,
    Evidence,
    Research,
    admitted,
    opportunities,
    right_edge,
)
from ai.training.simple.write.checks.effects import Proposal, read, score, verify
from ai.training.simple.write.checks.replay import Claim, Pair, Votes, recount, screen
from ai.training.simple.write.checks.test_replay import pair, training


class Conditions(unittest.TestCase):
    """Keep short answers and unrelated answers distinct from opposing answers."""

    def test_alternatives(self) -> None:
        """Require every requested depth, including any earlier End."""
        answers = [
            pair(0, "t", "who grows"),
            pair(1, "t", "who grows slowly later"),
            pair(2, "t", "who ( t )"),
            pair(3, "t", "who ( s )"),
            pair(4, "t", "who"),
            pair(5, "t", "who sings loudly"),
            Pair(6, tuple("pabz"), tuple("pz")),
            Pair(7, tuple("pabai"), tuple("pai")),
        ]
        for depth, yes, no in [(1, 3, 2), (2, 2, 1), (3, 1, 1), (0, 1, 1)]:
            counts = Evidence()
            for i, row in enumerate(answers):
                counts.add(row, 1, 1, 4 if i < 6 else 3, depth)
            self.assertEqual(counts.positive.attempted, 8)
            self.assertEqual(
                (counts.positive.positive, counts.reverse, counts.stop), (yes, no, 1)
            )

    def test_rivals(self) -> None:
        """Adding unrelated evidence can lower absolute support without changing relative votes."""
        pairs = [
            pair(0, "a"),
            pair(1, "sees stars"),
            pair(2, "sings"),
            pair(3, "sings", "who ( sings )"),
            pair(4, "sings", "who"),
            pair(5, "sings", "who"),
            pair(6, "sings", "who else"),
        ]
        facts = Research(opportunities(pairs))
        for row in pairs:
            facts.observe(row)
        key = ("(", ")")
        results, details = facts.select("rival2")
        self.assertIn(key, results)
        self.assertEqual(results[key].attempted, 7)
        self.assertEqual(results[key].positive, 3)
        self.assertEqual(details["reverse"], 1)
        self.assertNotIn(key, facts.select("all2")[0])
        self.assertNotIn(key, facts.select("stop")[0])
        self.assertNotIn(key, facts.select("same")[0])
        self.assertIn(key, facts.select("opening")[0])
        self.assertIn(("", ")"), facts.select("right")[0])

    def test_identical(self) -> None:
        """The complete independent majority table must be recovered by the broader search."""
        pairs = [*training(), Pair(7, tuple("pabkabcd"), tuple("pcd"))]
        facts = Research(opportunities(pairs))
        for row in pairs:
            facts.observe(row)
        self.assertEqual(facts.select("all2")[0], recount(screen(pairs), pairs))

    def test_opening(self) -> None:
        """Both conditional tests depend only on words through the observed position."""
        source = tuple("abcabx")
        self.assertFalse(admitted("opening", tuple("ab"), source, 5))
        self.assertTrue(admitted("opening", tuple("ab"), source, 2))
        self.assertTrue(admitted("same", tuple("xab"), source, 5))
        self.assertFalse(admitted("same", tuple("xb"), source, 5))
        self.assertFalse(admitted("same", tuple("a"), source, 1))
        self.assertTrue(admitted("opening", tuple("a"), source, 1))


class Placement(unittest.TestCase):
    """Move the right edge while holding the question fixed."""

    def test_interventions(self) -> None:
        """The nearest punctuation, later occurrence and two single-edge decisions can disagree."""
        source = tuple("pq,rs)ab)c!fg")
        top = Votes(6, Counter({2: 3, 4: 1}))
        lower = Votes(6, Counter({2: 2, 4: 1}))
        table = {("q", "?"): top, ("q", ")"): lower}
        single = {("", ")"): lower, ("", "!"): top}
        choice = Advisors(table, single)
        self.assertEqual(choice.positions(source, 1, 6), (3, 9, 1, 11))
        self.assertEqual(right_edge(tuple("pqr"), 1, single), 1)
        self.assertEqual(right_edge(tuple("pq!"), 1, single), 1)
        self.assertEqual(right_edge(tuple("pq!k"), 1, single), 3)
        self.assertEqual(
            Advisors({("q", ")"): top}, {}).positions(tuple("pq)w"), 1, 3), (3, 3, 3, 1)
        )

    def test_page_total(self) -> None:
        """Agree on a win, a reversal and unrelated author answers using the full denominator."""
        table = recount(screen(training()), training())
        provider = Advisors(table, {})
        rows = [
            pair(0, "sings"),
            pair(1, "sings", "who ( sings )"),
            pair(2, "sings", "who laughs often"),
            pair(3, "sings", "who"),
            Pair(4, tuple("pzw"), tuple("pzw")),
        ]
        answers = [
            Proposal("rival2", cl, here)
            for row in rows
            for cl, here in provider.issue("rival2", row)
        ]
        planned = score(table, rows, answers)
        metrics = planned.summary()
        rival = metrics["rival2"]
        self.assertEqual(
            (rival["all_two"], rival["available_two"], rival["n"]), (5, 3, 4)
        )
        self.assertEqual(
            (rival["move_two"], rival["copy_two"], rival["net_copy"]), (1, 1, 0)
        )
        self.assertEqual((rival["copy_up"], rival["copy_down"]), (1, 1))
        self.assertEqual(rival["with_move"], metrics["plain"]["with_move"])
        self.assertEqual(planned.contrasts["rival2_after"].export()["neither"], 2)
        self.assertNotIn("rival2_later_changed", planned.contrasts)
        self.assertEqual(planned.rival.broad["issued"]["immediate_end"], 1)

    def test_sealed_proposals(self) -> None:
        """Reject duplicate cuts and changed evidence before answering the questions."""
        claim = Claim(2, 1, 1, 4, 5, 5, 6, 3, 0)
        with TemporaryDirectory() as tmp:
            proposal = Path(tmp) / "test.tsv"
            reference = Path(tmp) / "old.tsv"
            with proposal.open("w", encoding="utf-8", newline="") as f:
                writer = csv.writer(f, delimiter="\t")
                writer.writerow(("method", *Claim._fields, *CONTROLS))
                writer.writerow(("all2", *claim, 3, 4, 4, 1))
                writer.writerow(("rival2", *claim, 3, 4, 4, 1))
            with reference.open("w", encoding="utf-8", newline="") as f:
                writer = csv.writer(f, delimiter="\t")
                writer.writerow(Claim._fields)
                writer.writerow(claim)
            verify(proposal, reference)
            self.assertEqual(len(list(read(proposal))), 2)
            with reference.open("a", encoding="utf-8", newline="") as f:
                csv.writer(f, delimiter="\t").writerow(claim)
            with self.assertRaises(ValueError):
                verify(proposal, reference)
            with proposal.open("a", encoding="utf-8", newline="") as f:
                csv.writer(f, delimiter="\t").writerow(("rival2", *claim, 3, 4, 4, 1))
            with self.assertRaises(ValueError):
                list(read(proposal))
