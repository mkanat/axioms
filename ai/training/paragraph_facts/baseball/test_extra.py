"""Check the second cohort against artificial records and prior spellings."""

# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]  # Standard library tests.

from __future__ import annotations

import hashlib
import tempfile
import unittest
from collections import Counter
from pathlib import Path
from unittest.mock import patch

from ai.training.paragraph_facts.baseball import extra, prepare
from ai.training.paragraph_facts.baseball.test_prepare import sample


class Selection(unittest.TestCase):
    """Only the original incomplete-game-date exclusion is eligible."""

    def test_incomplete_games(self) -> None:
        """Include either missing endpoint, both missing, and invalid dates."""
        rows = [
            sample(playerID="b", nameFirst="Bea", debut=""),
            sample(playerID="c", nameFirst="Cora", finalGame="1952-00-00"),
            sample(playerID="a", nameFirst="Ada", debut="", finalGame=""),
        ]
        counts: Counter[str] = Counter()
        selected = extra.select(rows, set(), counts)
        self.assertEqual([r["playerID"] for r in selected], ["a", "b", "c"])
        self.assertEqual(counts["missing both"], 1)
        self.assertEqual(counts["missing debut only"], 1)
        self.assertEqual(counts["missing final only"], 1)
        self.assertEqual(counts["same city label"], 3)
        self.assertEqual(prepare.select(rows, set(), Counter()), [])

    def test_other_exclusions(self) -> None:
        """Reject complete game dates, even if reversed or beyond the cutoff."""
        for row in (
            sample(),
            sample(debut="1960-01-01"),
            sample(finalGame="2023-01-01"),
            sample(debut="", nameFirst=""),
            sample(debut="", nameLast=" "),
            sample(debut="", birthCity=""),
            sample(debut="", deathCity=" "),
            sample(debut="", birthYear="932"),
            sample(debut="", deathYear="1932"),
            sample(debut="", deathYear="2023"),
        ):
            with self.subTest(row=row):
                self.assertEqual(extra.select([row], set(), Counter()), [])

    def test_namesakes_and_prior_spellings(self) -> None:
        """Tokenize and fold all names before excluding any records."""
        row = sample(debut="", nameLast="O\u2019Green")
        namesake = sample(playerID="p2", nameFirst="j .", deathCity="")
        self.assertEqual(extra.select([row, namesake], set(), Counter()), [])
        self.assertEqual(extra.select([row], {"j . o'green"}, Counter()), [])
        self.assertEqual(extra.select([row], {"o'green"}, Counter()), [row])

    def test_previous(self) -> None:
        """Verify the first roster and union it with both earlier name sets."""
        digest = hashlib.sha256(b"b100\tJ. O'Green\n").hexdigest()
        with (
            patch.object(extra, "masked", return_value={"earlier one"}),
            patch.object(extra, "earlier", return_value={"group": {"earlier two"}}),
            patch.object(prepare, "OUTPUTS", {"people.tsv": digest}),
        ):
            self.assertEqual(
                extra.previous([sample()]),
                {"earlier one", "earlier two", "j . o'green"},
            )
            with self.assertRaisesRegex(ValueError, "Unexpected people.tsv"):
                extra.previous([sample(debut="")])


class Files(unittest.TestCase):
    """Check the scoring columns and isolation from the first panel."""

    def test_extra_outputs(self) -> None:
        """Check both hashes before writing any new files."""
        selected = [sample(debut="", birthCity="Cité, East")]
        people = b"b100\tJ. O'Green\n"
        answers = "b100\t1932\t2022\tCité, East\tHill, East (old)\n".encode()
        expected = {
            "extra-people.tsv": hashlib.sha256(people).hexdigest(),
            "extra-answers.tsv": "",
        }
        with (
            tempfile.TemporaryDirectory() as directory,
            patch.object(extra, "OUTPUTS", expected),
        ):
            path = Path(directory)
            with self.assertRaisesRegex(ValueError, "Unexpected extra-answers.tsv"):
                extra.write(path, selected)
            self.assertEqual(list(path.iterdir()), [])
            expected["extra-answers.tsv"] = hashlib.sha256(answers).hexdigest()
            extra.write(path, selected)
            self.assertEqual({p.name for p in path.iterdir()}, set(expected))
            self.assertEqual((path / "extra-people.tsv").read_bytes(), people)
            self.assertEqual((path / "extra-answers.tsv").read_bytes(), answers)
