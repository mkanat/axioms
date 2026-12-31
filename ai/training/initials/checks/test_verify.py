"""Probe the independent scans and writer on ambiguous and boundary examples."""

# ruff: file-ignore[pytest-unittest-assertion]  # Use only unittest.

from __future__ import annotations

import shutil
import subprocess
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.initials.checks.verify import END, Column, Vote, forecast, marks, spell

CASES = Column(
    10, Vote(2, 3, "AB"), Vote(2, 3, "AB )"), 6, Vote(2, 2, "AB"), 6, Vote(6, 1, "11")
)
PRIOR = ["Alpha", "Beta"]


class Checks(unittest.TestCase):
    """Verify that both gates are strict, independent and prefix-only."""

    def test_missing(self) -> None:
        """Skip unavailable letters and allow no decision at all."""
        self.assertEqual(spell(PRIOR, "101"), "")
        self.assertEqual(spell(["École", "Beta"], "11"), "")
        self.assertEqual(spell(["Alpha", "·", "Beta"], "101"), "AB")
        answers, _ = forecast(PRIOR, [{}, {}, {}, {}], set())
        self.assertEqual(answers["pair.prefer"], "")

    def test_singleton(self) -> None:
        """One alignment may supply Seen but can never pass Prefer."""
        single = Column(1, Vote(1, 1, "XB"), Vote(1, 1, "XB )"), matches=1)
        shape = CASES._replace(z=Vote(2, 3, "CD"), pair=Vote(2, 3, "CD )"))
        out, diagnostics = forecast(
            PRIOR, [{"______UU": shape}, {"Beta": single}, {}, {}], set()
        )
        self.assertEqual(out["pair.seen"], "AB )")
        self.assertEqual(out["pair.literal"], "CD )")
        self.assertEqual(out["pair.prefer"], "CD )")
        self.assertIn("pair.singleton_gate", diagnostics)

    def test_distinct_gates(self) -> None:
        """A longer literal controls the ratio while the last word controls Prefer."""
        one = Column(20, Vote(8, 1, "born"), Vote(6, 1, "born in"), matches=8)
        two = Column(5, Vote(2, 2, "red"), Vote(1, 5, "AB )"))
        tables = [{"______UU": CASES}, {"Beta": one}, {"Alpha Beta": two}, {}]
        out, diagnostics = forecast(PRIOR, tables, set())
        self.assertEqual(out["z.revised"], "AB")
        self.assertEqual(out["z.prefer"], "red")
        self.assertIn("z.equal_gate", diagnostics)
        self.assertEqual(out["pair.#prefer"], "1")
        self.assertEqual(out["pair.literal"], out["pair.prefer"])
        self.assertIn("pair.literal_ties", diagnostics)
        tables[2]["Alpha Beta"] = two._replace(z=Vote(3, 1, "red"))
        tied, diagnostics = forecast(PRIOR, tables, set())
        self.assertIn("z.equal_shares", diagnostics)
        self.assertEqual(tied["z.#use"], "0")

    def test_boundaries(self) -> None:
        """Score every mark before seeing its future, including nested marks."""
        with TemporaryDirectory() as parent:
            raw = Path(parent) / "test.txt"
            raw.write_text(
                "(\n( ( Alpha\nAlpha Beta ( AB )\nAlpha Beta ( rain\n", encoding="utf-8"
            )
            events = list(marks(raw))
        self.assertEqual(
            [(x.row, x.col) for x in events], [(0, 0), (1, 0), (1, 1), (2, 2), (3, 2)]
        )
        self.assertEqual(events[0].pair, END)
        self.assertEqual(events[2].pair, "Alpha " + END)
        self.assertEqual([e.form for e in events[-2:]], ["AB", ""])
        decisions = [
            forecast(e.prior, [{"______UU": CASES}, {}, {}, {}], set())
            for e in events[-2:]
        ]
        self.assertEqual(*decisions)

    @unittest.skipUnless(shutil.which("g++"), "tiny native scan requires g++")
    def test_training(self) -> None:
        """Exercise repeated initials, lexical ties and the tenth prior position."""
        with TemporaryDirectory() as parent:
            work = Path(parent)
            raw = work / "train.txt"
            raw.write_text(
                "Alpha Again Beta ( AB )\nAlpha of Beta ( AB )\n"
                "Later Tie ( ZB )\nAlpha Tie ( AB )\n"
                "A 1 2 3 4 5 6 7 8 Omega ( AO )\nA 1 2 3 4 5 6 7 8 9 Omega ( AO )\n"
                "(\n(\n",
                encoding="utf-8",
            )
            for name, args in (("collect", [raw, work]), ("tally", [work])):
                source = Path(__file__).with_name(name + ".cpp")
                subprocess.run(
                    ["g++", "-std=c++20", source, "-o", work / name], check=True
                )
                subprocess.run([work / name, *args], check=True, capture_output=True)
            rows = (work / "1.tsv").read_text(encoding="utf-8").splitlines()
            data = {x[0]: x for x in (line.split("\t") for line in rows)}
        self.assertEqual(data["Beta"][12:], ["2", "1", "2", "101"])
        self.assertEqual(data["Tie"][2:8], ["1", "2", "AB", "1", "2", "AB )"])
        self.assertEqual(data["Omega"][12:], ["1", "1", "1", "1000000001"])
        self.assertEqual(data[""][7], END)
