"""Probe whole turns, anchored changes, positional checks and blind allocation."""

# ruff: file-ignore[pytest-unittest-assertion]  # Standard library tests.

from __future__ import annotations

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING
from unittest.mock import patch

from ai.training.answers.carry import (
    Evidence,
    Writer,
    agreed,
    alignments,
    learn,
    move,
    orders,
)
from ai.training.answers.conversations import Turns, quoted
from ai.training.answers.dialogue import answer
from ai.training.answers.discover import OUT
from ai.training.answers.displays import allocate
from ai.training.answers.exclude import matching
from ai.training.answers.novelty import Search, stripped
from ai.training.answers.readings import Exchange
from ai.training.answers.reselect import revise
from ai.training.answers.swap import buckets, mean, permute
from ai.training.answers.test_answers import fixture, offer

if TYPE_CHECKING:
    from ai.training.answers.swap import Inventory


def row(question: str, response: str) -> Turns:
    """Make one dialogue with a final question mark."""
    return Turns("", 0, (*question.split(), "?"), tuple(response.split()))


class DialogueTests(unittest.TestCase):
    """Require the intended placement and anchor, even when several orders match."""

    def test_quote(self) -> None:
        """Only a whole quoted utterance is eligible in the book sample."""
        self.assertEqual(quoted("“ Early ? ”\n"), ("Early", "?"))
        self.assertFalse(quoted('he said " Early ? "\n'))
        self.assertFalse(quoted('" Early ? " " yes . "\n'))
        self.assertFalse(quoted('" Early , "\n'))
        self.assertFalse(quoted('" ' + "a " * 20 + '? "\n'))

    def test_changes(self) -> None:
        """Exact agreement competes with a change, respecting signed direction."""
        samples = [row("my cup", "your cup .")] * 20
        same = row("my cup", "my cup .")
        self.assertFalse(learn(samples[:19]))
        self.assertEqual(learn(samples + [same] * 5), {(-1, "my"): "your"})
        self.assertFalse(learn(samples + [same] * 6))
        self.assertFalse(alignments(("a", "a"), ("a", "b")))
        self.assertEqual(move(("my", "cup"), learn(samples)), ("your", "cup"))
        self.assertEqual(move(("cup", "my"), learn(samples)), ("cup", "my"))
        self.assertEqual(
            move(("cup", "my"), learn(samples), reverse=True), ("cup", "your")
        )

    def test_support(self) -> None:
        """Two adjacent changes alone cannot establish an old correspondence."""
        changes = {(-1, "you"): "i", (1, "my"): "your"}
        self.assertFalse(agreed(("you", "my"), ("i", "your"), changes))
        self.assertTrue(agreed(("you", "say", "my"), ("i", "say", "your"), changes))
        q = ("will", "you", "say", "my", "name")
        a = ("yes", "i", "say", "your", "name", ".")
        observed = dict(orders(q, a, 5, changes))
        self.assertEqual(observed[(("will",), ())].left, ("yes",))
        self.assertNotIn((("will",), ("say", "my", "name")), observed)
        self.assertFalse(list(orders(q, (*a, "."), 5, changes)))

    def test_complete(self) -> None:
        """Preserve support under batching and isolate one learned word change."""
        training = [
            row("do you carry the flag", "yes , i carry the flag ."),
            row("do you carry the pen", "yes , i carry the pen ."),
            *[row(f"see my item{i}", f"your item{i} .") for i in range(20)],
        ]
        q = ("do", "you", "carry", "my", "case")
        OUT.mkdir(exist_ok=True, parents=True)
        with TemporaryDirectory(dir=OUT) as folder:
            idx = fixture(
                Path(folder),
                [
                    "yes , i carry your work .",
                    "carry your case .",
                    "red , box .",
                    "lime juice .",
                ],
            )
            with patch("ai.training.answers.carry.training", return_value=training):
                w = Writer(Evidence("both", [q]), [idx])
                many = Writer(
                    Evidence("both", [q, ("why",), ("see", "my", "item1")]), [idx]
                )
            result = answer(w, (*q, "?"))
            self.assertEqual(result, answer(many, (*q, "?")))
            self.assertEqual(result["stage"], 5)
            self.assertEqual(result["choices"]["combined"], "yes , i carry your case .")
            self.assertEqual(result["choices"]["plain"], "yes , i carry my case .")
            self.assertEqual(result["choices"]["copy"], "yes , i carry the flag .")
            self.assertIn("trusted", result["new_answers"])
            self.assertEqual(result["transfers"]["trusted"]["support"], 2)
            self.assertEqual(w.width(("i", "carry"), ("the", "case"), (".",)), 1)
            search = Search(idx)
            self.assertTrue(search.seen(stripped("red box")))
            self.assertFalse(search.seen(stripped("box lime")))
            self.assertFalse(search.seen(stripped("red , mystery")))

            with patch("ai.training.answers.reselect.training", return_value=training):
                revise(w, [q], {})
            reselected = answer(w, (*q, "?"))
            self.assertNotIn("trusted", reselected["choices"])
            self.assertEqual(
                reselected["choices"]["combined"], reselected["choices"]["common"]
            )

    def test_titles(self) -> None:
        """Require a full interval, including both words of a multiword name."""
        rows = [
            "Pine Falls",
            "near Pine Falls , CA",
            "Pine fall",
            "Pine Falls Pine Falls",
            "Other",
        ]
        found = matching(rows, [("pine", "falls"), ("other",)])
        self.assertEqual([i for i, _ in found[("pine", "falls")]], [0, 1, 3])
        self.assertEqual(found[("other",)], [(4, "Other")])

    def test_readings(self) -> None:
        """No repeated question for a reader even if both sources ask it."""
        shown = {"q": {"a": Exchange("q", "a", ""), "b": Exchange("q", "b", "")}}
        with patch("ai.training.answers.displays.panels", return_value=(shown, shown)):
            groups = allocate()
        self.assertEqual(len(groups), 4)
        self.assertTrue(all(len(v) == 1 for v in groups.values()))

    def test_swap(self) -> None:
        """Displace a role and preserve the separate case and frequency conditions."""
        items: Inventory = {
            ("a",): offer("A", 2, 1.0),
            ("b",): offer("B", 3, 0.0),
            ("c",): offer("c", 2, 0.2),
        }
        groups = buckets(items, "close")
        self.assertEqual(len(buckets(items, "exact")), 3)
        self.assertEqual(
            permute(items, groups, 0), {("a",): 0.0, ("b",): 1.0, ("c",): 0.2}
        )
        self.assertEqual(mean(items, groups), {("a",): 0.5, ("b",): 0.5, ("c",): 0.2})
