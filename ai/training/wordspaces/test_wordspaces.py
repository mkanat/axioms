"""Check individual alignments and the separation of inference from scoring."""

# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]  # Standard library tests.

from __future__ import annotations

import subprocess
import unittest
from collections import Counter
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import ClassVar, override

from ai.training.wordspaces import run, stream


def direct(training: list[str], row: str, threshold: int) -> str:
    """Reconstruct the first pass by explicitly scanning for every origin."""

    def side(i: int, *, following: bool) -> float:
        total = weight = 0
        for k in range(1, min(10, i if following else len(row) - i) + 1):
            origin = row[i - k : i] if following else row[i : i + k]
            neighbors: Counter[str] = Counter()
            for line in training:
                for j in range(len(line) - k + 1):
                    if line[j : j + k] != origin:
                        continue
                    pos = j + k if following else j - 1
                    neighbors[line[pos] if 0 <= pos < len(line) else "#"] += 1
            if neighbors.total() < 2:
                break
            total += (
                k * k * sum(100 * c >= neighbors.total() for c in neighbors.values())
            )
            weight += k * k
        return total / max(1, weight)

    scores = [-1.0]
    scores.extend(
        (side(i, following=True) + side(i, following=False)) / 2
        for i in range(1, len(row))
    )
    scores.append(-1.0)
    return "".join(
        (
            " "
            if scores[i] >= threshold and scores[i - 1] < scores[i] >= scores[i + 1]
            else ""
        )
        + c
        for i, c in enumerate(row)
    )


class TestAlignments(unittest.TestCase):
    """Exercise the same C++ aligner as the large corpus runs."""

    base: ClassVar[Path]
    exe: ClassVar[Path]

    @classmethod
    @override
    def setUpClass(cls) -> None:
        """Compile once in a disposable subdirectory."""
        run.WORK.mkdir(parents=True, exist_ok=True)
        temp = TemporaryDirectory(dir=run.WORK)
        cls.addClassCleanup(temp.cleanup)
        cls.base = Path(temp.name)
        cls.exe = cls.base / "align"
        run.build(cls.exe)

    def infer(self, training: list[str], queries: list[str]) -> None:
        """Keep inference away from the original tokens."""
        for name, rows in (("train", training), ("queries", queries)):
            (self.base / f"{name}.letters").write_text(
                "".join(row + "\n" for row in rows), encoding="ascii"
            )
        subprocess.run(
            [str(self.exe), str(self.base), "2", "2", "normal"],
            check=True,
            capture_output=True,
        )

    def output(self, name: str) -> list[str]:
        """Read all segmented rows, including empty ones."""
        return (self.base / name).read_text(encoding="ascii").splitlines()

    def test_first_pass(self) -> None:
        """Match a direct scan, including overlaps and runs of ten letters."""
        train = [
            "baabababaabc",
            "aabaabaaba",
            "baabababaabd",
            "",
            "ab",
            "b",
            "cab",
            "abc",
        ]
        queries = ["", "bb", "aabaabaaba", "baabababaabc", "zabbac", "abc"]
        self.infer(train, queries)
        self.assertEqual(self.output("both"), [direct(train, q, 2) for q in queries])
        for stage in ("both", "repeat1", "repeat4", "revised"):
            self.assertEqual([r.replace(" ", "") for r in self.output(stage)], queries)

    def test_recurring_masses(self) -> None:
        """Arrange freely movable triples with fixed internal letters."""
        units = ["abc", "def", "ghi", "jkl", "mno"]
        train = [a + b for a in units for b in units] * 10
        query = "abcmnoghidefjkl"
        self.infer(train, [query])
        # The longer alignments have only a row edge in the next column.
        # Once row edges and inferred cuts count together the gap returns.
        self.assertEqual(self.output("both"), ["abc mnoghidef jkl"])
        for stage in ("repeat1", "repeat4", "revised"):
            self.assertEqual(self.output(stage), ["abc mno ghi def jkl"])
        self.infer(train, ["another", query, "abcdef"])
        self.assertEqual(self.output("revised")[1], "abc mno ghi def jkl")

    def test_frozen_counts(self) -> None:
        """Apply the last scores in batches and preserve case at identical cuts."""
        units = ["abc", "def", "ghi", "jkl", "mno"]
        train = [a + b for a in units for b in units] * 10
        rows = ["aBCmnOGhideFjkl", "abcDEf", "", "abcABC"]
        self.infer(train, [row.lower() for row in rows])
        subprocess.run(
            [
                str(self.exe),
                "fit",
                str(self.base / "train.letters"),
                str(self.base / "origins"),
                "2",
                "2",
            ],
            check=True,
            capture_output=True,
        )
        expected = self.output("revised")
        answers = stream.predict(self.base, rows * 20_000)
        self.assertEqual([line.lower() for line in answers], expected * 20_000)
        self.assertEqual([line.replace(" ", "") for line in answers], rows * 20_000)
        self.assertEqual(
            stream.predict(self.base, ["aBC m-nO!GhíideFjkl"]), [answers[0]]
        )

    def test_reference_files(self) -> None:
        """Project punctuation, blank lines and case without changing the row IDs."""
        source, output, work = (
            self.base / label for label in ("raw", "reference", "stream")
        )
        source.mkdir()
        for split in stream.SPLITS:
            (source / f"{split}.txt").write_text(
                "A-b Cd3 e .\n123\n\nIn\n", encoding="utf-8"
            )
        with redirect_stdout(StringIO()):
            stream.project(source, output, work)
        self.assertEqual((output / "dev.orig").read_bytes(), b"Ab Cd e\n\n\nIn\n")
        self.assertEqual((work / "dev.letters").read_bytes(), b"AbCde\n\n\nIn\n")
        (work / "dev.part").write_bytes(b"Ab Cde\n\n\nIn\n")
        with redirect_stdout(StringIO()):
            stream.publish(output, work, "dev")
        (work / "test.part").write_bytes(b"abCde\n\n\nIn\n")
        with self.assertRaises(ValueError):
            stream.publish(output, work, "test")

    def test_insertions(self) -> None:
        """Require at least two intervening lengths inside real rows."""
        self.infer(["abcxyz", "abcfxyz", "abcghxyz"], ["abcxyz"])
        self.assertEqual(self.output("insertions"), ["abc xyz"])
        self.infer(["abcxyz", "abcfxyz", "abcgh", "xyz"], ["abcxyz"])
        self.assertEqual(self.output("insertions"), ["abcxyz"])

    def test_projection(self) -> None:
        """Expose no tokenization to alignment, even for partial projections."""
        train = self.base / "source"
        train.write_text("Thé Cat - 12 A-B .\nRan\n", encoding="utf-8")
        rows: list[run.Row] = [(b"thcat", b"catab", b"abran", b"ran", b"catabc")]
        run.prepare(train, rows, self.base)
        self.assertEqual(self.output("train.letters"), ["thcatab", "ran"])
        self.assertEqual(
            run.unseen(train, rows, self.base, self.exe),
            ({b"thcat", b"catab", b"abran", b"catabc"}, {b"abran", b"catabc"}),
        )
        with self.assertRaises(subprocess.CalledProcessError):
            self.infer(["letters with spaces"], ["letters"])


class TestScoring(unittest.TestCase):
    """Check interval credit, prompt truncation, direction and ties."""

    def test_extra_cut(self) -> None:
        """Lose the split word while keeping its neighbor."""
        gold: list[run.Row] = [(b"ab", b"cd")]
        guess: list[run.Row] = [(b"a", b"b", b"cd")]
        _, docs = run.evaluate(gold, guess, [b"doc"], (set(), set()))
        self.assertEqual(docs[b"doc"], run.Counts(1, 3, 2))
        with self.assertRaises(ValueError):
            run.evaluate(gold, [(b"abcdx",)], [b"doc"], (set(), set()))

    def test_prefix(self) -> None:
        """Stop the prompt before the hidden Mass."""
        self.assertEqual(
            run.questions([(), (b"a", b"b"), (b"a", b"b", b"c")]),
            [((b"a", b"b"), b"c")],
        )

    def test_direction_and_ties(self) -> None:
        """Only the observed followers share the point."""
        train = [(b"a", b"b", w) for w in (b"c", b"d")]
        scores = run.continue_rows(train, [(b"a", b"b")], [b"c"])
        self.assertEqual(scores, [0, 0, 0.5, 0.5, 0.5])
