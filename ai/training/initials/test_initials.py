"""Verify letter and word directions, choice of origins and comparisons on tiny cases."""

# ruff: file-ignore[pytest-unittest-assertion]  # Use only unittest.

from __future__ import annotations

import contextlib
import io
import unittest
from importlib.util import find_spec
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING
from unittest.mock import patch

from ai.training.initials import inventory
from ai.training.initials.again import uses
from ai.training.initials.collect import compress, positions
from ai.training.initials.controls import marked
from ai.training.initials.discover import Shape, align
from ai.training.initials.inventory import (
    ENDMARK,
    FAMILIES,
    LITERAL,
    following,
    project,
)
from ai.training.initials.novel import alignment
from ai.training.initials.scan import Example
from ai.training.initials.score import Comparison
from ai.training.initials.write import Choice, Lookup, Reading, endings, load

if TYPE_CHECKING:
    from ai.training.initials.write import Table

PRIOR = ("a", "League", "of", "Spring", "Dancers")
SKIP = {"of"}


def lookup() -> Lookup:
    """Make a shape with six matching projections and three dates in twenty rows."""
    tables: dict[tuple[str, str], Table] = {
        (a, b): {}
        for a in (*FAMILIES, *LITERAL)
        for b in ("z", "pair", "w", "mask", "rules")
    }
    x = project(PRIOR, SKIP)
    tables[("revised", "z")][x.revised] = Choice(20, 3, "born")
    tables[("revised", "pair")][x.revised] = Choice(20, 2, "born 1901")
    tables[("revised", "w")][x.revised] = Choice(7, 2, "LBA")
    tables[("revised", "mask")][x.revised] = Choice(6, 6, "1011")
    tables[("revised", "rules")][x.revised] = Choice(20, 6, "1011")
    tables[("one", "mask")][x.one] = Choice(1, 1, "11")
    return Lookup(tables, SKIP, {})


class LetterColumns(unittest.TestCase):
    """Check the discovery survey and projected positions without a dictionary."""

    def test_distances(self) -> None:
        """Keep signed direction, letter number and word order distinct."""
        left = ["Orange", "Tulip", "Field", "(", "OTF", ")"]
        self.assertIn((Shape("upper", -1, 1, 1, 1), 4), set(align(left)))
        self.assertIn((Shape("upper", -1, 1, 1, -1), 4), set(align([*left[:4], "FTO"])))
        self.assertIn(
            (Shape("upper", 1, 1, 1, 1), 0), set(align(["OTF", "(", *left[:3]]))
        )
        self.assertIn((Shape("upper", -1, 1, -1, 1), 4), set(align([*left[:4], "EPD"])))
        self.assertEqual(list(align(["OTF", "Orange", "Tulip"])), [])

    def test_reversible(self) -> None:
        """A backward search picks the nearest earlier letter even in repeated uses."""
        self.assertEqual(positions(PRIOR, "LSD"), "1011")
        self.assertEqual(compress(PRIOR, "1011"), "LSD")
        self.assertEqual(endings(PRIOR, "1011"), "EGS")
        self.assertEqual(positions(("Old", "One", "Day"), "OD"), "11")
        self.assertEqual(positions(("Old", "One", "Day"), "OO"), "")
        self.assertEqual(positions(("One", *("gap",) * 9, "Day"), "OD"), "")
        self.assertEqual(compress(("One", "é"), "11"), "")
        self.assertEqual(compress(("One", "é", "Day"), "101"), "OD")
        self.assertEqual(compress(("One",), "11"), "")

    def test_visible(self) -> None:
        """Fixed visible positions give exactly the same inputs beside any future."""
        x = Example(1, 5, PRIOR, ("LSD", ")"))
        y = x._replace(later=("born", "1901"))
        self.assertEqual(x.answer(), "LSD")
        self.assertEqual(y.answer(), "")
        self.assertEqual(
            Reading(x.prior, lookup()).answers(), Reading(y.prior, lookup()).answers()
        )
        self.assertEqual(marked(PRIOR, SKIP), "___lUsUU")
        self.assertEqual(marked((".",), {"."}), "_______.")
        self.assertEqual(following((), 2), ENDMARK)
        self.assertEqual(following(("No",), 2), "No " + ENDMARK)

    def test_later(self) -> None:
        """Exclude the answer and later identical labels without erasing ordinary uses."""
        e = Example(2, 1, ("Sun",), ("ABC", ")", "ABC"))
        lines = [["ABC"], ["Sun", "(", "ABC", ")", "ABC"], ["(", "ABC", ")", "DEF"]]
        before, after, other = uses(lines, 1, e)
        self.assertIn("ABC", before)
        self.assertIn("ABC", after)
        self.assertIn("DEF", other)
        self.assertNotIn("ABC", other)

    def test_exposure(self) -> None:
        """Report true support for a long plus short pair separately from the short."""
        q = Example(1, 5, PRIOR, ("LSD", ")"))
        self.assertEqual(alignment(q, "LSD", set(), set()), ("gaps", "new_pair"))
        self.assertEqual(
            alignment(q, "LSD", set(), {"LSD"}), ("gaps", "new_pair", "old_short")
        )
        self.assertEqual(
            alignment(q, "LSD", {(PRIOR[1:], "LSD")}, {"LSD"}), ("gaps", "reused")
        )
        self.assertEqual(alignment(q, "LBS", set(), set()), ("unaligned",))


class Writing(unittest.TestCase):
    """Test competition between a literal and a projected spelling."""

    def test_one_witness(self) -> None:
        """When the literal column has one observation it cannot lose a strict vote."""
        r = Reading(PRIOR, lookup())
        self.assertEqual(r.given_form()["case"], "SD")
        self.assertEqual(r.given_form()["skip"], "LSD")
        self.assertEqual(r.open("z")["revised"], "LSD")
        self.assertEqual(r.open("pair")["revised"], "LSD )")
        self.assertEqual(r.open("pair")["prefer"], "born 1901")
        self.assertEqual(r.open("pair")["#prefer"], "0")
        self.assertEqual(r.open("pair")["seen"], "LSD )")

    def test_competition(self) -> None:
        """Use all local projections against the most frequent observed continuation."""
        a = lookup()
        a.tables[("one", "z")]["Dancers"] = Choice(10, 2, "born")
        a.tables[("one", "mask")]["Dancers"] = Choice(3, 2, "11")
        self.assertEqual(Reading(PRIOR, a).open("z")["prefer"], "LSD")
        a.tables[("two", "z")]["Spring Dancers"] = Choice(10, 3, "of")
        r = Reading(PRIOR, a)
        self.assertEqual(r.open("z")["revised"], "of")
        self.assertEqual(r.open("z")["prefer"], "of")
        self.assertFalse(Choice(40, 12, "foo").beats(Choice(10, 3, "bar")))

    def test_pairing(self) -> None:
        """Preserve page ties and distinguish two wrong answers."""
        c = Comparison()
        c.add("1", "x", "y", "x")
        c.add("2", "y", "x", "x")
        c.add("3", "y", "x", "z")
        c.add("3", "x", "x", "x")
        self.assertEqual(c.totals(), (3, 1, 1, 0, 1, 1, 1, -1, 1))

    @unittest.skipUnless(
        find_spec("duckdb"), "Requires the optional corpus preparation dependency"
    )
    def test_ties_and_empty_cells(self) -> None:
        """A literal quote survives the SQL count and alphabetic ties sort in order."""
        with TemporaryDirectory() as d:
            work = Path(d)
            data = work / "mini.tsv"
            data.write_text(
                "___lllUU\t___lllUU\tProgram\tArts Program\tSchool Arts Program\tSAP\tSAP\t111\tSAP )\n"
                "___lllUU\t___lllUU\tProgram\tArts Program\tHuman Arts Program\tHAP\tHAP\t111\tHAP )\n"
                '___lllUU\t___lllUU\t"\t"\t"\t"\t\t\t" (\n',
                encoding="utf-8",
            )
            with (
                patch.object(inventory, "WORK", work),
                patch.object(inventory, "PROJECTIONS", data),
                contextlib.redirect_stdout(io.StringIO()),
            ):
                inventory.aggregate()
            self.assertEqual(
                load(work / "simple.z", None)["___lllUU"], Choice(3, 1, '"')
            )
            self.assertEqual(
                load(work / "simple.mask", None)["___lllUU"], Choice(2, 2, "111")
            )
            self.assertEqual(
                load(work / "two.pair", None), {"Arts Program": Choice(2, 1, "HAP )")}
            )
            self.assertEqual(load(work / "three.z", None), {})
            self.assertEqual(len(load(work / "three.mask", None)), 2)
