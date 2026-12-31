"""Adversarial examples for address identity, article support and novelty checks."""

# ruff: file-ignore[pytest-unittest-assertion,pytest-unittest-raises-assertion]

from __future__ import annotations

import unittest
from collections import Counter
from typing import TYPE_CHECKING

from .proof import MISSING, PROOF, Survey
from .replay import Raw
from .votes import alternatives, propose

if TYPE_CHECKING:
    from .votes import Record

PROMPT = ("has", "green", "fruit")
RED = ("has", "red", "fruit", "red", "is", "red")
BLUE = ("has", "blue", "fruit", "blue", "is", "blue")


def vote(
    source: Raw, prompt: tuple[str, ...] = PROMPT
) -> tuple[Record | None, Record | None]:
    """Find and label every one-difference placement on these small rows."""
    q = source.encode(prompt)
    return propose(source, 0, q, source.sites(q, source.width(q) + 2))


def required(a: Record | None) -> Record:
    """Require a marked winner for a positive example."""
    if a is None:
        raise ValueError("Expected a marked winner")
    return a


class Examples(unittest.TestCase):
    """Test distinctions that are easy to lose when combining placements."""

    def test_repeated_return(self) -> None:
        """Transfer every return of Y, preserving the intervening words and End."""
        source = Raw([RED, BLUE], [1, 2])
        a, b = vote(source)
        self.assertEqual(a, b)
        choice = required(a)
        self.assertEqual((choice.mask, choice.votes, choice.tied), (5, 2, 0))
        self.assertEqual((choice.place, choice.varied, choice.exact_varied), (2, 3, 3))
        self.assertEqual(
            choice.response(source), (*source.encode(("green", "is", "green")), 0, 0, 0)
        )
        self.assertEqual(choice.earlier, source.ids["has"])
        self.assertEqual(choice.other, source.ids["fruit"])
        self.assertEqual(choice.frequency, 0)
        survey = Survey(source)
        proof = PROOF.pack(0, MISSING, 0, 0, 0, 0, 0, 0)
        count: Counter[str] = Counter()
        survey.check(choice, proof, count)
        self.assertEqual((count["new_distance"], count["needs_new_distance"]), (2, 1))

    def test_pair(self) -> None:
        """The two qualifying donors can both differ from the first on one axis."""
        for rows, pages, expected in (
            ([RED, RED], [1, 2], 1),
            ([RED, BLUE], [1, 1], 2),
            ([RED, RED, BLUE], [1, 2, 1], 3),
        ):
            source = Raw(rows, pages)
            a = required(vote(source)[0])
            self.assertEqual(a.varied, expected)

    def test_equal_spellings(self) -> None:
        """Equal recipient spellings at different d retain different addresses."""
        source = Raw([tuple("xuapwa"), tuple("xupbwb")], [1, 2])
        for answer in vote(source, tuple("xuppw")):
            a = required(answer)
            self.assertEqual((a.d, a.place, a.varied, a.votes, a.tied), (3, 1, 0, 1, 1))

    def test_unequal_returns(self) -> None:
        """Agreement at the first marked column alone can lack full support."""
        source = Raw([RED, BLUE[:-1]], [1, 2])
        a = required(vote(source)[0])
        self.assertEqual((a.votes, a.place, a.varied), (2, 1, 0))

    def test_unmarked_variation(self) -> None:
        """The same positions can return without full reply agreement."""
        source = Raw([RED, (*BLUE[:4], "was", "blue")], [1, 2])
        a = required(vote(source)[0])
        self.assertEqual((a.place, a.varied, a.exact, a.exact_varied), (2, 3, 1, 0))

    def test_second_only(self) -> None:
        """Do not issue a first-position transfer for a mark only in column two."""
        rows = [(*row[:3], "is", row[1]) for row in (RED, BLUE)]
        source = Raw(rows, [1, 2])
        column, whole = vote(source)
        self.assertIsNone(column)
        self.assertEqual(required(whole).mask, 2)

    def test_distinct(self) -> None:
        """Frequency ties use the nearest distinct visible Mass, if any."""
        source = Raw([RED], [1])
        q = source.encode(("unknown", "another", "new"))
        self.assertEqual(alternatives(source, q, q[2]), (q[1], 0, 0))
        self.assertEqual(alternatives(source, q[-1:], q[2]), (0, 0, 0))

    def test_boundaries(self) -> None:
        """A repeated spelling beyond End cannot witness a displacement."""
        source = Raw([("green",), ("green",)], [1, 2])
        survey = Survey(source)
        self.assertFalse(survey.at(2, source.ids["green"], 2))
        self.assertFalse(survey.seen(source.ids["green"], 2))

    def test_proof(self) -> None:
        """Check positive and deliberately falsified observations."""
        words = tuple("12345")
        source = Raw(
            [
                (*RED[:4], *words),
                (*BLUE[:4], *words),
                ("green", "other", "green", *words),
            ],
            [1, 2, 3],
        )
        a = required(vote(source)[1])
        start = source.starts[2]
        survey = Survey(source)
        present = PROOF.pack(0, start + 2, start, 0, 0, 0, 0, 0)
        tally: Counter[str] = Counter()
        survey.check(a, present, tally)
        self.assertEqual((tally["known_six"], tally["known_distance"]), (1, 1))
        for defective in (
            PROOF.pack(0, 0, start, 0, 0, 0, 0, 0),
            PROOF.pack(0, start + 1, start, 0, 0, 0, 0, 0),
            PROOF.pack(0, start + 2, 0, 0, 0, 0, 0, 0),
            PROOF.pack(0, start + 2, start, 1, 0, 0, 0, 0),
            PROOF.pack(0, start + 2, start + 1, 0, 0, 0, 0, 0),
        ):
            with self.assertRaisesRegex(ValueError, "Wrong|Extraneous"):
                survey.check(a, defective, Counter())


if __name__ == "__main__":
    unittest.main()
