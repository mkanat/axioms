"""Protect positions, withheld evidence, table construction and sealed continuations."""

# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]  # Standard library.

from __future__ import annotations

import tempfile
import unittest
from collections import Counter
from pathlib import Path
from typing import ClassVar, override

from ai.training.revisions.spell import (
    __main__ as small,
)
from ai.training.revisions.spell import (
    additional,
    audit,
    columns,
    demo,
    echo,
    hidden,
    initials,
    metrics,
    panels,
    prepare,
    produce,
    seams,
    validate,
)
from ai.training.revisions.spell.answer import Reader, request
from ai.training.revisions.spell.prefix import Cursor, Site, emit
from ai.training.revisions.spell.spelling import (
    Rule,
    change,
    disjoint_edges,
    form,
    positions,
    visible,
)


class Spelling(unittest.TestCase):
    """Work on literal Masses with no mapping for letter classes."""

    def test_edges(self) -> None:
        """Prefer the left end when a repeated character is ambiguous."""
        self.assertEqual(disjoint_edges("aaaa", "aaa"), (3, 0))
        self.assertEqual(disjoint_edges("Éaa", "éaa"), (0, 2))
        self.assertTrue(form("O'Leary-Bélair"))
        self.assertFalse(form("ab--cd"))
        self.assertFalse(form("abc'"))
        self.assertIsNone(change("aa", "Aa"))
        self.assertIsNone(change("Alpha Beta", "Alpha Bi"))
        self.assertIsNone(change("apple", "apples apple"))

    def test_slots(self) -> None:
        """Support insertion, deletion and exact Start and End sentinels."""
        rule = Rule(1, 2, start=False, end=False, gone="", made=" ")
        self.assertEqual(change("sunlight", "sun light"), (rule, 3))
        self.assertEqual(rule.changes("cloudbank", 5), "cloud bank")
        self.assertEqual(list(rule.locations("lamp")), [1, 2, 3])
        self.assertIsNone(rule.changes("cloudbank", 0))
        self.assertEqual(positions("xv", 1, rule), ("x", "v", "", ""))
        op = Rule(1, 1, start=True, end=False, gone="A", made="a")
        self.assertEqual(positions("Abc", 0, op), ("", "b", None, "c"))
        end = Rule(1, 1, start=False, end=True, gone="s", made="")
        self.assertEqual(positions("trees", 4, end), ("e", "", "e", None))
        self.assertEqual(end.changes("books", 4), "book")
        self.assertEqual(visible("cloudbank", "cloud"), "")
        self.assertEqual(visible("cloud", "cloudbank"), "cloudb")
        self.assertEqual(visible("cloud", "Cloud"), "C")

    def test_start_ties_and_end(self) -> None:
        """Anchor through Start even if the nearby Masses occur more than once."""
        old = ("aa", "bb", "cc", "aa", "bb", "dd")
        c = Cursor(old)
        c.append("aa")
        c.append("bb")
        self.assertTrue(c.site.anchored)
        self.assertEqual(c.site.pos, 2)
        c = Cursor(old)
        c.append("extra")
        self.assertEqual(c.copy(), ())
        c.append("aa")
        c.append("bb")
        self.assertEqual(c.site, Site(2, 2, beginning=False, tied=True))
        self.assertFalse(c.site.anchored)
        self.assertEqual(request(c, "xyz"), "")
        c.append("dd")
        self.assertTrue(c.site.anchored)
        self.assertEqual(c.copy(), ("",))
        self.assertEqual(
            emit(old, 0, 2, "two words"), ("two", "words", "cc", "aa", "bb", "dd")
        )
        self.assertEqual(emit(old, 1), (*old[1:], ""))
        with self.assertRaisesRegex(ValueError, "append End"):
            c.append("")

    def test_delay(self) -> None:
        """Wait for both right positions before transferring any letter."""
        c = Cursor(("Ala", "in", "the", "Ala", "Aka"))
        for word in ("ala", "in"):
            c.append(word)
            self.assertEqual(c.history, [])
        c.append("the")
        self.assertEqual(c.history[0].observed, 3)
        self.assertEqual([(m.x, m.y) for m in c.moves()], [("Ala", "ala")])
        c.append("Ala")
        self.assertEqual([(m.x, m.y) for m in c.moves()], [("Aka", "aka")])

    def test_scores(self) -> None:
        """Distinguish abstention from End and count both gains on the same article."""
        table = metrics.Scores("before")
        for page, truth in ((4, ("",)), (4, ("",)), (5, ("a", ""))):
            table.add(page, truth, {"before": ("a", ""), "after": ("",)}, [])
        record = table.counts["all"].records[("after", "before")]
        self.assertEqual(
            record.fields(), [3, 2, 0, 0, 2, 2, 1, 0, 0, 1, 1, -1, 0, 0, 0]
        )
        self.assertFalse(metrics.hits(("",), ()).first)
        self.assertEqual(table.counts["first_page"].n, 2)


class Reciprocal(unittest.TestCase):
    """Require actual evidence of directed return."""

    def test_known(self) -> None:
        """Delete both endpoints and reject ties."""
        links = {"A": Counter(a=9, b=9), "a": Counter(A=8), "b": Counter(A=3)}
        self.assertNotIn("A", initials.strongest(links))
        self.assertFalse(hidden.seed(links, {"A"}))
        self.assertEqual(hidden.seed(links, {"b"}), {"a": "A", "A": "a"})

    def test_later_link(self) -> None:
        """Expose a second position only after accepting an earlier pair."""
        examples = []
        for j, ending in enumerate(("ar", "et", "os")):
            for a, b in [("AB", "ab"), ("ab", "AB"), ("BC", "bc"), ("bc", "BC")]:
                found = hidden.facts(j, a + ending, b + ending)
                if found:
                    examples.append(found)
        self.assertEqual(list(hidden.cascade(examples, {})), [])
        self.assertEqual(
            list(hidden.cascade(examples, {"A": "a", "a": "A"})),
            [{"B": "b", "b": "B"}, {"C": "c", "c": "C"}],
        )
        self.assertEqual(hidden.expand(examples[:8], {"A": "a", "a": "A"}), {})
        self.assertIsNone(hidden.facts(3, "ABcd", "abCde"))
        self.assertIsNone(hidden.facts(3, "Ala", "ala"))

    def test_second_partner(self) -> None:
        """An existing pair at one endpoint can block a supported second pair."""
        initial = {"A": "Á", "Á": "A", "B": "b", "b": "B"}
        examples = []
        for page, rest in enumerate(("aa", "ee", "ii")):
            for x, y in (("AB", "ab"), ("ab", "AB")):
                found = hidden.facts(page, x + rest, y + rest)
                if found:
                    examples.append(found)
        self.assertEqual(list(hidden.cascade(examples, initial)), [])
        self.assertEqual(
            list(additional.rounds(examples, initial)), [{"a": "A", "A": "a"}]
        )
        self.assertEqual(initial["A"], "Á")

    def test_small_tables(self) -> None:
        """Reproduce both documented continuations without the full corpus."""
        table = initials.Initials(small.DATA)
        replies = small.suggest(table, ("GOVERNMENT", "called"), (), "Go")
        self.assertEqual(replies["From characters"], ("Government", "called", ""))
        self.assertEqual(replies["From words"], ("Government", "called", ""))
        replies = small.suggest(table, ("Prime", "Minister", "called"), ("prime",))
        self.assertEqual(replies["From Start"], ("minister", "called", ""))


def fixture(folder: Path) -> Path:
    """Exercise Unicode, duplicated pages and contexts, and many vocabulary runs."""
    source = folder / "source.tsv"
    rows: list[tuple[int, int, int, int, str, str]] = []
    for i in range(6):
        ending = "la" if i % 2 else "mi"
        phrases = [
            (a + ending, b + ending)
            for a, b in (
                ("A", "a"),
                ("a", "A"),
                ("É", "é"),
                ("é", "É"),
                ("B", "b"),
                ("b", "B"),
                ("AB", "ab"),
                ("ab", "AB"),
            )
        ]
        phrases.extend(
            [
                ("Ala Bmi", "ala bmi"),
                ("ala bmi", "Ala Bmi"),
                ("Morning" + ending, "Morning " + ending),
                ("Dawn " + ending, "Dawn" + ending),
                ("Wide-" + ending, "Wide - " + ending),
                ("Ala in the Ala", "ala in the ala"),
                ("Ala in the Ala", "ala in the ala"),
                ("x y x y z", "extra x y z"),
                ("AA e", "AB"),
            ]
        )
        for x, y in phrases:
            r = len(rows)
            rows.append(
                (
                    21 + i,
                    501 + i,
                    r,
                    r,
                    "one more " + x + " next box",
                    "one more " + y + " next box",
                )
            )
    many = " ".join([*(f"z{k:04d}" for k in range(400)), "z0255", "z0255", "z0342"])
    rows.append((101, 909, len(rows), len(rows), many, many))
    with source.open("w", encoding="utf-8") as out:
        for row in rows:
            print(*row, sep="\t", file=out)
    return source


class Built(unittest.TestCase):
    """Test the real scanner, indexed lookup and prefix-limited writer together."""

    source: ClassVar[Path]
    folder: ClassVar[Path]
    reader: ClassVar[Reader]

    @classmethod
    @override
    def setUpClass(cls) -> None:
        """Force a small number of terms per memory run and build all inventories."""
        cls.folder = Path(cls.enterClassContext(tempfile.TemporaryDirectory()))
        cls.source = fixture(cls.folder)
        prepare.collect(cls.source, cls.folder, limit=23)
        columns.readings(cls.folder)
        echo.observe(cls.folder)
        initials.learn(cls.folder)
        seams.learn(cls.folder)
        hidden.learn(cls.folder)
        cls.reader = Reader(cls.folder)

    def test_all_rows(self) -> None:
        """Compare every compiled row with independent word slices."""
        counts = audit.verify(self.source, self.folder)
        self.assertGreater(counts["multiple"], 0)
        self.assertGreater(counts["vocabulary"], 400)
        self.assertGreater(counts["seams"], 0)

    def test_data(self) -> None:
        """Check duplicate suppression, block maxima, ties and Unicode."""
        self.assertEqual(self.reader.vocab.best_for("z"), ("z", 6))
        self.assertEqual(self.reader.vocab.best_for("z0"), ("z0255", 3))
        self.assertEqual(self.reader.vocab.best_for("z030"), ("z0300", 1))
        self.assertEqual(self.reader.vocab.both("z0255"), (3, 3))
        self.assertEqual(self.reader.vocab.best_for("Ø"), ("", 0))
        self.assertEqual(self.reader.literal.frequency("Ala\tala"), 6)
        self.assertEqual(self.reader.initials.alphabet.exchange("École"), "école")
        evidence = self.reader.initials.votes[("pair", "Ala", "Bmi")]
        self.assertEqual(evidence, echo.Tally(6, 0, 0))
        self.assertEqual(self.reader.initials.alphabet.link["A"], "a")

    def test_transfer(self) -> None:
        """Use the reverse of an observed split at a previously unseen join."""
        c = Cursor(("Beyond", "lake", "east"))
        prefix = "Beyondl"
        ask = self.reader.after(c, prefix)
        self.assertEqual(set(ask.methods), set(produce.METHODS))
        spaces = seams.Spaces(self.reader)
        join = spaces.join(c, prefix, ask)
        if join is None:
            self.fail("Expected join prompt")
        self.assertEqual(join.guesses["inverse"], ("Beyondlake", "east", ""))
        self.assertEqual(set(join.guesses), set(seams.JOIN))
        split = spaces.split(Cursor(("Red-room", "east")), "Red")
        if split is None:
            self.fail("Expected split prompt")
        self.assertEqual(split.guesses["run"], ("-", "room", "east", ""))
        self.assertEqual(set(split.guesses), set(seams.SPLIT))
        with self.assertRaisesRegex(ValueError, "first differing"):
            self.reader.after(c, "Beyondlake")

    def test_all_prompts(self) -> None:
        """Rerun every issued answer after cutting off or replacing future words."""
        paths = produce.Files(self.source, self.folder, self.folder / "output")
        produce.run(paths)
        counts = validate.challenge(paths, 1000)
        self.assertEqual(set(counts), set(produce.Books._fields))
        first = next(panels.rows(paths))
        self.assertTrue(first.copy(2))
        self.assertTrue(first.origins[2] & produce.ACTIVE)

    def test_live(self) -> None:
        """Use the same interfaces for a new pair of prompts with no reference."""
        turn = demo.ask(self.reader, ("Ala", "Bmi", "east"), ("ala",))
        self.assertEqual(turn.control, ("Bmi", "east", ""))
        self.assertEqual(turn.answer, ("bmi", "east", ""))
        pair = demo.ask(self.reader, ("Beyond", "lake", "east"), (), "Beyondl")
        self.assertEqual(pair.answer, ("Beyondlake", "east", ""))
        self.assertEqual(demo.display(("",)), "<end>")
        self.assertEqual(demo.display(()), "<abstain>")
        with self.assertRaisesRegex(ValueError, "individual nonempty"):
            demo.ask(self.reader, ("Ala\tBmi",), ())


if __name__ == "__main__":
    unittest.main()
