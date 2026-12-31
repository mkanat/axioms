# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]
"""Exercise the writer, training groups, sealing and both independent scorers."""

from __future__ import annotations

import csv
import subprocess
import unittest
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import override

from ai.training.simple.write import (
    calibrate,
    compare,
    decisions,
    exchange,
    free,
    live,
    prepare,
    run,
    score,
    turns,
)


def temporary() -> TemporaryDirectory[str]:
    """Keep transient fixtures inside the writer scratch space."""
    prepare.WORK.mkdir(parents=True, exist_ok=True)
    return TemporaryDirectory(dir=prepare.WORK)


class Inputs(unittest.TestCase):
    """Use small text files with nonadjacent retained articles."""

    folder: Path = Path()

    @override
    def setUp(self) -> None:
        """Use no external training rows or metadata."""
        d = temporary()
        self.addCleanup(d.cleanup)
        self.folder = Path(d.name)
        for prefix in ("train", "dev"):
            (self.folder / f"{prefix}.en.txt").write_text(
                "The road .\n\nThe GÄRDEN .\n", encoding="utf-8"
            )
            (self.folder / f"{prefix}.simple.txt").write_text(
                "A road .\nEmpty\nA garden .\n", encoding="utf-8"
            )

    def test_stream(self) -> None:
        """Questions arrive one Mass at a time without a target length."""
        prepare.openings("dev", self.folder)
        self.assertEqual(
            (self.folder / "write" / "dev.questions").read_text(encoding="utf-8"),
            "0\tthe road .\n+\ta\n+\troad\n+\t.\n2\tthe gärden .\n+\ta\n+\tgarden\n+\t.\n",
        )

    def test_shift(self) -> None:
        """Rotation uses retained pairs and preserves each marginal."""
        p = list(prepare.pairs(self.folder, "shift"))
        self.assertEqual([item[:2] for item in p], [(0, 2), (2, 0)])
        self.assertEqual(p[0][-1], "a garden .")

    def test_matching(self) -> None:
        """Use strict reciprocal rows and the same ordinal for their control."""
        folder = self.folder / "align"
        folder.mkdir()
        (folder / "train.hidden.pairs.tsv").write_text(
            "0\t2\t1\t1\t1\n1\t-1\t0\t0\t0\n2\t0\t1\t1\t0\n", encoding="utf-8"
        )
        self.assertEqual(
            list(prepare.pairs(self.folder, "hidden")),
            [(0, 2, "the road .", "a garden .")],
        )
        self.assertEqual(
            list(prepare.pairs(self.folder, "kept")), [(0, 0, "the road .", "a road .")]
        )

    def test_sequence(self) -> None:
        """Retain subsequent reciprocal pairs even when the first vote was inconclusive."""
        folder = self.folder / "align"
        folder.mkdir()
        f = folder / "train.sequence.pairs.tsv"
        f.write_text("0\t2\t1\t1\t0\n1\t-1\t0\t0\t0\n2\t0\t1\t1\t1\n", encoding="utf-8")
        self.assertEqual(prepare.discover(self.folder, "sequence"), {0: 2, 2: 0})
        self.assertEqual(prepare.discover(self.folder, "verified"), {0: 0, 2: 2})
        f.write_text("0\t2\t1\t1\t0\n1\t2\t1\t1\t1\n", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "Repeated"):
            prepare.discover(self.folder, "sequence")

    def test_opportunities(self) -> None:
        """At least seven real words are needed for a six after a nonempty opening."""
        self.assertEqual(compare.eligible(bytes(6), "six"), 0)
        self.assertEqual(compare.eligible(bytes(7), "six"), 1)
        self.assertEqual(compare.eligible(bytes(7), "next"), 7)
        self.assertEqual(compare.eligible(bytes(7), "through"), 7)

    def test_canonical(self) -> None:
        """Never silently reinterpret extra fields in text rows."""
        f = self.folder / "train.en.txt"
        f.write_text("a\tb\n", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "canonical"):
            list(prepare.rows(f))

    def test_selected(self) -> None:
        """Tie counts through six, then prefer more through End, then more next."""
        f = self.folder / "b.tsv"
        with f.open("w", encoding="utf-8") as out:
            print("group\tmethod\tcomparison\tquestion\thits", file=out)
            for writer, values in (
                ("a", (9, 21, 30)),
                ("b", (10, 13, 30)),
                ("c", (10, 14, 22)),
                ("d", (10, 14, 23)),
                ("e", (10, 14, 23)),
            ):
                for q, count in zip(calibrate.ORDER, values, strict=True):
                    print(f"all\t{writer}\tbase\t{q}\t{count}", file=out)
        self.assertEqual(calibrate.select(f, tuple("abcde")), "d")


class Decisions(unittest.TestCase):
    """End-to-end checks on invented paired articles."""

    def test_raw_prompt(self) -> None:
        """Tokenization never supplies a target word."""
        self.assertEqual(
            list(live.prompts(["A road.\tA\n"], ready=False)), ["a road .\ta\n"]
        )
        self.assertEqual(list(live.prompts(["A .\t\n"], ready=True)), ["a .\t\n"])
        with self.assertRaisesRegex(ValueError, "Supply"):
            list(live.prompts(["A road."], ready=False))

    def test_exchange(self) -> None:
        """Check entry, partial change, and resumption on a single observed change."""
        a = (4, 5, 6)
        claim = exchange.Change(1, (5,), (10, 11), 12, 3, 0, 4)

        def pick(p: tuple[int, ...]) -> exchange.Placement:
            return exchange.choose(exchange.proposals(a, p, (1, 1), [claim]))[
                ("two", "all")
            ]

        self.assertEqual((pick((4,)).word, pick((4,)).when()), (10, "enter"))
        self.assertEqual((pick((4, 10)).word, pick((4, 10)).when()), (11, "during"))
        self.assertEqual(
            (pick((4, 10, 11)).word, pick((4, 10, 11)).when()), (6, "after")
        )
        self.assertEqual(list(exchange.proposals(a, (99, 10), (0, 0), [claim])), [])

    def test_turns(self) -> None:
        """Recover a correct six requiring two independent interventions."""
        a = (3, 5, 6, 9)
        text = (3, 5, 6, 7, 8, 9, 10)
        labels = {m: i for i, m in enumerate(turns.RULES)}
        claims = []
        trace: list[tuple[int, ...]] = []
        for j, w in enumerate((*text, 0)):
            choices = [w] * len(labels)
            if j in {1, 3}:
                choices[labels["base"]] = 17
            claims.append(tuple(choices))
            trace.append((*([0] * 20), decisions.ROLE + 1 if j == 1 else w))
        article = decisions.Article(1, a, text, trace, claims, labels)
        recovered = list(turns.hits(article))
        self.assertEqual(len(recovered), 1)
        first = recovered[0]
        self.assertEqual(first.required, "P.L...")
        self.assertTrue(first.absent_word)
        self.assertIn("only3", first.successes)
        self.assertNotIn("only2", first.successes)
        self.assertIn("new_gain_both", set(turns.tags(first, fresh=True, letters=True)))

    def test_execution(self) -> None:
        """Check the C++ interval, agreement, movement, cache and exposure edge cases."""
        with temporary() as d:
            file = Path(d) / "test"
            subprocess.run(
                [
                    "g++",
                    "-std=c++20",
                    "-O1",
                    "-Wall",
                    "-Wextra",
                    "-Werror",
                    run.HERE / "test.cpp",
                    "-o",
                    file,
                ],
                check=True,
            )
            self.assertEqual(subprocess.run([file], check=True).returncode, 0)

    def test_explanation(self) -> None:
        """Display a genuine transfer and verify the later recomputed positions."""
        with temporary() as d:
            file = Path(d) / "explain"
            subprocess.run(
                [
                    "g++",
                    "-std=c++20",
                    "-O1",
                    "-Wall",
                    "-Wextra",
                    "-Werror",
                    run.HERE / "explain.cpp",
                    "-o",
                    file,
                ],
                check=True,
            )
            rows = Path(d) / "toy.pairs"
            rows.write_text(
                "a ( red ) east .\ta east .\na ( blue ) west .\ta west .\n"
                "a ( purple ) up .\ta up .\na ( silver blue ) west .\ta west .\n",
                encoding="utf-8",
            )
            result = subprocess.run(
                [file, rows, *run.selection(), "6"],
                input="a ( other ) north .\ta\n",
                text=True,
                capture_output=True,
                check=True,
            )
            traces = list(
                csv.DictReader(result.stdout.splitlines()[2:], delimiter="\t")
            )
            self.assertEqual([t["origin"] for t in traces], ["1", "5", "6"])
            self.assertEqual([t["output"] for t in traces], ["north", ".", "[End]"])
            self.assertEqual(traces[0]["actual_plurality"], "west")
            for order in ("Simple_first", "ordinary_first"):
                self.assertTrue(traces[0][order].endswith("3/4 +3 gives north"))

    def test_ends(self) -> None:
        """An early ending only counts through End when the text also agrees."""
        totals: Counter[str] = Counter()
        fields = [
            "training",
            "source",
            "opening",
            "repeat",
            "triple",
            "author_training",
            "author_source",
            "author_opening",
            "author_repeat",
            "author_triple",
        ]
        row = dict.fromkeys(fields, "0")
        row.update(words="5", left="5", match="4", through="0", end_hit="1", stop="end")
        free.record(totals, row)
        self.assertEqual(
            (totals["through"], totals["short_exact"], totals["end_on_time"]), (0, 0, 1)
        )
        row.update(words="5", left="8", end_hit="0")
        free.record(totals, row)
        self.assertEqual(
            (totals["premature"], totals["eligible6"], totals["matched6"]), (1, 1, 0)
        )

    def test_completions(self) -> None:
        """Two different unseen continuations cannot affect the first full reply."""
        with temporary() as d:
            folder = Path(d)
            training = folder / "ordinary.pairs"
            training.write_text(
                "a ( red ) east .\ta east .\na ( blue ) west .\ta west .\na ( purple ) up .\ta up .\na ( yellow ) down .\ta down .\n",
                encoding="utf-8",
            )
            questions = folder / "dev.questions"
            questions.write_text(
                "8\ta ( other ) north .\n+\ta\n+\tnorth\n+\t.\n10\ta ( other ) north .\n+\ta\n+\tsouth\n+\t.\n",
                encoding="utf-8",
            )
            prefix = run.issue(
                "dev",
                "ordinary",
                run.Choice("license_near", "concur"),
                brief=False,
                lexicon=None,
                pilot=False,
                folder=folder,
            )
            score.grade(prefix, training, questions)
            free.assess(prefix, training, questions)
            with run.path(prefix, "free.tsv").open(encoding="utf-8") as stream:
                outputs = [
                    r
                    for r in csv.DictReader(stream, delimiter="\t")
                    if r["method"] == "paired"
                ]
            self.assertEqual([o["words"] for o in outputs], ["a north .", "a north ."])
            self.assertEqual([o["stop"] for o in outputs], ["end", "end"])
            with run.path(prefix, "effects.tsv").open(encoding="utf-8") as f:
                record = next(
                    r
                    for r in csv.DictReader(f, delimiter="\t")
                    if r["group"] == "start"
                    and r["method"] == "paired"
                    and r["question"] == "through"
                )
            self.assertEqual((record["hits"], record["n"]), ("1", "2"))
            questions.write_text("tampered\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Changed file"):
                score.validate(prefix)


if __name__ == "__main__":
    unittest.main()
