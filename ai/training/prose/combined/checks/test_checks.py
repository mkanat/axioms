# ruff: file-ignore[pytest-unittest-assertion,pytest-unittest-raises-assertion]
"""Exercise the audit on ten artificial paragraphs before reading real answers."""

from __future__ import annotations

import io
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import ClassVar, override

from ai.training.prose.combined.checks import availability, chains, fixture, manual
from ai.training.prose.combined.checks.report import Group, numbers, rows
from ai.training.prose.combined.checks.run import STEPS, Trial, run


class Audit(unittest.TestCase):
    """Use the binary interfaces in a temporary directory without a language corpus."""

    trial: ClassVar[Trial]

    @classmethod
    @override
    def setUpClass(cls) -> None:
        """Compile and run each stage on the small integer tables."""
        path = Path(cls.enterClassContext(TemporaryDirectory()))
        fixture.prepare(path)
        cls.trial = Trial("dev", base=path)
        with redirect_stdout(io.StringIO()):
            run(cls.trial, STEPS)

    def test_replay(self) -> None:
        """Require exact row choices including a protected End and a skipped repetition."""
        t = self.trial
        self.assertEqual((t.work / "routes").stat().st_size, 8 * 116)
        for name in ("next", "six"):
            data = numbers(t.work / ("replay." + name))
            self.assertEqual(tuple(data[::7]), fixture.CUTS[:7])
            self.assertEqual(tuple(data[36:42]), fixture.END)
        self.assertEqual(tuple(numbers(t.work / "replay.six")[22:28]), fixture.C)
        self.assertEqual(tuple(numbers(t.work / "replay.next")[22:28]), fixture.OTHER)

    def test_refuse(self) -> None:
        """Changing one byte of the official answers must prevent scoring."""
        t = self.trial
        path = t.inputs.parent / "combined" / "dev.six"
        content = path.read_bytes()
        try:
            path.write_bytes(content[:-1] + bytes([content[-1] ^ 2]))
            with (
                redirect_stdout(io.StringIO()),
                self.assertRaisesRegex(ValueError, "official six"),
            ):
                t.compare()
        finally:
            path.write_bytes(content)

    def test_presence(self) -> None:
        """Reconstruct all eligible strings and compare article effects on every task."""
        with redirect_stdout(io.StringIO()):
            availability.verify(self.trial)
        records = list(rows(self.trial.work / "events.tsv"))
        whole = [r for r in records if r["trial"] == "six"]
        self.assertEqual(len(records), 7)
        self.assertEqual([r["longest"] for r in whole], ["4", "4", "5", "5"])
        self.assertEqual([r["pieces"] for r in whole], ["2"] * 4)
        self.assertEqual([r["crossed"] for r in whole], ["0", "0", "0", "5"])
        self.assertEqual([r["absent_pairs"] for r in whole], ["5", "5", "3", "32"])
        self.assertTrue(all(r["unknown"] == "1" for r in records))

    def test_exchanges(self) -> None:
        """Find earlier occurrences, three possible widths and a partial recipient."""
        t = self.trial
        with redirect_stdout(io.StringIO()):
            manual.verify(t)
        output = list(rows(t.work / "flanks.tsv"))
        self.assertEqual([r["learned"] for r in output], ["7", "7", "2", "0"])
        self.assertEqual([r["reaches_b"] for r in output], ["1", "1", "1", "0"])
        self.assertEqual([r["moved_equal"] for r in output], ["12", "7", "6", "9"])
        self.assertEqual([r["unshifted_equal"] for r in output], ["6"] * 4)

    def test_reopening(self) -> None:
        """Reopening after X should differ from reopening before its last Mass."""
        t = self.trial
        voter = chains.Reopen(t)
        records = list(rows(t.work / "flanks.tsv"))
        self.assertEqual(voter.compare(records[-1], None), (6, 7, 9, 9))
        reference = t.work / "independent.tsv"
        with reference.open("w", encoding="ascii") as out:
            print(
                "number\tpage\trow\tvisible\ttraining\tearlier\tprefix\tcombined_whole_6",
                file=out,
            )
            for r, count in zip(records, ("12.0", "7.2", "6.2", "6.3"), strict=True):
                print(
                    r["cut"], r["page"], r["row"], 6, 0, 0, 0, count, sep="\t", file=out
                )
        with redirect_stdout(io.StringIO()):
            chains.run(t, reference)
        outcomes = list(rows(t.work / "chains.tsv"))
        verdict = next(
            r
            for r in outcomes
            if (r["group"], r["length"], r["method"]) == ("all", "7", "finish")
        )
        self.assertEqual(
            (verdict["n"], verdict["restart"], verdict["after"]), ("3", "2", "3")
        )

    def test_spacing(self) -> None:
        """Select the earliest proposal and later nonoverlapping exact intervals."""
        g = Group()
        for cut in (1, 3, 6, 7, 9, 13):
            r = {
                "cut": str(cut),
                "page": "0",
                "eligible": "1",
                "trial": "six",
                "exact": str(int(cut > 1)),
            }
            g.add(r, fixture.A)
        self.assertEqual(g.totals(), (6, 6, 5, 1, 1, 0, 2, 1, 1, 5, 5))
