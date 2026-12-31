# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]
"""Check article signs, partial placement evidence and the sparse corroboration reader."""

from __future__ import annotations

import subprocess
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from struct import pack
from tempfile import TemporaryDirectory

from ai.training.prose.joint.check.collect import PRIMARY, Corpus
from ai.training.prose.joint.check.confirm import (
    BODY,
    CELLS,
    CONTINUOUS,
    KEY,
    NEAREST,
    PRIORITY,
    SILENT,
    Cut,
    Evidence,
    accepted,
    build,
)
from ai.training.prose.joint.check.confirm_report import Pair, Scope, report
from ai.training.prose.joint.check.replay import CHOICES, RESULT, SCRATCH, Record


def evidence(y: int, *, full: bool = False, agrees: bool = True) -> Evidence:
    """Make two nearest votes and one additional unknown candidate available."""
    ids = [8] * len(CHOICES)
    ids[NEAREST], ids[CONTINUOUS], ids[PRIORITY] = 5, 6, y
    ids[CELLS] = y if agrees else 2
    votes = [Record(12, 1, 1, 1, 0, 1)] * len(CHOICES)
    votes[NEAREST] = Record(13, 2, 4, 2, 0, 3)
    votes[CONTINUOUS] = Record(12, 1, 1, 18, 0, 1)
    votes[PRIORITY] = Record(30, 1, 1, 26 if full else 25, 0, 1)
    votes[CELLS] = Record(16, 2, 4, 4, 0, 3)
    return Evidence(5, 5, tuple(votes), tuple(ids))


class Placement(unittest.TestCase):
    """Leave incomplete evidence unresolved unless an independent absence is known."""

    def test_presence(self) -> None:
        """The primary row and both candidates with maximal F can prove presence."""
        self.assertEqual(
            evidence(8).alignment(2, outside=False), ("x_other", "xy_unknown")
        )
        self.assertEqual(
            evidence(8).alignment(2, outside=True), ("x_other", "xy_absent")
        )
        self.assertEqual(
            evidence(8, full=True).alignment(2, outside=False),
            ("x_winner", "xy_confirmed"),
        )
        self.assertEqual(
            evidence(5).alignment(2, outside=False), ("x_other", "xy_confirmed")
        )
        self.assertEqual(
            evidence(6).alignment(2, outside=False), ("x_other", "xy_confirmed")
        )
        with self.assertRaises(ValueError):
            evidence(6).alignment(2, outside=True)

    def test_absence(self) -> None:
        """Seeing every different nearest candidate can exclude the proposed Mass."""
        case = evidence(7)
        votes = list(case.ballots)
        votes[NEAREST] = votes[NEAREST]._replace(choices=2)
        self.assertEqual(
            case._replace(ballots=tuple(votes)).alignment(2, outside=False),
            ("x_other", "xy_absent"),
        )
        votes[NEAREST] = votes[NEAREST]._replace(rank=1)
        votes[CONTINUOUS] = votes[CONTINUOUS]._replace(rank=11)
        self.assertEqual(
            case._replace(ballots=tuple(votes)).alignment(2, outside=False),
            ("x_absent", "xy_absent"),
        )
        self.assertEqual(
            case.support(2),
            ["cells_primary", "different_site", "extra_rows", "extra_positions"],
        )
        self.assertEqual(evidence(7, agrees=False).support(2), ["cells_one"])
        self.assertEqual(evidence(7, agrees=False).support(4), ["cells_other"])

    def test_page_directions(self) -> None:
        """Two opposing changes on one page cancel, one on a second page survives."""
        totals = Scope(all_methods=False)
        for page, truth in ((1, 8), (1, 2), (2, 8)):
            totals.add(Cut(evidence(8), page, 2, truth, 2, (0, 0)))
        policy = totals.policies[0]
        self.assertEqual(policy.one.values(), (2, 1, 1, 0))
        self.assertEqual(policy.primary.values(), (0, 0, 0, 0))
        self.assertEqual(totals.pages, 2)
        with self.assertRaises(ValueError):
            totals.add(Cut(evidence(7), 1, 2, 2, 2, (0, 0)))

    def test_cross_zero(self) -> None:
        """Finish a page below zero after a provisional gain."""
        pair = Pair()
        for n in range(3):
            pair.add(int(n == 0), int(n > 0), first=n == 0)
        pair.add(1, 0, first=True)
        self.assertEqual(pair.values(), (2, 2, 1, 1))


def row(n: int, addresses: list[int]) -> bytes:
    """Construct a small recorded-order ballot with explicit silent addresses."""
    return KEY.pack(n, 4) + b"".join(
        RESULT.pack(i, 1, 1, 17, 0, 1) if i else RESULT.pack(*Record())
        for i in addresses
    )


class Reader(unittest.TestCase):
    """Exercise block boundaries and all sources of a submitted first choice."""

    def test_records(self) -> None:
        """Combine reused, excerpted, direct, duplicate, silent and End replies."""
        SCRATCH.mkdir(exist_ok=True, parents=True)
        with TemporaryDirectory(dir=SCRATCH) as folder:
            path = Path(folder)
            source = Corpus.__new__(Corpus)
            source.work = path
            text = list(range(2070))
            text[5] = text[2050] = 17
            text[1023] = text[1060] = 0
            (path / "text").write_bytes(pack("<2070I", *text))
            (path / "sites").write_bytes(pack("<II", 5, 1060))
            (path / "selected").write_bytes(pack("<12I", 17, *([0] * 11)))
            (path / "contexts").write_bytes(pack("<22I", 1020, *text[1013:1034]))
            sites = [1, 1023, 2050, 1024, 0, 3, 1036, 0, 5, 2050]
            later = [1060, 1023, 5, 1024, 2050, 1, 0, 1023, 1060, 0]
            (path / "rows").write_bytes(row(1, sites) + row(2, sites) + row(3, later))
            primary = PRIMARY.pack(1, 17, 2, 3, 4, 5, 6) + PRIMARY.pack(
                3, 0, 0, 0, 0, 0, 0
            )
            (path / "primary").write_bytes(primary)
            command = [
                build(path),
                path / "text",
                path / "rows",
                path / "primary",
                path,
                path,
            ]
            counts = subprocess.check_output(command, text=True)
            self.assertIn(
                "2 distinct from intervals, 4 distinct from text, 3 training blocks",
                counts,
            )
            cases = list(accepted(source, primary))
            self.assertEqual((cases[0].number, cases[1].number), (1, 3))
            for trial, places in zip(cases, (sites, later), strict=True):
                self.assertEqual(
                    trial.offered, tuple(text[i] if i else SILENT for i in places)
                )
            self.assertEqual((path / "with_priority").read_bytes(), primary)
            self.assertEqual(
                (path / "with_cells").read_bytes(), primary[: PRIMARY.size]
            )
            self.assertEqual(
                (path / "with_end_pair").read_bytes(), primary[PRIMARY.size :]
            )

    def test_report(self) -> None:
        """Retain all openings in a toy paragraph where only the final cut changes."""
        SCRATCH.mkdir(exist_ok=True, parents=True)
        with TemporaryDirectory(dir=SCRATCH) as folder:
            path = Path(folder)
            source = Corpus.__new__(Corpus)
            source.split = "dev"
            source.work = source.ledger = source.prose = path
            source.text = memoryview(pack("<7I", 0, 0, 1, 2, 3, 4, 0)).cast("I")
            source.first = [0, 4]
            source.one = memoryview(pack("<8I", 1, 1, 1, 4, 1, 4, 1, 0) * 4).cast("I")
            (path / "dev").mkdir()
            (path / "dev" / "pages").write_bytes(pack("<I", 0))
            (path / "dev" / "letters").write_bytes(bytes(10))
            (path / "overlap").mkdir()
            (path / "overlap" / "dev.rows").write_bytes(bytes(8))
            (path / "original").write_bytes(pack("<4I", 9, 9, 9, 9))
            (path / "sample").write_bytes(pack("<II", 3, 1))
            (path / "widths").write_bytes(bytes([1, 0, 0]))
            (path / "active").write_bytes(pack("<I", 3))
            (path / "selected").write_bytes(bytes(24))
            proposed = PRIMARY.pack(3, 0, 0, 0, 0, 0, 0)
            (path / "dev.primary").write_bytes(proposed)
            for method in CHOICES:
                (path / ("with_" + method)).write_bytes(proposed)
            ranks = [1, 1, 2, 1, 2, 1, 2, 10, 17, 17]
            payload = KEY.pack(3, 4) + b"".join(
                RESULT.pack(8, 1, 1, v, 0, 1) for v in ranks
            )
            (path / "confirmed").write_bytes(BODY.pack(payload, *([0] * 10)))
            fields = "cut" + "".join("\tvote_" + k for k in CHOICES)
            (path / "stability.tsv").write_text(
                fields + "\n3" + "\t0" * 10 + "\n", encoding="utf-8"
            )
            out = StringIO()
            with redirect_stdout(out):
                report(source)
            self.assertIn("cells 4 1 0 1 1 1 1 0 1 0\n", out.getvalue())
            self.assertIn("first_sample cells 1 1 0 1 1 1 1 ", out.getvalue())
