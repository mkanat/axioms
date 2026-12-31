"""Exercise the entire local method on artificial, deliberately short articles."""

# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]

from __future__ import annotations

import unittest
from unittest.mock import patch

from ai.training.paragraph_facts import learn, placements, write
from ai.training.paragraph_facts.challenge import templates
from ai.training.paragraph_facts.learn import Association, Positions
from ai.training.paragraph_facts.readers import render
from ai.training.paragraph_facts.run import Request, Source, answer
from ai.training.paragraph_facts.score import Item, Key
from ai.training.paragraph_facts.write import (
    Article,
    Draw,
    Link,
    Name,
    Offer,
    Rules,
    from_opening,
    names,
    unmatched,
)

FIRST = Association("rose", 4, 120, 5)
LAST = Association("fell", 4, 1, 140)
LINK = Link(FIRST, "rose", "fell", "risings", "fallings", 1, "at")
ROWS = (
    "First Subject 1909 1950 .",
    "A neighbor rose at North Port .",
    "First Subject rose in 1910 at South East Park .",
    "Later First Subject fell at West City in 1950 .",
    "",
    "1910 risings",
    "1950 fallings",
)


def artificial() -> Rules:
    """Present only invented observed associations to the usual procedure."""

    def read(_stride: int, view: str) -> list[Association]:
        if view == "long":
            return [FIRST, LAST, Association("rising", 4, 100, 8)]
        if view == "right":
            return [
                Association("risings", 4, 100, 0),
                Association("fallings", 4, 1, 120),
            ]
        return []

    with (
        patch.object(write, "read", side_effect=read),
        patch.object(write, "headings", return_value={(4, 0): "at", (4, 1): "at"}),
    ):
        return Rules(1)


class Study(unittest.TestCase):
    """Test discovery without any external data files."""

    def test_pair(self) -> None:
        """Repeated decimal Masses occupy one opening position per width."""
        self.assertEqual(
            learn.first_two("7 7 1934 1934 2 1923 5 1911 1234567 00"),
            {1: ["7", "2"], 4: ["1934", "1923"], 2: ["00"]},
        )
        result = learn.collect(
            (
                "111 222 1",
                "1 now",
                "111 alpha",
                "beta 222",
                "111 alpha . beta 222",
                "111 alpha . beta 222",
            )
        )
        self.assertEqual(result[("right", 3, 0)], {"alpha"})
        self.assertEqual(result[("left", 3, 1)], {"beta"})
        self.assertEqual(result[("long", 3, 0)], {"alpha"})
        self.assertNotIn(("all", 1, 0), result)

    def test_cutoffs(self) -> None:
        """The prior width and possible new origins use different comparisons."""
        points = [
            FIRST,
            LAST,
            Association("rose", 2, 101, 0),
            Association("weaker", 4, 55, 45),
        ]
        pos = Positions(points, more=True)
        self.assertEqual(pos.cue(["weaker", "ROSE"]), FIRST)
        self.assertEqual(pos.origins[(4, 0)], FIRST)
        self.assertEqual(Positions(points).choices["rose"].width, 2)
        self.assertIsNone(Positions([Association("rare", 4, 99, 0)]).cue(["rare"]))

    def test_distance(self) -> None:
        """Check final positions, signs, the exact cutoff and sentence boundaries."""
        words = ["rose", *(["w"] * 22), "in", "A", "at", "B", "!", "at", "C"]
        self.assertEqual(list(placements.continuations(words, 0)), ["in"])
        self.assertEqual(
            list(placements.near(["11", "rose", "14", ".", "18"], 1)), ["11", "14"]
        )
        pos = Positions([FIRST, LAST])
        rows = (
            "1910 1950",
            "rose in 1910 at West . at Miss",
            "First fell 1950 at North",
            "rose 1950 in East .",
        )
        actual = placements.observations(rows, pos)
        self.assertEqual(actual[(4, 0)], {"at"})
        self.assertEqual(actual[(4, 1)], {"at"})


class Continuation(unittest.TestCase):
    """Check answers, source placement, projection and control conditions."""

    def test_whole_name(self) -> None:
        """A run need not have the same length as any known answer."""
        self.assertEqual(
            list(names(["in", "New", "Port", "."], 1, 50)),
            [Name("New Port", 51, 53, 1, 1, "in")],
        )
        row = Article(("across West South Park in 1910 .", "1910 at Q"))
        long, short = row.intervals
        self.assertEqual(row.closest(long, "1910", "sentence", 0), -2)
        self.assertEqual(row.closest(short, "1910", "sentence", 0), 2)
        self.assertIsNone(row.closest(long, "1910", "sentence", 1))
        self.assertIsNone(row.closest(long, "west", "sentence", 0))

    def test_witness(self) -> None:
        """One joint spelling displaces one closer word with no matching year."""
        dates = from_opening(ROWS, LINK)
        self.assertEqual(dates.chosen(), Draw("1910", 5))
        self.assertEqual(dates.opening, Draw("1909", 0))
        self.assertEqual(dates.crossed(), Draw("1950", 6))
        self.assertEqual(from_opening(ROWS[:4], LINK).chosen(), dates.opening)
        q = Request("First Subject", "The rising of First Subject was at")
        data = Source(ROWS, ("Other", "A rose at Spare ."))
        out = answer(artificial(), q, data)
        self.assertIsNone(out.choices["lead"])
        self.assertIsNone(out.choices["literal"])
        self.assertEqual(
            out.choices["both"],
            Offer(Name("South East Park", 18, 21, 2, 6, "at"), 4, 2),
        )
        self.assertEqual(out.choices["both"], out.choices["through10"])
        key = Key(
            ("south east park", "west city"), ("1910", "1950"), ("a", "b"), ("a", "b")
        )
        entry = Item("1", "2", 0, q, out, key)
        self.assertTrue(entry.correct())
        self.assertEqual(entry.word("opening"), "north port")
        self.assertEqual(entry.word("displaced"), "spare")
        self.assertEqual(entry.changed("word"), 1)
        self.assertFalse(entry.correct("lead"))
        self.assertEqual(entry.year(), "1910")
        self.assertEqual(entry.year("crossed"), "1950")

    def test_unit(self) -> None:
        """Crossing a mark and crossing a row can give different wrong answers."""
        source = Article(("First rose . at Other", "", "at Another ."))
        self.assertIsNone(source.choose("rose", "at"))
        self.assertEqual(
            source.choose("rose", "at", unit="paragraph"),
            Offer(source.intervals[1], 3, None),
        )
        source = Article(("First rose .", "", "at Another ."))
        self.assertIsNone(source.choose("rose", "at", unit="paragraph"))
        self.assertEqual(
            source.choose("rose", "at", unit="flat"),
            Offer(source.intervals[1], 3, None),
        )
        self.assertIsNone(
            Article(("rose " + "w " * 23 + "at Name",)).choose("rose", "at")
        )

    def test_identity(self) -> None:
        """Two different occurrences of the same uppercase run can disagree."""
        source = Article(("rose at A . rose near me at B . 1910 at B .",))
        self.assertEqual(
            source.choose("rose", "at", "1910"), Offer(source.intervals[0], 2, None)
        )
        self.assertEqual(
            source.independent("rose", "at", "1910"), Offer(source.intervals[1], 4, 2)
        )

    def test_roles(self) -> None:
        """A visible subject can itself contain a cue."""
        self.assertEqual(unmatched("Fell", "Fell rose"), ["rose"])
        self.assertEqual(unmatched("FeLL", "fell rose"), ["rose"])
        with self.assertRaises(ValueError):
            unmatched("missing", "a different title")
        self.assertFalse(
            answer(artificial(), Request("Fell", "Fell rose"), Source((), ())).choices
        )
        self.assertEqual(len(templates()), 12)

    def test_source(self) -> None:
        """A displayed passage must contain the proposed answer at the logged offset."""
        q = Request("X", "X rose at")
        entry = Offer(Name("South Town", 4, 6, 1, 4, "at"), None, None)
        source = "An item . at South Town . More ."
        self.assertTrue(render(q, source, entry).endswith("at South Town ."))
        with self.assertRaises(ValueError):
            render(q, source.replace("South Town", "Rather Else"), entry)


if __name__ == "__main__":
    unittest.main()
