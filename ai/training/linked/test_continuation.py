"""Test held-out prompts, open continuation and position controls on tiny rows."""

# ruff: file-ignore[pytest-unittest-assertion]  # Use the standard library.

from __future__ import annotations

import unittest
from collections import Counter
from unittest.mock import patch

from ai.training.linked.continuation import run
from ai.training.linked.continuation.audit import change, frames
from ai.training.linked.continuation.exposure import counts
from ai.training.linked.continuation.movement import Swaps, discover, exchanged
from ai.training.linked.continuation.panel import Prompt, choose, eligible
from ai.training.linked.questions import Row
from ai.training.rephrase.exchanges import START, Exchange


def example_book() -> run.Catalog:
    """Set up minimal observed changes and one optional interval."""
    pairs = [
        Exchange(("ran",), ("did", "run"), 5, 20, 10, 0),
        Exchange(("ran",), ("did", "hide"), 7, 20, 100, 0),
        Exchange(("they",), ("we",), 6, 8, 12, 0),
    ]
    with (
        patch.object(run.Swaps, "load", return_value=Swaps()),
        patch.object(run, "read", return_value=iter(pairs)),
        patch.object(run, "anchors", return_value=()),
        patch.object(
            run, "evidence", return_value=Counter({(START, ("sometimes",), "they"): 4})
        ),
        patch.object(run.exposure, "read", return_value={(): 100, ("sometimes",): 8}),
    ):
        return run.Catalog()


class Completion(unittest.TestCase):
    """Check evidence selection without target words or labels."""

    def test_alignment(self) -> None:
        """Allow relative support to reverse the raw counts."""
        book = example_book()
        prompt = Prompt(("they", "ran", "home", "."), ("they", "did"))
        result = run.continue_from(book, prompt)
        self.assertEqual(result.guesses["start"], ("run", "home", "."))
        self.assertEqual(result.guesses["count"], ("hide", "home", "."))
        self.assertEqual(result.guesses["copy"], ("home", "."))
        self.assertEqual(
            result.candidates, {("run", "home", "."), ("hide", "home", ".")}
        )

    def test_two_changes(self) -> None:
        """Require two different placements to account for the new beginning."""
        prompt = Prompt(("they", "ran", "home", "."), ("we", "did"))
        result = run.continue_from(example_book(), prompt)
        self.assertEqual(result.guesses["start"], ("run", "home", "."))
        self.assertNotEqual(result.guesses["once"], result.guesses["start"])

    def test_deletion(self) -> None:
        """Remove an interval only when witnesses share the same boundaries."""
        prompt = Prompt(("sometimes", "they", "run", "."), ("they",))
        (choice,) = example_book().paths(prompt)
        self.assertEqual(choice.ending, ("run", "."))
        self.assertEqual(choice.steps[0].y, ())
        self.assertEqual(
            list(
                example_book().paths(Prompt(("sometimes", "birds", "fly"), ("birds",)))
            ),
            [],
        )

    def test_move(self) -> None:
        """Compare two equally possible visible openings with different origins."""
        rows = ["x y z go .", "z x y go .", "z x y go .", "a x y z .", "a z x y ."]
        learned = discover(rows)
        pair = (("x", "y"), ("z",))
        self.assertEqual(learned, Counter({(*pair, 0): 1, (*pair, 1): 1}))
        book = Swaps(Counter({pair: 2}), learned, Counter({(("z",), 2): 2}))
        initial = run.movement(Prompt(("x", "y", "z", "halt", "."), ("z",)), book)
        self.assertEqual(initial["start"].ending, ("x", "y", "halt", "."))
        transfer = run.movement(
            Prompt(("other", "words", "z", "go", "."), ("z",)), book
        )
        self.assertIn("width", transfer)
        self.assertNotIn("start", transfer)
        self.assertEqual(list(exchanged(("a", ",", "b"), ("b", ",", "a"))), [])

    def test_positions(self) -> None:
        """Count observations of optional and empty Collections."""
        table = counts(["word .", "word word ."], {("word",), ("word", "word")})
        self.assertEqual(table, {(): 7, ("word",): 3, ("word", "word"): 1})

    def test_mask(self) -> None:
        """Find nearby rows and contiguous changes even at sentence boundaries."""
        a = ("run", "to", "school")
        b = ("walk", "quickly", "to", "school")
        self.assertIn((0, ("to", "school")), set(frames(a)) & set(frames(b)))
        self.assertEqual(change(a, b), (("run",), ("walk", "quickly")))
        self.assertEqual(change(a, (*a, "now")), ((), ("now",)))
        self.assertEqual(change(a, a[:1]), (("to", "school"), ()))

    def test_panel(self) -> None:
        """Preserve all possible endings while offering one source per group."""
        data = {
            1: Row(("we", "ran", "."), "o", 1),
            2: Row(("they", "ran", "."), "p", 1),
            3: Row(("they", "run", "."), "q", 1),
        }
        links = [(1, 2), (1, 3)]
        self.assertFalse(eligible(data[2].words, data[3].words, 1))
        (trial,) = choose(data, links, set(), 1)
        self.assertEqual(trial.group, 1)
        self.assertEqual(list(choose(data, links, {1}, 1)), [])
