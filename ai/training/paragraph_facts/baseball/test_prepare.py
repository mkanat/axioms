"""Exercise the panel rules offline with synthetic records."""

# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]  # Standard library tests.

from __future__ import annotations

import hashlib
import tempfile
import unittest
from collections import Counter
from pathlib import Path
from unittest.mock import patch

from ai.training.paragraph_facts.baseball import prepare


def sample(**changes: str) -> prepare.Row:
    """Supply an eligible player from two towns with identical names."""
    return {
        "playerID": "b100",
        "nameFirst": "J.",
        "nameLast": "O'Green",
        "nameGiven": "Joseph Michael",
        "birthYear": "1932",
        "deathYear": "2022",
        "debut": "1952-02-29",
        "finalGame": "1952-02-29",
        "birthCity": "Hill, East (old)",
        "deathCity": "Hill, East (old)",
        "birthState": "FL",
        "deathState": "CA",
        "birthCountry": "USA",
        "deathCountry": "USA",
        **changes,
    }


class Selection(unittest.TestCase):
    """Test the name, date and label boundaries separately."""

    def test_keeps_raw_cities_and_equal_dates(self) -> None:
        """Retain same-day debuts and final games, and preserve punctuation."""
        counts: Counter[str] = Counter()
        (entry,) = prepare.select([sample()], set(), counts)
        self.assertEqual(entry.name, "J. O'Green")
        self.assertEqual(
            entry.answers,
            ("1932", "2022", "Hill, East (old)", "Hill, East (old)", "1952", "1952"),
        )
        self.assertEqual(counts["same city label"], 1)
        self.assertEqual(counts["same label with different state or country"], 1)
        self.assertEqual(counts["same game date"], 1)

    def test_namesake_anywhere(self) -> None:
        """Even an ineligible namesake excludes the other player."""
        for death in ("2021", ""):
            other = sample(
                playerID="a001",
                nameFirst="j .",
                nameLast="O\u2019GREEN",
                deathYear=death,
            )
            self.assertEqual(prepare.select([sample(), other], set(), Counter()), [])

    def test_prior_complete_name(self) -> None:
        """Prior exact spellings exclude a player while surnames alone do not."""
        self.assertEqual(prepare.select([sample()], {"j . o'green"}, Counter()), [])
        self.assertEqual(len(prepare.select([sample()], {"o'green"}, Counter())), 1)

    def test_missing_fields(self) -> None:
        """Missing dates, either city or either part of the name exclude a row."""
        for field in (
            "nameFirst",
            "nameLast",
            "birthYear",
            "deathYear",
            "birthCity",
            "deathCity",
            "debut",
            "finalGame",
        ):
            with self.subTest(field=field):
                row = sample(**{field: " "})
                self.assertEqual(prepare.select([row], set(), Counter()), [])

    def test_invalid_dates(self) -> None:
        """Reject partial and impossible dates, reversals and dates past 2022."""
        for changes in (
            {"birthYear": "932"},
            {"deathYear": "2023"},
            {"deathYear": "1932"},
            {"deathYear": "1900"},
            {"debut": "1951-02-29"},
            {"finalGame": "1952-00-00"},
            {"finalGame": "19520229"},
            {"debut": "1952-03-01"},
            {"finalGame": "2023-01-01"},
        ):
            with self.subTest(changes=changes):
                self.assertEqual(
                    prepare.select([sample(**changes)], set(), Counter()), []
                )


class Files(unittest.TestCase):
    """Verify source caching and table formats without a network connection."""

    def test_bad_payload(self) -> None:
        """A successful HTTP response can still be an error page."""
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "People.csv"
            data = b"<html>Unavailable</html>"
            with (
                patch.object(prepare, "download", return_value=data),
                self.assertRaisesRegex(ValueError, "People.csv snapshot"),
            ):
                prepare.records(path)
            self.assertFalse(path.exists())
            path.write_bytes(data)
            with self.assertRaisesRegex(ValueError, "People.csv snapshot"):
                prepare.records(path)

    def test_valid_cache(self) -> None:
        """Verify the BOM and quoted commas, fetching the original bytes only once."""
        data = '\ufeffplayerID,birthCity\r\nb100,"Hill, East"\r\n'.encode()
        with (
            tempfile.TemporaryDirectory() as directory,
            patch.object(prepare, "SOURCE", hashlib.sha256(data).hexdigest()),
            patch.object(prepare, "download", return_value=data) as download,
        ):
            path = Path(directory) / "People.csv"
            first = prepare.records(path)
            self.assertEqual(first, [{"playerID": "b100", "birthCity": "Hill, East"}])
            self.assertEqual(prepare.records(path), first)
            self.assertEqual(path.read_bytes(), data)
            download.assert_called_once_with()

    def test_separate_files(self) -> None:
        """Check column order, UTF-8, lexical ordering, and both digest gates."""
        rows = [
            sample(playerID="p2", nameFirst="Bea", nameLast="North"),
            sample(playerID="p10", nameFirst="Joé", nameLast="South"),
        ]
        entries = prepare.select(rows, set(), Counter())
        people = "p10\tJoé South\np2\tBea North\n".encode()
        answers = b"".join(
            player + b"\t1932\t2022\tHill, East (old)\tHill, East (old)\t1952\t1952\n"
            for player in (b"p10", b"p2")
        )
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)
            expected = {
                "people.tsv": hashlib.sha256(people).hexdigest(),
                "answers.tsv": "",
            }
            with (
                patch.object(prepare, "OUTPUTS", expected),
                self.assertRaisesRegex(ValueError, "Unexpected answers.tsv"),
            ):
                prepare.write(path, entries)
            self.assertEqual(list(path.iterdir()), [])
            expected["answers.tsv"] = hashlib.sha256(answers).hexdigest()
            with patch.object(prepare, "OUTPUTS", expected):
                prepare.write(path, entries)
            self.assertEqual((path / "people.tsv").read_bytes(), people)
            self.assertEqual((path / "answers.tsv").read_bytes(), answers)

    def test_invalid_tsv(self) -> None:
        """Fail visibly if a source field would add a column or line."""
        for value in ("Mid\tTown", "Mid\rTown", "Mid\nTown"):
            with self.assertRaisesRegex(ValueError, "Invalid TSV field"):
                prepare.tsv([(value,)])
