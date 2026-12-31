"""Check occurrence-sensitive retrieval, projection and sentence construction."""

# ruff: file-ignore[pytest-unittest-assertion,pytest-unittest-raises-assertion]

from __future__ import annotations

import unittest
from array import array
from collections import Counter, defaultdict

from ai.training.paragraph_facts.learn import Association
from ai.training.paragraph_facts.regions.evaluate import Trial, both, score, state
from ai.training.paragraph_facts.regions.generate import (
    Extension,
    Initial,
    Start,
    compose,
    elsewhere,
    local,
    project,
    spelling,
)
from ai.training.paragraph_facts.regions.replay import Context
from ai.training.paragraph_facts.transfer.evaluate import Facts
from ai.training.paragraph_facts.transfer.extend import Discovery
from ai.training.paragraph_facts.transfer.generate import Frame
from ai.training.paragraph_facts.transfer.returning import Evidence
from ai.training.paragraph_facts.write import Link

OPEN = Start(
    "East Side", "1820", strict=True, before="", lead="", opening="", row=1, token=2
)
PAIR = Initial("extra", "k", "Title", "1", OPEN, OPEN._replace(year="1907"))
FORM = "{subject} rose at {name0} in {year0} and fell at {name1} in {year1} ."
ROLE = Link(Association("rose", 4, 123, 1), "rose", "fell", "ups", "downs", 1, "at")


class Names(unittest.TestCase):
    """Observe the second Collection across a single intervening symbol."""

    def test_local(self) -> None:
        """The same spelling can be followed by different names on different rows."""
        rows = ("at East Side , Wrong .", "lived at East Side , Red County .")
        self.assertEqual(local(rows, OPEN, ","), "Red County")
        self.assertEqual(local(rows, OPEN, ";"), "")
        self.assertEqual(elsewhere(rows, "east side", ","), "wrong")
        with self.assertRaises(ValueError):
            local(rows, OPEN._replace(token=1), ",")

    def test_spelling(self) -> None:
        """Preserve the observed letters, even a medial capital."""
        words = ("at Old , Big . at East Side , McGill Hill .",)
        self.assertEqual(
            spelling(words, ("at", "east side", ",", "mcgill hill")), "McGill Hill"
        )
        with self.assertRaises(ValueError):
            spelling(words, ("at", "old", ",", "mcgill hill"))

    def test_project(self) -> None:
        """Order by support, retaining the first discovery page on ties."""
        ids = {"one": 0, "two": 1, "three": 2, "four": 3}
        rows = Evidence(
            array("I", range(1, 7)),
            array("I", [0, 0, 0, 1, 1, 1]),
            array("I", [2, 3, 2, 3, 3, 2]),
        )
        data = Context(
            Frame(FORM, ROLE, ROLE), Discovery({}, {}), array("I"), rows, ids
        )
        table = project(data, {"one"})
        self.assertEqual(table.options, {"one": [("three", 2, 1), ("four", 1, 2)]})
        self.assertEqual(table.shifted, {"one": "four"})
        self.assertEqual(table.popular, "three")

    def test_composition(self) -> None:
        """Keep the selected occurrence when another page supplies a different name."""
        example = Extension(local="Older", shared="Another")
        other = Extension(shared="New Country")
        expected = "Title rose at East Side , Older in 1820 and fell at East Side , New Country in 1907 ."
        self.assertEqual(compose(FORM, ",", PAIR, (example, other)), expected)
        self.assertEqual(compose(FORM, ",", PAIR, (example, Extension())), "")

    def test_diagnostic(self) -> None:
        """A state absent from the article can still be supported by another page."""
        trial = Trial(
            PAIR,
            (Extension(shared="North"), Extension(local="West")),
            "done",
            Facts(("east side", "east side"), ("1820", "1907")),
            ("north", "west"),
        )
        overall: Counter[str] = Counter()
        metrics: dict[str, Counter[str]] = defaultdict(Counter)
        correct = [score(trial, k, " west start ", overall, metrics) for k in (0, 1)]
        both(trial, correct, overall, metrics)
        self.assertEqual(overall["city_missing_entire"], 1)
        self.assertEqual(metrics["combined"]["six"], 1)
        self.assertEqual(metrics["local"]["six"], 0)
        self.assertEqual(metrics["combined"]["absent_hit"], 1)
        self.assertEqual(state("USA", "<unmapped>"), "")
        self.assertEqual(state("Elsewhere", "Known"), "")


if __name__ == "__main__":
    unittest.main()
