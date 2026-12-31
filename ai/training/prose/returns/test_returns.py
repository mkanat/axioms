# ruff: file-ignore[pytest-unittest-assertion]
"""Exercise novel spellings, unequal lengths and strict paragraph boundaries."""

from __future__ import annotations

import io
import subprocess
import unittest
from array import array
from contextlib import redirect_stdout
from pathlib import Path
from struct import Struct
from tempfile import TemporaryDirectory
from typing import ClassVar, NamedTuple, override

from ai.training.completion.index import build
from ai.training.prose.literal.write import compile_writer, generate
from ai.training.prose.prepare import encoded, letters, vocabulary
from ai.training.prose.run import compile_program

DECISION = Struct("<6I4B21I")
PAIR = Struct("<6I4B")
type Seq = tuple[int, ...]


class Decision(NamedTuple):
    """Decode the fields needed by the examples."""

    pair: Seq
    size: int
    count: int
    flags: int
    written: Seq
    raw: Seq
    after: Seq


class TestReturns(unittest.TestCase):
    """Create the ledgers from scratch for each small example."""

    programs: ClassVar[dict[str, Path]]
    labels: dict[str, int]
    base: Path
    dev: Path
    path: Path

    @classmethod
    @override
    def setUpClass(cls) -> None:
        """Build the four writers once."""
        temp = TemporaryDirectory()
        cls.addClassCleanup(temp.cleanup)
        folder = Path(temp.name)
        cls.programs = {
            name: compile_program(f"returns/{name}", folder)
            for name in ("previous", "pairs", "vote")
        }
        cls.programs["literal"] = compile_writer(folder)

    @override
    def setUp(self) -> None:
        """Use a different output location for every trial."""
        t = TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.labels = {}
        self.base = Path(t.name)
        self.dev = self.base / "prose" / "dev"
        self.path = self.dev.parent / "returns"
        self.path.mkdir(parents=True)
        self.dev.mkdir()

    def train(self, rows: list[str]) -> None:
        """Pad training with an unrelated paragraph so that the rarity test applies."""
        raw = self.base / "lines"
        raw.write_text(
            "\n".join([*rows, ("the " * 31000).strip()]) + "\n", encoding="utf-8"
        )
        folder = self.base / "links" / "index"
        with redirect_stdout(io.StringIO()):
            build(raw, folder)
        source = self.dev.parent / "train"
        source.mkdir()
        self.labels = vocabulary(folder)
        (source / "pages").write_bytes(array("I", range(len(rows) + 1)).tobytes())
        letters(self.labels, source / "letters")
        subprocess.run(
            [self.programs["previous"], self.base], check=True, capture_output=True
        )

    def write(self, line: str) -> None:
        """Let the writer see progressively longer prefixes of the same input."""
        encoded([line], self.labels, self.dev)
        letters(self.labels, self.dev / "letters")
        generate(self.programs["literal"], self.base, "dev", 1)
        subprocess.run(
            [self.programs["pairs"], self.base, "dev", "one", self.path, "1"],
            check=True,
            capture_output=True,
        )
        (self.path / "0").replace(self.path / "dev.one.pairs")
        subprocess.run(
            [self.programs["vote"], self.base, "dev", "one", self.path],
            check=True,
            capture_output=True,
        )

    def chosen(self, prompt: str, rule: str = "all") -> Decision:
        """Read the one ballot at the end of this opening."""
        number = len(prompt.split()) - 1
        (record,) = [
            p
            for p in DECISION.iter_unpack((self.path / rule).read_bytes())
            if p[0] == number
        ]
        return Decision(
            record[:10],
            record[10],
            record[11],
            record[12],
            record[13:19],
            record[19:25],
            record[25:],
        )

    def display(self, seq: Seq) -> str:
        """Show the assigned spelling or End."""
        words = list(self.labels)
        return " ".join(words[i] or "$" for i in seq)

    def test_joint_vote(self) -> None:
        """Three agreeing transfers defeat two identical literal votes."""
        self.train(
            [
                "we call decoy to the stand . next came the wind",
                "we call bird to the stand . next came the wind",
                "we call alder to the stand . next came alder into focus .",
                "we call tall cedar to the stand . next came tall cedar into focus .",
                "we call pine to the stand . next came pine into focus .",
            ]
        )
        prompt = "we call silver fir to the stand . next"
        self.write(prompt)
        result = self.chosen(prompt)
        self.assertEqual(result.size, 5)
        self.assertEqual(result.count, 3)
        self.assertEqual(result.pair[2], 2)
        self.assertEqual(result.pair[6:10], (2, 1, 1, 3))
        self.assertEqual(self.display(result.written), "came silver fir into focus .")
        self.assertEqual(self.display(result.raw), "came the wind $ $ $")
        self.assertEqual(result.raw, result.after)
        self.assertEqual(self.chosen(prompt, "all_columns").written, result.written)
        self.write(prompt + " yesterday it rained .")
        self.assertEqual(self.chosen(prompt), result)
        self.write(prompt + " came silver fir into focus .")
        self.assertEqual(self.chosen(prompt), result)

    def test_return_after_gap(self) -> None:
        """Move a shorter X into a longer Y without counting the unmatched gap."""
        self.train(
            [
                "they praised the north meadow at lunch yesterday by the water the north meadow sparkled ."
            ]
        )
        prompt = "a traveller saw the sorrel at dusk by the water"
        self.write(prompt)
        result = self.chosen(prompt)
        self.assertEqual(result.pair[2], 4)
        self.assertEqual(result.pair[4:10], (1, 1, 1, 2, 1, 0))
        self.assertEqual(self.display(result.written), "the sorrel sparkled . $ $")
        self.assertEqual(self.display(result.raw), "the north meadow sparkled . $")

    def test_horizon(self) -> None:
        """Find a seed at +10 even when only the beginning of X can be written."""
        self.train(
            [
                "the " * 52 + "x",
                "the the the the winner played in pairs on a day like this the the the the winner arrived",
            ]
        )
        prompt = "umber bird played in pairs"
        self.write(prompt)
        d = self.chosen(prompt)
        self.assertEqual(d.pair[6:9], (2, 5, 5))
        self.assertEqual(self.display(d.written), "on a day like this umber")
        self.assertEqual(d.flags & 1, 1)

    def test_no_crossing(self) -> None:
        """Do not admit a matching word in a later paragraph."""
        self.train(["iris is a flower", "iris blooms ."])
        self.write("crocus is a flower")
        self.assertEqual((self.path / "dev.one.pairs").stat().st_size, 0)
        self.assertFalse((self.path / "all").read_bytes())

    def test_identity(self) -> None:
        """Identity at a repeated internal position leaves its literal vote intact."""
        self.train(["they cut oak on monday long before the frost oak snapped"])
        prompt = "we cut oak on tuesday before the frost"
        self.write(prompt)
        d = self.chosen(prompt)
        self.assertTrue(d.pair[9] & 4)
        self.assertEqual(d.flags & 1, 0)
        self.assertEqual(d.written, d.raw)

    def test_zero_results(self) -> None:
        """Do not call the paragraph boundary an unknown word."""
        self.train(["oak is a tree oak is a tree"])
        self.write("novel")
        self.assertEqual((self.path / "all").stat().st_size, 0)
        self.assertGreater(self.labels["novel"], 0)
