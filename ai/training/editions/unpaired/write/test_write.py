"""Construct small cohorts and compare every report polarity with hand counts."""

from __future__ import annotations

# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]
import hashlib
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.editions.unpaired.write.reference import (
    FIRST,
    PANELS,
    SIX,
    Key,
)
from ai.training.editions.unpaired.write.run import (
    HEADER,
    OUT,
    WRITERS,
    Job,
    compile_program,
    seal,
    write,
)
from ai.training.editions.unpaired.write.score import (
    BY_BOOK,
    PAIRED,
    Answer,
    read,
    score,
)
from ai.training.editions.write.run import END

EXAMPLES = (
    ("a", "rain .", "a b c d e f g h i j k l m"),
    ("a", "here", "here"),
    ("b", "stay , the 2 .", "stay , the 3 3 3 3 3 3 3"),
)


def data(base: Path) -> Job:
    """Supply every opening of each small example, with known novelty flags."""
    job = Job("x-y", base, base, ("alternative", "second"))
    prompts = []
    with (base / "evaluation.tsv").open("w", encoding="utf-8") as f:
        for i, (book, x, y) in enumerate(EXAMPLES):
            print(i, book, 1, i + 1, x, y, sep="\t", file=f)
            for k in range(len(y.split()) + 1):
                prompts.append((k, x.split(), y.split()[:k], i))
    with (
        job.requests.open("w", encoding="utf-8") as requests,
        (base / "positions.tsv").open("w", encoding="utf-8") as positions,
    ):
        for k, source, prefix, row in sorted(prompts):
            print(" ".join(source), " ".join(prefix), sep="\t", file=requests)
            long = k + 6 <= len(EXAMPLES[row][2].split())
            print(row, k, int(row != 1), int(long), sep="\t", file=positions)
    return job


def simulated(row: int, k: int, name: str) -> str:
    """Engineer known failures in the first, sixth and seventh positions."""
    source = EXAMPLES[row][2].split()
    actual = [*source[k:], END]
    if row == 0:
        if name == "second":
            if k in {1, 3}:
                actual[0] = "wrong"
            if k == 4:
                actual = [END]
        else:
            if k in {0, 6}:
                actual[6] = "wrong"
            if k in {1, 2}:
                actual[0] = "other"
    if row == 1 and k == 1 and name != "second":
        actual = ["again", END]
    return " ".join(actual if k in {0, 6} else actual[:6])


def ledgers(job: Job) -> None:
    """Make the seven writers agree in each condition to test coverage."""
    rows = (job.root / "positions.tsv").read_text(encoding="utf-8").splitlines()
    for name in job.conditions:
        with job.ledger(name).open("w", encoding="utf-8") as f:
            f.write(HEADER)
            for line in rows:
                i, k, _, _ = map(int, line.split())
                prediction = simulated(i, k, name)
                print(
                    k, 0, 0, 0, 1, 0, *([prediction] * len(WRITERS)), sep="\t", file=f
                )


def work() -> TemporaryDirectory[str]:
    """Make all artifacts disposable and isolate tests from any corpus files."""
    OUT.mkdir(exist_ok=True, parents=True)
    return TemporaryDirectory(dir=OUT)


class TestScoring(unittest.TestCase):
    """Check membership, matching and all signs against hand-counted examples."""

    def test_members(self) -> None:
        """A repeated new word and punctuation do not give two new spellings."""
        with work() as tmp:
            job = data(Path(tmp))
            key = Key.read(job)
        self.assertEqual(len(key.requests), 27)
        b = key.books["b"]
        have = {p: (v & b).bit_count() for p, v in key.panels.items()}
        self.assertEqual(have["new"], 1)
        self.assertEqual(have["word"], 8)
        self.assertEqual(have["six"], 4)
        self.assertEqual(have["start_changed"], 1)
        for p in ("start_hard", "start_two_new", "k6_full", "k6_two_new", "hard"):
            self.assertEqual(have[p], 0)
        self.assertEqual(key.panels["first"].bit_count(), 24)

    def test_by_book(self) -> None:
        """Disagreement includes different incorrect words in the opening."""
        with work() as tmp:
            job = data(Path(tmp))
            ledgers(job)
            score(job)
            rows = (job.out / "by_book.tsv").read_text(encoding="utf-8").splitlines()
            key = Key.read(job)
            results = read(job, key, "second")
        self.assertEqual(rows[0].split(), list(BY_BOOK))
        self.assertEqual(len(rows), 1 + 2 * len(PANELS) * 2 * len(WRITERS))
        counts = {}
        for row in rows[1:]:
            _, book, panel, condition, writer, *cells = row.split("\t")
            if book == "a" and condition == "alternative":
                counts[panel] = tuple(map(int, cells))
            if condition == "second" and writer == "strong":
                self.assertEqual(cells[2:], ["0", "0", "0"])
        self.assertEqual(counts["first"], (14, 11, 5, 2, 2))
        for panel in ("word", "new"):
            self.assertEqual(counts[panel], (12, 10, 4, 1, 2))
        self.assertEqual(counts["continue"], (12, 12, 1, 0, 1))
        self.assertEqual(counts["stop"], (2, 1, 1, 1, 0))
        for panel in ("six", "novel", "clear", "hard"):
            self.assertEqual(counts[panel], (7, 5, 4, 1, 2))
        for panel in ("start_six", "start_hard", "k6_six", "k6_hard"):
            self.assertEqual(counts[panel], (1, 1, 0, 0, 0))
        self.assertEqual(counts["start_full"], (2, 1, 1, 1, 0))
        for panel in ("start_changed", "start_two_new", "k6_full", "k6_two_new"):
            self.assertEqual(counts[panel], (1, 0, 1, 1, 0))
        m = results[("alternative", "strong")]
        self.assertEqual((m.differ[FIRST] & key.panels["first"]).bit_count(), 5)
        self.assertEqual((m.exact[SIX] & key.panels["hard"]).bit_count(), 5)

    def test_paired(self) -> None:
        """Reverse the focus and check that the ordered contrasts retain their sign."""
        with work() as tmp:
            job = data(Path(tmp))
            ledgers(job)
            score(job, "alternative")
            rows = (job.out / "paired.tsv").read_text(encoding="utf-8").splitlines()
        self.assertEqual(rows[0].split(), list(PAIRED))
        self.assertEqual(len(rows), 1 + 2 * len(PANELS) * 2)
        self.assertIn("x-y\ta\tsix\tsecond\talternative\t7\t1\t2", rows)
        self.assertIn("x-y\ta\tsix\talternative\tsecond\t7\t2\t1", rows)

    def test_prefix_mismatch(self) -> None:
        """Reject accidental disclosure, mismatched prompt rows and incomplete coverage."""
        with work() as tmp:
            job = data(Path(tmp))
            original = job.requests.read_text(encoding="utf-8")
            edited = original.replace("rain .\t\n", "rain .\ta\n")
            job.requests.write_text(edited, encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "differs"):
                Key.read(job)
            job.requests.write_text(
                original.rsplit("\n", 2)[0] + "\n", encoding="utf-8"
            )
            with self.assertRaises(ValueError):
                Key.read(job)

    def test_malformed(self) -> None:
        """A full answer has End, a short answer must consume its allowance or end."""
        for k, raw in (
            (1, ""),
            (1, "a  b [End]"),
            (6, "a b c d e f"),
            (0, "a [End] b [End]"),
            (2, "a b c d e f [End]"),
            (1, "a b"),
        ):
            with self.subTest(k=k, raw=raw), self.assertRaises(ValueError):
                Answer.read(raw, k)
        self.assertEqual(Answer.read("a b c d e f", 2).six, "a b c d e f")
        self.assertEqual(Answer.read("a b c d e f [End]", 0).six, "a b c d e f")
        with work() as tmp:
            job = data(Path(tmp))
            ledgers(job)
            job.ledger("second").write_text("missing\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "header"):
                score(job)


class TestWriter(unittest.TestCase):
    """Use the real C++ writer and synthetic English without any evaluation file."""

    def test_closed(self) -> None:
        """Reassignment preserves unpaired methods and reordered prompts preserve answers."""
        with work() as tmp:
            job = Job("x-y", Path(tmp), Path(tmp), ("second", "other"))
            exe = compile_program(job.out)
            job.train("second").parent.mkdir()
            records = (
                ("bring my keys back .", "bring my toys back ."),
                ("take the keys home .", "take the toys home ."),
                ("his keys were new .", "his toys were new ."),
                ("many cars run .", "many cars run ."),
            )
            for name in job.conditions:
                with job.train(name).open("w", encoding="utf-8") as f:
                    for i, (x, y) in enumerate(records):
                        print(
                            x,
                            y if name == "second" else records[i - 1][1],
                            sep="\t",
                            file=f,
                        )
            prompts = (
                "her keys are blue .\t",
                "ζ walked past the keys by dusk .\tζ walked past the keys by",
                "her keys are blue .\ther",
            )
            job.requests.write_text("\n".join(prompts) + "\n", encoding="utf-8")
            for name in job.conditions:
                write(exe, job.train(name), job.requests, job.ledger(name))
            seal(job)
            for line in (
                (job.out / "forecasts.sha256").read_text(encoding="utf-8").splitlines()
            ):
                digest, filename = line.split("  ", 1)
                self.assertEqual(
                    hashlib.sha256(Path(filename).read_bytes()).hexdigest(), digest
                )
            after = job.ledger("second").read_text(encoding="utf-8").splitlines()[1:]
            self.assertEqual(after[0].split("\t")[6], "her toys are blue . [End]")
            other = job.ledger("other").read_text(encoding="utf-8").splitlines()[1:]
            for lhs, rhs in zip(after, other, strict=True):
                self.assertEqual(lhs.split("\t")[-3:], rhs.split("\t")[-3:])
            job.requests.write_text(
                "\n".join(reversed(prompts)) + "\n", encoding="utf-8"
            )
            write(exe, job.train("second"), job.requests, job.ledger("reverse"))
            new = job.ledger("reverse").read_text(encoding="utf-8").splitlines()[1:]
            self.assertEqual(new, list(reversed(after)))
