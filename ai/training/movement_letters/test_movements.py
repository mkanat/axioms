"""Exercise letter-level rotations and their consequences on miniature texts."""

# ruff: file-ignore[pytest-unittest-assertion]  # Standard library.

from __future__ import annotations

import unittest
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from ai.training.movement_letters import train
from ai.training.movement_letters.boundaries import Division, compare
from ai.training.movement_letters.controls import frequencies, leading
from ai.training.movement_letters.cuts import Columns, Rule, divide
from ai.training.movement_letters.motions import Inventory, Rotation, matches
from ai.training.movement_letters.panels import Reference, project
from ai.training.movement_letters.revise import Revise
from ai.training.movement_letters.score import Outcome, count
from ai.training.movement_letters.write import Query, rotate
from ai.training.questions.panel import Item
from ai.training.questions.run import Observations, Transfer


class TestRotations(unittest.TestCase):
    """Count only exchanges observable from the supplied rows."""

    def test_single(self) -> None:
        """The original memberships and both signs can be recovered."""
        r = Rotation("qu", "me", "ru")
        self.assertEqual(matches("mequru", {"qumeru": "8"}), {"qumeru": [r]})
        self.assertEqual(r.first("."), "qume")
        self.assertEqual(r.first("?"), "mequ")

    def test_ambiguous(self) -> None:
        """A repeated head can place a boundary at either of two positions."""
        pair = matches("isthisblue", {"thisisblue": "5"})
        self.assertEqual(
            set(pair["thisisblue"]),
            {Rotation("th", "is", "isblue"), Rotation("this", "is", "blue")},
        )

    def test_exclude_same(self) -> None:
        """A run that is its own reversal gives no evidence."""
        self.assertFalse(matches("mimita", {"mimita": "5"}))

    def test_weakening(self) -> None:
        """Independent openings can agree in both orders without sharing a tail."""
        scores = frequencies(["qumeru", "qubamu"], ["mequta", "baqupi"])
        self.assertEqual(scores[("qu", "me")], 1)
        self.assertEqual(scores[("qu", "ba")], 1)
        self.assertEqual(
            leading(
                scores, Inventory(frozenset("q"), frozenset({"me", "ba"}))
            ).openings,
            frozenset({"qu"}),
        )
        self.assertFalse(matches("mequta", {"qumeru": "1"}))

    def test_whole_exchange(self) -> None:
        """The raw control ignores every existing cut."""
        pairs = Counter({("qu", "me"): 4})
        self.assertEqual(rotate(Query(("q", "umeru"), "."), pairs), ("mequru", "?"))
        self.assertEqual(rotate(Query(("meq", "uru"), "?"), pairs), ("qumeru", "."))
        self.assertFalse(rotate(Query(("mequ",), "?"), pairs))


class TestDivisions(unittest.TestCase):
    """Realign observed runs, including non-English letters as placeholders."""

    def test_exchange(self) -> None:
        """A shared first position admits a new combination and rejects a singleton."""
        pairs = Counter(
            {
                ("i", "na"): 3,
                ("i", "bi"): 1,
                ("en", "ra"): 1,
                ("en", "bi"): 1,
                ("los", "ki"): 99,
            }
        )
        roles = Inventory.shared(pairs)
        self.assertTrue(roles.accepts("i", "ra"))
        self.assertTrue(roles.accepts("ra", "i"))
        self.assertFalse(roles.accepts("los", "ki"))
        self.assertFalse(roles.accepts("i", "en"))
        counts = Columns(
            Counter({"ira": 4, "iqul": 2, "qul": 2, "inki": 12}),
            Counter({("i", "qul"): 1}),
            {("i", "qul"), ("en", "qul")},
            {},
        )
        self.assertEqual(divide(counts, roles), {"ira": 1, "iqul": 1})
        self.assertEqual(divide(counts, roles, extend=False), {"ira": 1})
        self.assertEqual(divide(counts, roles, extend=False, pairs=set(pairs)), {})

    def test_location(self) -> None:
        """Moving a split to all positions can spoil another spelling."""
        cuts = {"mequ": 2}
        row = ("mequ", "da", "mequ")
        self.assertEqual(Rule("turn", cuts).apply(row), ("me", "qu", "da", "mequ"))
        self.assertEqual(
            Rule("anywhere", cuts).apply(row), ("me", "qu", "da", "me", "qu")
        )
        self.assertEqual(Rule("mirror", {}).apply(("abc", "de")), ("ab", "cde"))

    def test_nested(self) -> None:
        """A group can itself supply a second opening after a mover."""
        roles = Inventory(frozenset({"i", "qu", "quxmi", "mi"}), frozenset({"ra"}))
        extra = Revise.choose(roles, Counter({"qu": 1, "x": 1}), Counter())
        self.assertEqual(extra.opening(("q", "u", "mi"), {}), ("qu", "mi"))
        self.assertEqual(extra.opening(("q", "ura"), {}), ("qu", "ra"))
        self.assertEqual(
            extra.change(("ra", "quxmi", "ya"), {}, nested=True),
            ("ra", "qu", "x", "mi", "ya"),
        )
        self.assertEqual(
            extra.change(("ra", "quxmi", "ya"), {}, nested=False), ("ra", "quxmi", "ya")
        )

    def test_scores(self) -> None:
        """Relocating a wrong boundary gains two complete words."""
        goal = Division.of(("qu", "me", "ya"))
        old = Division.of(("q", "ume", "ya"))
        changes: Counter[str] = Counter()
        compare(changes, goal, old, goal)
        self.assertEqual(
            (changes["hits"], changes["right"], changes["gained"]), (1, 2, 1)
        )
        self.assertEqual(
            (changes["added"], changes["removed"], changes["gaps"]), (1, 1, 0)
        )


class TestWriting(unittest.TestCase):
    """Use a tiny invented example of an observed change carried to another tail."""

    def test_end_to_end(self) -> None:
        """No English signal is required for the simple exchange."""
        statements = [(("qu", "mi", "zz"), "1"), (("qu", "ru", "yy"), "2")]
        questions = [(("mi", "qu", "zz"), "3"), (("ru", "qu", "yy"), "4")]
        with TemporaryDirectory() as tmp:
            with (
                patch.object(train, "WORK", Path(tmp)),
                patch.object(train, "sample", return_value=(statements, questions)),
            ):
                train.train("inferred")
            book = Observations("inferred", folder=Path(tmp) / "inferred")
            writer = Transfer(book, extra="again")
            self.assertEqual(
                writer.rewrite(("qu", "mi", "qw", ".")), ("mi", "qu", "qw", "?")
            )
            self.assertEqual(
                writer.rewrite(("mi", "qu", "qw", "?")), ("qu", "mi", "qw", ".")
            )

    def test_credit(self) -> None:
        """An unspaced correct response receives letter credit only."""
        self.assertEqual(project(("A-b", "it's", "41", "!", ".")), ("ab", "its", "."))
        q = Item("x", ("MI", "QU", "XY", "?"), "a", "g")
        hit = Reference.answer(("qu", "mi", "xy", "."))
        first = Outcome(q, {"new": "qumi xy .", "old": "qu mi xy ."}, hit)
        second = Outcome(
            q._replace(uid="y"), {"new": "", "old": "qu mi xy ."}, Reference("-", "-")
        )
        third = Outcome(q._replace(uid="z"), {"new": "", "old": ""}, hit)
        data = count([first, second, third], "new", "old")
        self.assertEqual((data["all"], data["agreed"], data["declined"]), (3, 2, 1))
        self.assertEqual(
            (data["letters"], data["words"], data["words_loss"]), (1, 0, 1)
        )
        self.assertEqual((data["attempted"], data["false_offer"]), (1, 0))
