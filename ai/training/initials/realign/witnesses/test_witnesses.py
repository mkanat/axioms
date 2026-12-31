"""Exercise the distinction between plausible initials and independent name bounds."""

# ruff: file-ignore[pytest-unittest-assertion,pytest-unittest-raises-assertion]  # Standard library tests.

from __future__ import annotations

import subprocess
import tempfile
import unittest
from pathlib import Path

from ai.training.initials.realign.witnesses.check import check_source, scan
from ai.training.initials.realign.witnesses.labels import (
    ROOT,
    Question,
    Witness,
    agreement,
    matches,
    starts,
)
from ai.training.initials.realign.witnesses.score import (
    Result,
    comparisons,
    paired,
)
from ai.training.initials.realign.witnesses.sensitivity import check_choice, parts
from ai.training.initials.realign.witnesses.sources import compare

LONG = "Office of Scientific Research and Development"
SHORTER = "of Scientific Research and Development"


class TestWitnesses(unittest.TestCase):
    """Check sources, conflicts, agreement and reversals on small examples."""

    def test_bounds(self) -> None:
        """Keep both possible starts even though one is closer to the mark."""
        words = tuple(LONG.split())
        self.assertEqual(starts(words, "OSRD"), (5, 6))
        self.assertEqual(starts((*words, "report"), "OSRD"), ())
        self.assertEqual(starts(("Öffice", "sales"), "OS"), ())
        self.assertEqual(starts(("A1", "sales"), "AS"), (2,))
        self.assertEqual(starts(("a",) * 12, "AA"), tuple(range(2, 11)))
        self.assertEqual(starts(("a", "b", "b", "c"), "ABC"), (4,))

    def test_scan(self) -> None:
        """Use just literal delimiters in both directions, even on unrelated names."""
        text = [
            f"{LONG} ( OSRD ) .",
            f"prefix OSRD ( {LONG} ) AA ( no match )",
            "AB ( outer ( inner ) name )",
            "AB ( single )",
            "AA ( a b c d e f g h i j )",
            "AA ( a b c d e f g h i j k )",
            "we have no parentheses",
            "ßa ( two words )",
            "",
            "A B ( ABCDEFGH )",
            "initial public offering ( IPO )",
        ]
        data = b"".join((line + "\n").encode() for line in text)
        expected = (
            f"0\t6\tstart\tOSRD\t{LONG}\n"
            f"1\t2\treverse\tOSRD\t{LONG}\n"
            "1\t11\treverse\tAA\tno match\n"
            "4\t1\treverse\tAA\ta b c d e f g h i j\n"
            "10\t3\tstart\tIPO\tinitial public offering\n"
        ).encode()
        found = b"".join(
            mark
            for i, row in enumerate(data.splitlines(keepends=True))
            for mark in scan(i, row)
        )
        self.assertEqual(found, expected)
        ROOT.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=ROOT) as folder:
            scanner = Path(folder) / "boundaries"
            subprocess.run(
                [
                    "g++",
                    "-std=c++20",
                    Path(__file__).with_name("boundaries.cpp"),
                    "-o",
                    scanner,
                ],
                check=True,
            )
            result = subprocess.run(
                [scanner], input=data, capture_output=True, check=True
            )
            self.assertEqual(result.stdout, expected)

    def test_competing_starts(self) -> None:
        """Independent widths stay ambiguous, even when one has more witnesses."""
        q = Question(7, 6, "7", "OSRD", (SHORTER, LONG), repeated=False)
        a = Witness(0, 1, "10", "reverse", lead=False, name=LONG, part=2)
        b = Witness(1, 1, "11", "reverse", lead=False, name=SHORTER.lower(), part=0)
        c = Witness(2, 6, "10", "start", lead=True, name=LONG, part=2)
        d = Witness(3, 6, "12", "start", lead=False, name=LONG, part=2)
        marks: dict[tuple[str, str], list[Witness]] = {
            ("OSRD", LONG.casefold()): [a, c, d],
            ("OSRD", SHORTER.casefold()): [b],
        }
        groups = matches(q, marks)
        self.assertEqual(set(groups["fold_reverse"]), {LONG, SHORTER})
        self.assertEqual(groups["reverse"], {LONG: [a]})
        self.assertEqual(groups["part23_start"], {LONG: [c, d]})
        self.assertEqual(groups["article"], {LONG: [c]})
        self.assertEqual(groups["body"], {LONG: [d]})
        self.assertIsNone(agreement(groups["fold_reverse"], groups["start"]))
        self.assertIsNone(agreement(groups["reverse"], groups["article"]))
        self.assertEqual(agreement(groups["reverse"], groups["start"]), (a, d))
        with self.assertRaisesRegex(ValueError, "own witness"):
            matches(q._replace(page="10"), marks)

    def test_check_source(self) -> None:
        """The arbitrary interior suffix is insufficient, even if all letters fit."""
        label = {
            "channel": "start",
            "short": "OSRD",
            "name": LONG,
            "width": "6",
            "ref_col": "6",
        }
        words = (*LONG.split(), "(", "OSRD", ")")
        check_source(label, words, "ref")
        with self.assertRaisesRegex(ValueError, "named interval"):
            check_source({**label, "ref_col": "7"}, ("some", *words), "ref")

    def test_score(self) -> None:
        """Two different interior choices can share a start. A page can tie."""
        cases = [
            Result("1", ("A", "a"), 3, {"x": "101", "y": "11"}),
            Result("1", ("B", "b"), 3, {"x": "11", "y": "101"}),
            Result("2", ("C", "c"), 4, {"x": "1011", "y": "1101"}),
            Result("3", ("D", "d"), 3, {"x": "11", "y": "1001"}),
        ]
        self.assertEqual(
            paired(cases, "x", "y"),
            (4, 2, 2, 4, 3, 1, 1, 3, 0, 0, 4, 1, 1),
        )
        self.assertNotIn(("single", "near"), comparisons("part23_reverse"))
        self.assertIn(("otherS01", "01"), comparisons("part23_start"))

    def test_concentration(self) -> None:
        """Only the literal lowercase word activates the omission control."""
        q = Question(7, 6, "7", "OSRD", (SHORTER, LONG), repeated=False)
        self.assertEqual(parts(q), ("all", "O", "O_with_of"))
        check_choice(q, "101101")
        with self.assertRaisesRegex(ValueError, "literal omission"):
            check_choice(q, "11101")
        changed = q._replace(names=(SHORTER.title(), LONG.title()))
        self.assertEqual(parts(changed), ("all", "O", "O_without_of"))
        check_choice(changed, "11101")
        self.assertEqual(parts(q._replace(short="SRD")), ("all", "other"))

    def test_extent_agreement(self) -> None:
        """Count the unique reach of each source separately from agreement."""
        a = {(100, 1): "2", (101, 5): "7", (102, 4): "3"}
        b = {(100, 1): "2", (101, 5): "8", (103, 2): "4"}
        self.assertEqual(compare(a, b, 12), (12, 1, 1, 1, 1, 8))


if __name__ == "__main__":
    unittest.main()
