"""Small cases with independently checkable realignments and hidden answers."""

# ruff: file-ignore[pytest-unittest-assertion,pytest-unittest-raises-assertion]  # Standard library tests.

from __future__ import annotations

import json
import unittest
from typing import TYPE_CHECKING

from ai.training.parallel.articles.answers import Author
from ai.training.parallel.articles.feedback.revisit import RULES, Origin, Output
from ai.training.parallel.articles.feedback.score import Example, Report, repeated
from ai.training.parallel.articles.origins import END, MAX_PREFIX, Prompt

if TYPE_CHECKING:
    from ai.training.parallel.align import Row


def pair() -> tuple[Prompt, dict[int, Row]]:
    """Use a transferred name to let another row take over the answer."""
    old = ("Tiny", "blue", "flag", "at")
    start = ("Huge", "blue", "flag", "at")
    tail = ("Tiny", "market", "east")
    q = Prompt("page", 3, start, 0, old, tail)
    return q, {0: old + tail, 1: ("red", "flag", "at", "Huge", "west")}


class Revisit(unittest.TestCase):
    """Separate selecting one source, recruiting a second and requiring two."""

    def test_feedback(self) -> None:
        """A generated word changes the next origin and recruits a new source."""
        q, prior = pair()
        result = Output.make(q, prior)
        static = ("Huge", "market", "east", END)
        active = ("Huge", "west", END)
        self.assertEqual(result.initial, (0,))
        self.assertEqual(result.consulted, (0, 1))
        for name, value in result.runs.items():
            if name.endswith("_again"):
                self.assertEqual(value.answer, active)
                self.assertTrue(value.outside)
                self.assertEqual(value.revisions, 1)
                self.assertEqual(value.contributors(), {0, 1})
            else:
                self.assertEqual(value.answer, static)
                self.assertFalse(value.outside)
                self.assertEqual(value.contributors(), {0})
        self.assertEqual(Output.read(json.dumps(result)), result)

    def test_conditional(self) -> None:
        """Two rows may agree on the next Mass and disagree on the next Collection."""
        q, prior = pair()
        prior[2] = ("high", "flag", "at", "Huge", "west", "beyond")
        result = Output.make(q, prior)
        self.assertEqual(result.runs["two_one"].answer[:2], ("Huge", "west"))
        self.assertEqual(result.runs["two_six"].answer, result.runs["whole"].answer)
        prior[2] = prior[2][:-1]
        self.assertEqual(
            Output.make(q, prior).runs["two_six"].answer, ("Huge", "west", END)
        )

    def test_restricted(self) -> None:
        """A paragraph may only vote from strictly earlier in the article."""
        q, prior = pair()
        prior[q.row] = ("Huge", "blue", "flag", "at", "leaked")
        with self.assertRaises(ValueError):
            Output.make(q, prior)

    def test_same_group(self) -> None:
        """Two versions of one prior row remain one source of evidence."""
        q, prior = pair()
        prior[1] = ("red", "flag", "at", "Huge", "west", "red")
        o = Origin(q, prior)
        candidate = o.revise(("Huge",), ("market", "east", END), RULES["two_one"])
        self.assertIsNone(candidate)
        self.assertEqual(len(o.memo[("Huge",)]), 2)

    def test_repetition(self) -> None:
        """Count immediate repetitions of alphabetic blocks at permitted widths."""
        self.assertTrue(repeated(("alpha", "B", "c", ".", "Alpha", "b", "c")))
        self.assertFalse(repeated(("alpha", "B", "c", "another", "Alpha", "b", "c")))
        self.assertFalse(repeated(("a", "b", "a", "b")))

    def test_aggregation(self) -> None:
        """Change the unseen remainder without changing any forecast."""
        q, prior = pair()
        out = Output.make(q, prior)
        report = Report()
        for target in (("Huge", "west"), ("Huge", "market", "east")):
            rows = (prior[0], prior[1], (), q.start + target)
            article = Author(q, 0, rows, ())
            report.add(Example.construct(article, out))
        values = report.counts["one_again"]
        self.assertEqual((values["both"], values["both_correct"]), (2, 1))
        controls = report.contrasts[("one_again", "one", "complete")]
        self.assertEqual((controls.wins, controls.losses), (1, 1))

    def test_stop(self) -> None:
        """Beyond the last permitted cut the original ending remains intact."""
        q, prior = pair()
        prefix = ("past",) * (MAX_PREFIX - len(q.start))
        q = q._replace(start=prefix + q.start, old=prefix + q.old)
        prior[0] = q.old + q.tail
        result = Output.make(q, prior)
        for value in result.runs.values():
            self.assertEqual(value.answer, ("Huge", "market", "east", END))


if __name__ == "__main__":
    unittest.main()
