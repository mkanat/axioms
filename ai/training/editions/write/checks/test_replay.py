# ruff: file-ignore[pytest-unittest-assertion,pytest-unittest-raises-assertion]
"""Exercise vote provenance, repeated alignment, truncation and End on short rows."""

from __future__ import annotations

import csv
import io
import subprocess
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import ClassVar, override

from ai.training.editions.write.checks.audit import OUT, compare, compile_check


class Replay(unittest.TestCase):
    """Run the standalone checker without a corpus download."""

    folder: ClassVar[Path]
    binary: ClassVar[Path]

    @classmethod
    @override
    def setUpClass(cls) -> None:
        """Compile once in an isolated folder."""
        OUT.mkdir(parents=True, exist_ok=True)
        holder = TemporaryDirectory(dir=OUT)
        cls.addClassCleanup(holder.cleanup)
        cls.folder = Path(holder.name)
        cls.binary = compile_check(cls.folder)

    def predict(
        self,
        examples: list[str],
        *inputs: str,
        drop: tuple[str, str, str] | None = None,
    ) -> list[dict[str, str]]:
        """Supply locally authored text pairs."""
        path = self.folder / "train"
        path.write_text("\n".join(examples) + "\n", encoding="utf-8")
        flags = ["--inspect", *drop] if drop else ["--controls"]
        process = subprocess.run(
            [self.binary, path, *flags],
            input="\n".join(inputs) + "\n",
            capture_output=True,
            text=True,
            check=True,
        )
        (self.folder / "diagnostic").write_text(process.stderr, encoding="utf-8")
        (self.folder / "answers").write_text(process.stdout, encoding="utf-8")
        return list(csv.DictReader(io.StringIO(process.stdout), delimiter="\t"))

    def test_tie(self) -> None:
        """Resolve a tie by the earliest witness, then withhold on the same tie."""
        a = "the swift fox ran ."
        rows = [a + "\tthe quick fox ran .", a + "\tthe red fox ran ."]
        for order, word in ((rows, "quick"), (rows[::-1], "red")):
            one = self.predict(order, a + "\tthe")[0]
            self.assertEqual(one["ties"], "1")
            self.assertEqual(one["direct"], f"{word} fox ran . [End]")
            self.assertEqual(one["strong"], "swift fox ran . [End]")

    def test_reopen(self) -> None:
        """Allow several changes after the start. Stop on End or exactly at the cap."""
        source = "a grey fox ran over fence ."
        target = "a gray fox leapt over gate ."
        short, closing = self.predict(
            [source + "\t" + target] * 2, source + "\ta", source + "\t" + target[:-2]
        )
        self.assertEqual(short["strong"], "gray fox leapt over gate .")
        self.assertEqual(short["strong_changes"], "3")
        self.assertEqual(short["limited"], "gray fox ran over fence .")
        self.assertEqual(closing["strong"], ". [End]")

    def test_learning(self) -> None:
        """Break up a second pair by realigning on a first inferred change."""
        rows = [
            "my very heavy case .\tmy extremely heavy case .",
            "our very red flag .\tour extremely red flag .",
            "we heard very loud bells .\twe heard extremely noisy bells .",
            "they saw very loud engines .\tthey saw extremely noisy engines .",
            "my loud automobile stopped .\tmy noisy car stopped .",
            "your loud automobile passed .\tyour noisy car passed .",
        ]
        reply = self.predict(rows, "the automobile turned .\tthe")[0]
        self.assertEqual(reply["seed"], "automobile turned . [End]")
        self.assertEqual(reply["pass"], reply["seed"])
        self.assertEqual(reply["strong"], "car turned . [End]")
        self.assertEqual(reply["training"], reply["strong"])
        for old in (("1", "very", "extremely"), ("2", "loud", "noisy")):
            changed = self.predict(rows, "the automobile turned .\tthe", drop=old)[0]
            self.assertEqual(changed["strong"], reply["seed"])

    def test_start(self) -> None:
        """Allow an empty opening to write to End beyond the normal six positions."""
        a = "the alert dog ran all the way home ."
        b = "an alert dog ran all the way back ."
        row = self.predict([a + "\t" + b] * 2, a + "\t")[0]
        self.assertEqual(row["strong"], b + " [End]")
        self.assertEqual(row["strong_first"], "0")
        self.assertEqual(row["strong_changes"], "2")
        self.assertEqual(row["target"], row["strong"])

    def test_visible_segment(self) -> None:
        """Do not emit the visible part of an expanded interval twice."""
        source = "the dog runs home ."
        rows = [source + "\tthe dog quickly runs home ."] * 2
        request = source + "\tthe dog quickly"
        a, b, c = self.predict(
            rows, request, source + "\tthe dog quickly runs", request
        )
        self.assertEqual(a, c)
        self.assertEqual(a["strong"], "runs home . [End]")
        self.assertEqual(b["strong"], "home . [End]")
        self.assertEqual(a["partial"], "1")
        self.assertTrue(a["ledger"].startswith("2,2,1,1,2,2,2,2,"))

    def test_repeated_site(self) -> None:
        """Separate two voting sites in one row from two independent partner rows."""
        row = "the cat saw the cat .\tthe dog saw the dog ."
        reply = self.predict([row], "the cat .\tthe")[0]
        self.assertEqual(reply["strong"], "dog . [End]")
        self.assertTrue(reply["ledger"].startswith("1,1,0,1,1,1,2,2,2 "))
        info = (self.folder / "diagnostic").read_text(encoding="utf-8").splitlines()
        self.assertEqual(info[1].split()[1], "0")

    def test_end(self) -> None:
        """Attach an unmatched word to the terminal position."""
        source = "the red bell"
        rows = [source + "\tthe red bell rang"] * 2
        before, after = self.predict(
            rows, source + "\t" + source, source + "\t" + source + " rang"
        )
        self.assertEqual(before["strong"], "rang [End]")
        self.assertEqual(after["strong"], "[End]")
        self.assertEqual(after["partial"], "1")

    def test_witness_tampering(self) -> None:
        """Reject a changed witness ID even with identical proposed words."""
        row = "the cat saw the cat .\tthe dog saw the dog ."
        reply = self.predict([row], "the cat .\tthe")[0]
        observed = self.folder / "saved"
        recomputed = self.folder / "answers"
        text = recomputed.read_text(encoding="utf-8")
        observed.write_text(text.replace(reply["ledger"], "0"), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "ledger"):
            compare(observed, recomputed, {0}, 1)
        with self.assertRaisesRegex(ValueError, "number of predictions"):
            compare(recomputed, recomputed, {0}, 2)
