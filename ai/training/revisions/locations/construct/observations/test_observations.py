"""Compare the compact correspondence table with literal earlier and later words."""

# ruff: file-ignore[pytest-unittest-assertion]  # stdlib

from __future__ import annotations

import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path
from random import Random

from ai.training.revisions.locations.construct import paths, write
from ai.training.revisions.locations.construct.observations import (
    ask,
    concentration,
    issue,
    verify,
)

type Words = tuple[str, ...]
type Pair = tuple[Words, Words]
type Counts = tuple[int, ...]
ROOT = Path(__file__).parent


def occurrences(row: Words, key: Words) -> int:
    """Scan every word position directly, including overlaps."""
    return sum(row[k : k + len(key)] == key for k in range(len(row)))


def observe(pages: list[Pair], left: Words, donor: Words, right: Words) -> Counts:
    """Read a single exact question through the entire fixture."""
    full, empty = left + donor + right, left + right
    hits = [0] * 8
    for number, (before, after) in enumerate(pages, 1):
        x = (ask.START, *before, ask.END)
        y = (ask.START, *after, ask.END)
        a, b = occurrences(x, full), occurrences(x, empty)
        c, d = occurrences(y, full), occurrences(y, empty)
        if a == 1 and not b:
            hits[0] += 1
            hits[5] += not occurrences(y, donor)
            if c == 1 and not d:
                hits[1] += 1
                hits[3] += before == after
                hits[6] = hits[6] or number
            if d == 1 and not c:
                hits[2] += 1
                hits[7] = hits[7] or number
        hits[4] += c == 1 and not d and not a and b == 1
    return tuple(hits)


def independent(questions: list[str], pages: list[Pair]) -> list[Counts]:
    """Collect conditional and position-free controls without any integer IDs."""
    answers: list[Counts] = []
    for row in questions:
        gap, a, left, span, right, b = row.split("\t")
        donor = tuple(span.split())
        narrow = observe(pages, (left,), donor, (right,))
        wide = observe(
            pages, (a, left) if a else (left,), donor, (right, b) if b else (right,)
        )
        eligible = [after for before, after in pages if occurrences(before, donor) == 1]
        gone = sum(not occurrences(after, donor) for after in eligible)
        answers.append((int(gap), *narrow, *wide, len(eligible), gone))
    return answers


def sample() -> tuple[list[Pair], list[str]]:
    """Generate short natural edits with boundaries, repeats and unseen forms."""
    rng = Random(49234)  # ruff: ignore[suspicious-non-cryptographic-random-usage]
    words = ("A", "a", "the", "M", "Y", ",", "Ō")
    pages: list[Pair] = []
    questions: list[str] = []
    for _ in range(90):
        x: Words = tuple(rng.choices(words, k=rng.randrange(1, 12)))
        y = tuple(w for w in x if rng.randrange(3))
        if y:
            pages.extend(((x, x), (x, y), (y, x)))
        ids = {label: n for n, label in enumerate(dict.fromkeys(x), 1)}
        a, b = tuple(map(ids.__getitem__, x)), tuple(map(ids.__getitem__, y))
        action = write.transfer(a, b, paths.analyze(a, b).first)
        questions.extend(ask.queries(list(x), a, b, action))
    # Force multi-byte IDs and exercise missing donors and outer context.
    long = tuple(f"word{i}" for i in range(200))
    pages.append((long, long[:148] + long[149:]))
    questions.extend(
        (
            "148\tword146\tword147\tword148\tword149\tword150",
            "148\tunknown\tword147\tword148\tword149\tword150",
            "9\t\tSTART OF PARAGRAPH\tunknown\tY\ta",
        )
    )
    return pages, questions


class WithdrawalTests(unittest.TestCase):
    """Distinguish missing evidence from historically empty intervals."""

    def test_no_observation(self) -> None:
        """An unobserved question cannot pass the main no-counterexample check."""
        flags = issue.UNKNOWN.withdrawals(common=True)
        skipped = [m for m, stop in zip(issue.METHODS, flags, strict=True) if stop]
        self.assertEqual(skipped, ["seen"])

    def test_partial_evidence(self) -> None:
        """One retention blocks the original test but not the majority control."""
        near = issue.Interval(4, 1, 2, 1, 0, 2, 19, 24)
        far = issue.Interval(2, 0, 2, 0, 1, 0, 0, 24)
        record = issue.Evidence(near, far, 8, 2)
        tests = record.withdrawals(common=True)
        skipped = [m for m, stop in zip(issue.METHODS, tests, strict=True) if stop]
        self.assertEqual(skipped, ["majority", "any", "wide", "changed"])

    def test_boundary_question(self) -> None:
        """An entire missing passage still has the two structural boundaries."""
        action = ((0, (1, 2)),)
        question = list(ask.queries(["from", "here"], (1, 2), (), action))
        self.assertEqual(question, [f"0\t\t{ask.START}\tfrom here\t{ask.END}\t"])

    def test_verification(self) -> None:
        """Check both widths separately, including changed outer positions."""
        prompt = f"0\t\t{ask.START}\tfrom\there\ta"
        x = "from here a train"
        self.assertTrue(verify.allowed(prompt, x, x, wide=True, lost=False))
        self.assertFalse(verify.allowed(prompt, x, x, wide=True, lost=True))
        y = "here the train"
        self.assertTrue(verify.allowed(prompt, x, y, wide=False, lost=True))
        self.assertFalse(verify.allowed(prompt, x, y, wide=True, lost=True))

    def test_repeated_alternative(self) -> None:
        """Two overlapping earlier candidates disqualify the witness."""
        prompt = "1\t\tx\ty\tx\t"
        self.assertFalse(
            verify.allowed(prompt, "x y x y x", "x x", wide=False, lost=True)
        )

    def test_concentration(self) -> None:
        """Different origins can share the same earlier occupant."""
        sample = concentration.Distribution()
        for i in range(12):
            sample.add(concentration.Context("a", "word", str(i)))
        sample.add(concentration.Context("a", "word", "6"))
        self.assertEqual(sample.amounts(), (13, 1, 13, 13, 12, 2, 11))
        for donor, kind in (("Ō ٣", "letters"), ("٣", "digits"), ("?", "marks")):
            self.assertEqual(concentration.Context("a", donor, ".").content(), kind)


@unittest.skipUnless(shutil.which("g++"), "C++20 required")
class TrainingTests(unittest.TestCase):
    """Verify both caching and observation from the same literal fixture."""

    def test_training(self) -> None:
        """Require exact agreement for every field, query order and witness."""
        pages, questions = sample()
        rows = "".join(
            f"{i}\t1\t{i}\t{i}\t{' '.join(a)}\t{' '.join(b)}\n"
            for i, (a, b) in enumerate(pages, 1)
        )
        with tempfile.TemporaryDirectory() as folder:
            work = Path(folder)
            for name in ("cache", "observe"):
                subprocess.run(
                    [
                        "g++",
                        "-std=c++20",
                        "-O2",
                        "-Wall",
                        "-Wextra",
                        "-Werror",
                        ROOT / f"{name}.cpp",
                        "-o",
                        work / name,
                    ],
                    check=True,
                )
            subprocess.run(
                [work / "cache", work],
                input=rows,
                encoding="utf-8",
                check=True,
                capture_output=True,
            )
            out = subprocess.run(
                [work / "observe", work],
                input="\n".join(questions) + "\n",
                encoding="utf-8",
                capture_output=True,
                check=True,
            )
            actual = [tuple(map(int, line.split())) for line in out.stdout.splitlines()]
            self.assertEqual(actual, independent(questions, pages))
