"""Check the two changes of origin and the four-way evaluation on small data."""

# ruff: file-ignore[pytest-unittest-assertion]  # Use the standard library.

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path
from typing import override

from ai.training.completion.index import build
from ai.training.definitions.run import Corpus
from ai.training.phrasing.evidence import Study, Support, outside
from ai.training.phrasing.placements import (
    BUDGET,
    Cues,
    Name,
    maximal,
    occurrences,
    sample,
    similar,
)
from ai.training.phrasing.run import choose
from ai.training.phrasing.score import Question, Trial, questions, tally
from ai.training.subjects.case import write
from ai.training.subjects.run import Text, query

ROWS = {
    "Orchard Oak": "Orchard Oak included Marlow , and later copper from Santa Cruz .",
    "Marlow": "They found tin in Marlow and knew about Orchard Oak .",
    "Santa Cruz": "A copper mine near Santa Cruz included Orchard Oak .",
    "Cruz": "The town of Cruz was new .",
    "Notes": "In Orchard Oak copper came from Santa Cruz . After that Marlow .",
    "Other": "In Orchard Oak copper arrived from Santa Cruz and Orchard Oak .",
    "Third": "A Great Red Brick House ! In Orchard Oak ? From Marlow .",
    "Fourth": "A Small Red Brick House . Some Great",
    "Last": "Red Brick House . " + "word " * 5000,
}


class TestStudy(unittest.TestCase):
    """Count real alignments both within a heading and across separate rows."""

    @override
    def setUp(self) -> None:
        """Index enough Masses for the rare-origin test to be meaningful."""
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        folder = Path(tmp.name)
        source = folder / "train.txt"
        source.write_text("\n".join(ROWS.values()) + "\n", encoding="utf-8")
        (folder / "train.titles").write_text("\n".join(ROWS) + "\n", encoding="utf-8")
        build(source, folder / "index")
        write(folder)
        self.book = Corpus(folder)
        self.text = Text(source, self.book)

    def test_names(self) -> None:
        """Keep crossing intervals and repeated names but discard contained ones."""
        first = Name("ab", 0, 2)
        second = Name("bc", 1, 3)
        third = Name("ab", 3, 5)
        self.assertEqual(
            maximal([Name("a", 0, 1), second, Name("b", 1, 2), third, first]),
            [first, second, third],
        )
        self.assertEqual([second.offset(i) for i in range(5)], [1, 0, 0, -1, -2])

    def test_occurrences(self) -> None:
        """Recover a four-word Collection without crossing a row or losing a word."""
        table = self.book.table
        valid = list(occurrences(table, "great red brick house"))
        self.assertEqual(valid, [table.starts[6] + 1])
        self.assertFalse(list(occurrences(table, "unseen")))
        self.assertFalse(list(occurrences(table, "a great red brick house")))
        big = list(sample(list(range(BUDGET + 10))))
        self.assertEqual((len(set(big)), big[0], big[-1]), (BUDGET, 0, BUDGET + 9))

    def test_joint(self) -> None:
        """The early cue and shared positions distinguish two requested names."""
        system = Study(self.book, self.text)
        first = system.question("Orchard Oak copper")
        second = system.question("Orchard Oak tin")
        self.assertEqual(first.subject, "orchard oak")
        self.assertEqual(first.cues, ("copper",))
        self.assertEqual(choose(first)["joint"], ["santa cruz"])
        self.assertEqual(choose(second)["joint"], ["marlow"])
        self.assertEqual(choose(first)["first"], ["marlow"])
        self.assertEqual(system.question(first.prompt), first)
        self.assertFalse(choose(system.question("unseen")))

    def test_rows(self) -> None:
        """Exclude self and candidate rows and count each outside article only once."""
        system = Study(self.book, self.text)
        request = system.question("Orchard Oak copper")
        observed = {e.title: e for e in request.observations}
        self.assertEqual(set(observed), {"marlow", "santa cruz"})
        santa = observed["santa cruz"]
        self.assertTrue(santa.back)
        self.assertEqual(santa.other, Support(2, 2, 2, 0, 0, 2))
        self.assertEqual(observed["marlow"].other.both, 0)
        self.assertNotIn(6, {row.number for row in system.sample})
        focus, _ = query(self.book, self.text, request.prompt)
        if focus is None:
            self.fail("Missing subject")
        origins = Cues(self.book.table, self.book.table.encode(["Orchard", "Cruz"]))
        notes = [row for row in system.sample if row.number == 4]
        votes = outside(origins, notes, focus, self.book, {})
        self.assertEqual(votes["santa cruz"].nearby, 0)

    def test_spelling(self) -> None:
        """Short words need identity, while related spellings can share positions."""
        self.assertTrue(similar("director", "directed"))
        self.assertTrue(similar("in", "in"))
        self.assertFalse(similar("in", "into"))
        self.assertFalse(similar("directed", "dirac"))


class TestScoring(unittest.TestCase):
    """Show the difference between repeating one name and answering every request."""

    def test_roles(self) -> None:
        """A constant answer can get both phrasings while missing the other role."""
        trials = [
            Trial(
                Question("example", "subject", "prompt", a, b),
                {"joint": a, "fixed": "a", "wrong": b},
            )
            for a, b in [("a", "b"), ("a", "b"), ("b", "a"), ("b", "a")]
        ]
        fixed = tally(trials, "fixed")
        self.assertEqual(fixed["same"], 2)
        self.assertEqual(fixed["pair"], 1)
        self.assertEqual(fixed["unchanged"], 2)
        self.assertEqual(fixed["all"], 0)
        self.assertEqual(tally(trials, "joint")["all"], 1)
        self.assertEqual(tally(trials, "wrong")["reverse"], 1)

    def test_panel(self) -> None:
        """The second study uses distinct subjects and has no prompts in common."""
        cases = list(questions("test"))
        dev = list(questions("dev"))
        subjects = {x.subject for x in cases}
        self.assertEqual(len(cases), 480)
        self.assertEqual(len(subjects), 120)
        self.assertFalse({x.subject for x in dev} & subjects)
        self.assertEqual(len({x.prompt for x in cases + dev}), 800)
