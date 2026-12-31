"""Check panel boundaries and formats offline without opening any answer key."""

# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]  # Run with the standard library.

from __future__ import annotations

import hashlib
import tempfile
import unittest
from collections import Counter
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.paragraph_facts.reference import prepare

if TYPE_CHECKING:
    from ai.training.paragraph_facts.reference.prepare import Record


def sample() -> Record:
    """Supply artificial labels, including a missing birthday and a renamed town."""
    return {
        "id": "12",
        "knownName": {"en": "A. Author"},
        "fullName": {"en": "Alice B. Author"},
        "wikipedia": {"english": prepare.WIKI + "Al%C3%ADce_Author_(chemist)"},
        "birth": {
            "date": "1912-00-00",
            "place": {
                "city": {"en": "East Town (near Hill), South"},
                "cityNow": {"en": "West Town, South"},
            },
        },
        "death": {
            "date": "2022-01-01",
            "place": {"city": {"en": "West Town, North"}},
        },
    }


class Selection(unittest.TestCase):
    """Selection uses historical place labels and only four-digit years."""

    def test_fields(self) -> None:
        """Keep raw labels, blank absent aliases and preserve the upper year limit."""
        counts: Counter[str] = Counter()
        (record,) = prepare.select([sample()], {}, counts)
        self.assertEqual(record.title, "Alíce Author (chemist)")
        self.assertEqual(
            record.answers,
            (
                "1912",
                "2022",
                "East Town",
                "West Town",
                "East Town (near Hill), South",
                "West Town, North",
                "West Town",
                "",
                "West Town, South",
                "",
            ),
        )
        self.assertEqual(counts["overlap with modern aliases"], 1)
        self.assertEqual(counts["death now supplied"], 0)

    def test_exclusions(self) -> None:
        """Apply every selection criterion before exposing the roster."""
        rows = [sample() for _ in range(7)]
        for number, row in enumerate(rows):
            row["id"] = str(number)
        rows[0]["orgName"] = {"en": "Team"}
        rows[1]["birth"] = {"date": "191-00-00"}
        rows[2]["death"] = {"date": "0000-00-00"}
        rows[3]["death"] = {"date": "2023-01-01"}
        rows[4]["birth"] = {"date": "1900"}
        rows[5]["death"] = {"date": "2021", "place": {"city": {"se": "Hill"}}}
        rows[6]["death"] = {
            "date": "2021",
            "place": {"city": {"en": "EAST town, West"}},
        }
        counts: Counter[str] = Counter()
        self.assertEqual(prepare.select(rows, {}, counts), [])
        self.assertEqual(
            counts,
            {
                "organization": 1,
                "missing birth year": 1,
                "missing death year": 1,
                "after 2022": 1,
                "missing birth city": 1,
                "missing death city": 1,
                "same city": 1,
            },
        )

    def test_earlier_subject(self) -> None:
        """Each of the three forms excludes an exact match. A surname alone fails."""
        for name in ("a . AUTHOR", "Alice B. Author", "Alíce Author (chemist)"):
            panels = {"prior": {prepare.folded(name)}}
            self.assertEqual(prepare.select([sample()], panels, Counter()), [])
        self.assertEqual(
            len(prepare.select([sample()], {"prior": {"author"}}, Counter())), 1
        )

    def test_roster(self) -> None:
        """The two pinned tables are aligned and disjoint from prior subjects."""
        previous = set.union(*prepare.earlier().values())
        self.assertEqual(len(previous), 276)
        people, titles = prepare.HERE / "people.tsv", prepare.HERE / "titles.tsv"
        for path in (people, titles):
            digest = hashlib.sha256(path.read_bytes()).hexdigest()
            self.assertEqual(digest, prepare.OUTPUTS[path.name])
        numbers: list[int] = []
        seen: set[str] = set()
        for line, alt in zip(
            people.read_text(encoding="utf-8").splitlines(),
            titles.read_text(encoding="utf-8").splitlines(),
            strict=True,
        ):
            number, known, full = line.split("\t")
            other, title = alt.split("\t")
            self.assertEqual(number, other)
            numbers.append(int(number))
            names = set(map(prepare.folded, (known, full, title)))
            self.assertFalse(names & (previous | seen))
            seen.update(names)
        self.assertEqual(len(numbers), 556)
        self.assertEqual(sorted(set(numbers)), numbers)

    def test_bad_download(self) -> None:
        """A cached response must pass the same checksum as a new one."""
        prepare.PRIVATE.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=prepare.PRIVATE) as temporary:
            cache = Path(temporary) / "laureates.json"
            cache.write_bytes(b"{}")
            with self.assertRaisesRegex(ValueError, "snapshot changed"):
                prepare.records(cache)
