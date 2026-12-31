"""Check that title boundaries, internal spaces and novelty are distinct tests."""

# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]  # Standard library test suite.

from __future__ import annotations

import csv
import unittest
from collections import Counter, defaultdict
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.boundaries.run import Boundary
from ai.training.unspaced_titles.bare import pieces
from ai.training.unspaced_titles.cross import left
from ai.training.unspaced_titles.limits import within
from ai.training.unspaced_titles.novelty import project, scan
from ai.training.unspaced_titles.run import Rules, discover, freeze, inside, sample
from ai.training.unspaced_titles.score import (
    Example,
    accessible,
    checked,
    gaps,
    scores,
    summarize,
)


class TestUnspaced(unittest.TestCase):
    """Use a toy stream whose answer names never enter the learner."""

    @staticmethod
    def rules() -> Rules:
        """Allow two markers, then erase their surrounding spaces."""
        main = Boundary("the", frozenset({"is", "was"}))
        joined = Boundary("the", frozenset({"isa", "wasa"}))
        return Rules({"edge": main}, {"raw": main, "joined": joined})

    def test_projection(self) -> None:
        """Drop non-ASCII characters and digits inside tokens and between them."""
        self.assertEqual(project("Île-de-France , 14e".encode()), "ledefrance e")
        self.assertEqual(project(b"() 3 - 5"), "")
        self.assertEqual(project(b"US 2 . Air - Force"), "us air force")

    def test_no_reference(self) -> None:
        """Learn and save outputs without metadata or supplied token cuts."""
        with TemporaryDirectory() as temp, redirect_stdout(StringIO()):
            path = Path(temp)
            training = path / "train.txt"
            rows = [f"x{i} p q" for i in range(33)]
            rows[16] = ""
            training.write_text("\n".join(rows) + "\n", encoding="ascii")
            self.assertEqual(len(list(sample(training))), 2)
            self.assertEqual(len(list(sample(training, 8))), 2)
            rules = discover(training)
            self.assertIn("p", rules.units["edge"].markers)
            query = path / "dev.txt"
            query.write_text("\nalpha beta p q\n", encoding="ascii")
            target = path / "guesses"
            freeze(query, rules, target)
            with target.open(encoding="ascii") as stream:
                records = list(csv.DictReader(stream, delimiter="\t"))
            self.assertEqual([r["edge"] for r in records], ["", "alpha beta"])

    def test_letter_transfer(self) -> None:
        """Direct string search can find a false ending inside an intact word."""
        rules = self.rules()
        guessed = rules.guess(["The", "Paris", "is", "a", "city"])
        self.assertEqual(guessed["edge"], "paris")
        self.assertEqual(guessed["raw"], "par")
        self.assertEqual(guessed["joined"], "paris")
        self.assertEqual(inside(["thea", "bc", "def"], 3, 4), "a bc d")
        for key in ("edge", "raw", "joined"):
            self.assertEqual(
                guessed[key], rules.guess(["the", "paris", "is", "a", "city"])[key]
            )

    def test_ceiling(self) -> None:
        """Locate an endpoint even when the interior is split differently."""
        self.assertEqual(
            accessible(["the", "newy", "ork", "is"], "new york", "the"),
            (True, True, False),
        )
        self.assertEqual(
            accessible(["new", "yorkis"], "new york", "the"), (True, False, False)
        )
        self.assertEqual(accessible([], "", "the"), (False, False, False))
        self.assertEqual(accessible(["a"] * 19, "a" * 17, ""), (True, False, False))

    def test_marker_start(self) -> None:
        """Find a marker even across several units, keeping the left edge fixed."""
        rule = Boundary("the", frozenset({"isa"}))
        self.assertEqual(left(["the", "paris", "is", "a"], rule), "paris")
        self.assertEqual(left(["the", "city", "isafine"], rule), "city")
        self.assertEqual(left(["parisand", "more"], rule), "")
        self.assertEqual(left(["a"] * 16 + ["isa"], rule), " ".join(["a"] * 16))
        self.assertEqual(left(["a"] * 17 + ["isa"], rule), "")

    def test_range(self) -> None:
        """Allow the marker to start inside a unit within the original range."""
        rule = Boundary("the", frozenset({"isa"}))
        words = ["the", "polar", "bearisa", "mammal"]
        self.assertEqual(within(words, rule, whole_first=True), "polar bear")
        self.assertEqual(within(["catisa"], rule, whole_first=True), "")
        self.assertEqual(within(["catisa"], rule, whole_first=False), "cat")
        self.assertEqual(within(["a"] * 17 + ["isa"], rule, whole_first=False), "")

    def test_spaces(self) -> None:
        """Score absent, correct and partly segmented examples separately."""
        rules = self.rules()
        one = rules.guess(["The", "New", "Y", "ork", "is", "a", "city"])
        two = rules.guess(["The", "New", "York", "is", "a", "city"])
        example = Example(
            "new york",
            "thenewyorkisacity",
            "the new y ork is a city",
            "the new york is a city",
            novel=True,
        )
        summary: dict[str, Counter[str]] = defaultdict(Counter)
        summarize(summary, example, one, two)
        self.assertEqual(summary["new letters multiple"]["rows"], 1)
        self.assertEqual(summary["all"]["inferred"], 1)
        self.assertEqual(summary["all"]["inferred exact"], 0)
        self.assertEqual(summary["all"]["given exact"], 1)
        self.assertEqual(gaps("new y ork"), {3, 4})
        methods: dict[str, Counter[str]] = defaultdict(Counter)
        scores(methods, "check", one, "new york")
        scores(methods, "check", rules.guess([]), "")
        record = methods["check edge"]
        self.assertEqual(record["n"], 2)
        self.assertEqual(record["letters"], 1)
        self.assertEqual(record["correct cuts"], 1)
        self.assertEqual(record["all cuts"], 2)
        self.assertEqual(record["reference cuts"], 1)

    def test_novelty(self) -> None:
        """The letter scan must find any interior offset and respect row edges."""
        with TemporaryDirectory() as temp:
            source = Path(temp) / "train.letters"
            source.write_bytes(b"PreKNOWN\n\nNameOnly\n")
            repeated = {b"preknown\n", b"other\n"}
            result = scan(
                {"reknown", "knownname", "name", "eon", "n"},
                source,
                Path(temp),
                repeated,
            )
            self.assertEqual(repeated, {b"other\n"})
            self.assertEqual(result, {"reknown", "name", "eon", "n"})
            self.assertEqual(list(pieces(source, 3)), [["pre", "kno", "wn"]])

    def test_different_lead(self) -> None:
        """Reject a misaligned spacing comparison or mismatched novelty label."""
        row = checked("a b", "Ab", "Ab", "A b", "a b\t0\t1")
        self.assertTrue(row.novel)
        self.assertTrue(row.duplicate)
        with self.assertRaisesRegex(ValueError, "Changed letters"):
            checked("a b", "Ab", "AB", "A b", "a b\t0\t1")
        with self.assertRaisesRegex(ValueError, "Mismatched novelty"):
            checked("a b", "Ab", "Ab", "A b", "ab\t0\t1")
