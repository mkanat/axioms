"""Verify state expansion offline with fictional postal codes and subjects."""

# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]  # Standard library tests.

from __future__ import annotations

import hashlib
import tempfile
import unittest
from collections import Counter
from pathlib import Path
from unittest.mock import patch

from ai.training.paragraph_facts.baseball import states

NAMES = {"QX": "Old Valley", "QY": "New Valley"}
HEADER = b"<tr><th>State/Possession</th><th>Abbreviation</th></tr>"
FIRST = b"<tr><td>Old&nbsp; Valley </td><td><b>QX</b></td></tr>"
SECOND = b"<tr><td>New Valley</td><td>QY</td></tr>"
TABLE = b"<table>" + HEADER + SECOND + FIRST + b"</table>"
REFERENCE = hashlib.sha256(b"QX\tOld Valley\nQY\tNew Valley\n").hexdigest()


def sample(**changes: str) -> dict[str, str]:
    """Include a mixed-case US code and a non-US event with a matching code."""
    return {
        "playerID": "p1",
        "birthCountry": "USA",
        "deathCountry": "Elsewhere",
        "birthState": "Qx",
        "deathState": "QY",
        **changes,
    }


class Reference(unittest.TestCase):
    """Pin meaning while allowing changes to website navigation and markup."""

    def test_table_boundary(self) -> None:
        """Ignore surrounding tables, inline markup, whitespace and row order."""
        other = b"<table><tr><td>Direction</td><td>QX</td></tr></table>"
        with patch.object(states, "REFERENCE", REFERENCE):
            self.assertEqual(states.abbreviations(other + TABLE + other), NAMES)

    def test_bad_response(self) -> None:
        """Reject a missing, truncated, ambiguous or changed reference."""
        for data in (
            b"<html>Not available</html>",
            TABLE.removesuffix(b"</table>"),
            TABLE + TABLE,
            TABLE.replace(FIRST, SECOND),
            TABLE.replace(b"QX", b"Q"),
            TABLE.replace(b"Valley", b"Ridge"),
            TABLE.replace(SECOND, b"<tr><td>QY</td></tr>"),
        ):
            with (
                self.subTest(data=data),
                patch.object(states, "REFERENCE", REFERENCE),
                self.assertRaises(ValueError),
            ):
                states.abbreviations(data)


class Answers(unittest.TestCase):
    """Distinguish exact US event matches, unscorable events and exclusions."""

    def test_expansion(self) -> None:
        """Uppercase codes for lookup only, leaving both raw fields unchanged."""
        for country in ("", "usa", "USA ", "Elsewhere"):
            self.assertEqual(states.expand(country, "QX", NAMES), "")
        rows = [
            sample(),
            sample(playerID="p2", deathCountry="USA", deathState="QZ"),
            sample(playerID="p3", birthCountry="Elsewhere", deathCountry="USA"),
            sample(playerID="p4", deathCountry="USA", deathState="QX"),
        ]
        counts: Counter[str] = Counter()
        self.assertEqual(
            states.table(rows, NAMES, counts),
            b"p1\tUSA\tElsewhere\tQx\tQY\tOld Valley\t\n"
            b"p2\tUSA\tUSA\tQx\tQZ\tOld Valley\t<unmapped>\n"
            b"p3\tElsewhere\tUSA\tQx\tQY\t\tNew Valley\n"
            b"p4\tUSA\tUSA\tQx\tQX\tOld Valley\tOld Valley\n",
        )
        self.assertEqual(
            counts,
            {
                "birth scored": 3,
                "death scored": 2,
                "death unmapped": 1,
                "paired": 1,
                "same": 1,
            },
        )

    def test_inputs_and_outputs(self) -> None:
        """Check both roster hashes and both answer hashes before any writes."""
        first = b"p1\tPerson One\n"
        second = b"p2\tPerson Two\n"
        rosters = {
            "people.tsv": hashlib.sha256(first).hexdigest(),
            "extra-people.tsv": hashlib.sha256(second).hexdigest(),
        }
        first_answer = b"p1\tUSA\tElsewhere\tQx\tQY\tOld Valley\t\n"
        second_answer = b"p2\tUSA\tUSA\tQx\tQY\tOld Valley\tNew Valley\n"
        outputs = {
            "states.tsv": hashlib.sha256(first_answer).hexdigest(),
            "extra-states.tsv": "",
        }
        rows = [sample(playerID="p2", deathCountry="USA"), sample()]
        with (
            tempfile.TemporaryDirectory() as directory,
            patch.object(states, "ROSTERS", rosters),
            patch.object(states, "OUTPUTS", outputs),
            patch("builtins.print"),
        ):
            path = Path(directory)
            (path / "people.tsv").write_bytes(first)
            (path / "extra-people.tsv").write_bytes(first)
            with self.assertRaisesRegex(ValueError, "Unexpected extra-people.tsv"):
                states.write(path, rows, NAMES)
            (path / "extra-people.tsv").write_bytes(second)
            with self.assertRaisesRegex(ValueError, "Unexpected extra-states.tsv"):
                states.write(path, rows, NAMES)
            self.assertEqual({p.name for p in path.iterdir()}, set(rosters))
            outputs["extra-states.tsv"] = hashlib.sha256(second_answer).hexdigest()
            states.write(path, rows, NAMES)
            self.assertEqual((path / "states.tsv").read_bytes(), first_answer)
            self.assertEqual((path / "extra-states.tsv").read_bytes(), second_answer)
