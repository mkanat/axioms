# ruff: file-ignore[pytest-unittest-assertion,pytest-unittest-raises-assertion]
"""Check lexical source screens and actual control opportunities on small fixtures."""

from __future__ import annotations

import sqlite3
import unittest
from contextlib import closing
from typing import TYPE_CHECKING

from ai.training.bridges.sets import EDGES
from ai.training.lexicon.observations.derive import rivals, shared
from ai.training.lexicon.observations.labels import Labels, extract
from ai.training.lexicon.observations.passes import Link, compare
from ai.training.lexicon.observations.quartets import Panel, exposure
from ai.training.lexicon.observations.sources import Selection, Sources, suggestions
from ai.training.lexicon.observations.transfer import Alternative, paired

if TYPE_CHECKING:
    from ai.training.lexicon.observations.quartets import Counts


def lexical_fixture() -> Labels:
    """Use invented dictionary records with incompatible senses and mixed sources."""
    with closing(sqlite3.connect(":memory:")) as db:
        db.executescript("""
        CREATE TABLE entries (id INTEGER, head TEXT, pos TEXT, source TEXT);
        CREATE TABLE relations (entry INTEGER,target TEXT,kind TEXT,sense INTEGER,source TEXT);
        INSERT INTO entries VALUES
            (1,'left','n',''),(2,'right','n',''),(3,'west','v',''),
            (4,'west','v','marked'),(5,'leaves','n',''),(6,'turns','v','');
        INSERT INTO relations VALUES
            (1,'right','synonyms',-1,''),(1,'right','synonyms',-1,''),
            (2,'left','antonyms',3,''),(2,'outside','synonyms',3,''),
            (1,'west','synonyms',1,'marked'),(4,'left','synonyms',1,''),
            (3,'Left','synonyms',1,''),(1,'','synonyms',1,''),(1,'left','synonyms',1,''),
            (5,'left','form_of',1,''),(5,'left','form_of',2,''),(5,'west','form_of',1,'marked'),
            (6,'left','form_of',1,''),(6,'west','form_of',2,'');
        """)
        return extract(db, {"left", "right", "west", "leaves", "turns"})


class Dictionary(unittest.TestCase):
    """Keep ambiguous, directed and broader evidence distinguishable."""

    def test_direction(self) -> None:
        """A second sense can conflict with the first, even on a directed relation."""
        lab = lexical_fixture()
        self.assertEqual(lab.direct, {("left", "right")})
        m = lab.marks("right", "left")
        self.assertTrue(m.both and m.reverse)
        self.assertFalse(m.sense or m.forward or m.mutual)
        with self.assertRaises(ValueError):
            lab.marks("left", "left")

    def test_source(self) -> None:
        """Keep third-party expansions separate, on both sides of the join."""
        m = lexical_fixture().marks("left", "west")
        self.assertTrue(m.expanded and m.heads)
        self.assertFalse(m.synonym or m.inflected)

    def test_base(self) -> None:
        """Allow exactly one distinct base reading for a secondary diagnostic."""
        lab = lexical_fixture()
        self.assertEqual(lab.bases, {"leaves": "left"})
        self.assertFalse(lab.marks("leaves", "left").inflected)
        self.assertTrue(lab.marks("leaves", "right").inflected)
        self.assertFalse(lab.marks("turns", "right").inflected)

    def test_coverage(self) -> None:
        """An outside spelling counts towards coverage even if never compared."""
        lab = lexical_fixture()
        self.assertTrue(lab.available({"right"}))
        self.assertFalse(lab.available({"left", "right"}))
        self.assertTrue(lab.same_part({"left", "right"}))
        self.assertFalse(lab.same_part({"left", "west"}))


class Matching(unittest.TestCase):
    """Preserve quotas across all alternatives including ties."""

    def test_quartet(self) -> None:
        """Check a win, a tie and two different lexical tests for the same anchor."""
        labels = Labels(direct={("a", "b")}, antonym={("a", "c")})
        examples = "abcd"
        marks = {e: labels.marks(examples[e[0]], examples[e[1]]) for e in EDGES}
        panel = Panel()
        panel.add((0,), (1, 2), marks)
        panel.add((0, 1, 2), (0, 1, 2), marks)
        self.assertEqual((panel.wins, panel.losses, panel.ties), (1, 0, 1))
        self.assertEqual(panel.tally.value(0), 4)
        self.assertAlmostEqual(panel.tally.value(2), 1 / 3)
        self.assertEqual((panel.challenges, panel.same, panel.opposed), (2, 2, 5))

    def test_reused_pair(self) -> None:
        """Collapse repeated lexical pairs into one slot with a fractional weight."""
        counts: Counts = {}
        exposure(counts, list("abcd"), "0", "1")
        exposure(counts, list("abef"), "12", "012")
        self.assertEqual(counts[("a", "b")], [2, 6, 2])
        self.assertEqual(counts[("a", "e")], [1, 3, 2])
        self.assertEqual(sum(v[1] for v in counts.values()), 24)

    def test_fixed_origin(self) -> None:
        """Allow fractional places, excluding unmatched and already acquired groups."""
        yes = lexical_fixture().marks("left", "right")
        no = lexical_fixture().marks("left", "west")
        first = Link("x", "y", 2, 1, 4, 7, 4, 3, 2, 1, 1, 3, yes)
        pool = [
            first,
            first._replace(step=1),
            first._replace(a=9),
            first._replace(y="z", step=0, left=5, marks=no),
        ]
        result = compare(pool, 2, "all")
        self.assertEqual(result["original"][0].value(0), 1)
        self.assertEqual(result["literal"][0].value(2), 0)
        self.assertEqual(result["anchor"][0].value(2), 0.5)
        self.assertEqual(result["anchor"][1].value(0), 0.5)

    def test_ranked(self) -> None:
        """Keep equal target weights with sparse competition and ties."""
        score = Sources()
        score.score(lexical_fixture(), "left", [["right", "west"], ["west", "turns"]])
        self.assertEqual(score.tally.value(0), 1)
        self.assertEqual(score.tally.value(2), 0.25)
        self.assertEqual(score.hits, 1)
        with self.assertRaises(ValueError):
            score.score(lexical_fixture(), "left", [["left"]])

    def test_mutual(self) -> None:
        """Give at least two distinct witnessed frames to a related pair."""
        _, sizes, counts = shared(
            ["a red x", "a red x", "a blue x", "b blue z", "b red z", "b gold z"]
        )
        self.assertEqual(counts[("blue", "red")], 2)
        self.assertEqual(rivals(sizes, counts)["blue"][0][1], "red")
        self.assertEqual(rivals(sizes, counts)["red"][0][1], "blue")

    def test_swap(self) -> None:
        """Match partner frequency band without retaining the partner or target."""
        data = [
            Selection("a", "b", 1, ["f"]),
            Selection("b", "a", 1, []),
            Selection("d", "c", 1, []),
            Selection("c", "d", 2, []),
        ]
        result = list(suggestions(data, "all"))
        self.assertIn(("swap", "a", ["c"]), result)
        self.assertIn(("runner", "a", ["f"]), result)
        self.assertNotIn(("with_swap", "c", ["d"]), result)

    def test_same_donor(self) -> None:
        """Average the alternative recipients after equalizing exposure."""
        rows = [
            Alternative("syn", 1, 5, 3, chosen=True),
            Alternative("unmarked", 2, 5, 4, chosen=False),
            Alternative("unmarked", 1, 5, 1, chosen=False),
        ]
        self.assertEqual(
            list(paired(rows, matched=False)), [("syn", "unmarked", 5, 6, 5)]
        )
        self.assertEqual(
            list(paired(rows, matched=True)), [("syn", "unmarked", 5, 6, 2)]
        )
