# ruff: file-ignore[pytest-unittest-assertion,pytest-unittest-raises-assertion]
"""Exercise exact ordering, source interventions and separation on invented rows."""

from __future__ import annotations

import subprocess
import unittest
from collections import Counter
from functools import cached_property
from itertools import combinations_with_replacement, permutations, product
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import ClassVar, override

from ai.training.descriptions.order.audit import (
    Observations,
    check,
    original,
    shape,
    vote,
)
from ai.training.descriptions.order.prepare import observed, prepare, reserve, training
from ai.training.descriptions.order.projection import train, verify
from ai.training.descriptions.order.ranking import answers, permutation, position
from ai.training.descriptions.order.score import changes, margin, score
from ai.training.descriptions.order.write import compile_writer, teaching, write


class Invariants(unittest.TestCase):
    """Keep these checks independent of an installed compiler or data."""

    def test_rank(self) -> None:
        """Try every multiset over three symbols through seven positions."""
        for n in range(1, 8):
            for bag in combinations_with_replacement(("a", "é", "雨"), n):
                choices = sorted(set(permutations(bag)))
                for i, row in enumerate(choices):
                    self.assertEqual(position(row), (len(choices), i))
                    self.assertEqual(permutation(bag, i), row)
                with self.assertRaises(ValueError):
                    permutation(bag, len(choices))

    def test_hidden_order(self) -> None:
        """Even repeated target spellings must reveal no relative order."""
        forms = {
            observed(11, "b a x a z", " ".join(x)).line(hidden=True)
            for x in permutations("abac")
        }
        self.assertEqual(forms, {"a a b c\t2 4 2 4 1 1 0 0\n"})

    def test_changed_pairs(self) -> None:
        """Ignore unchanged comparisons and match repeated occurrences in order."""
        self.assertEqual(changes(tuple("abcd"), tuple("acbd")), (("b", "c"),))
        self.assertEqual(
            changes(tuple("aabc"), tuple("baac")), (("a", "b"), ("a", "b"))
        )
        self.assertEqual(changes(tuple("abc"), tuple("abc")), ())
        with self.assertRaises(ValueError):
            changes(tuple("abc"), tuple("aac"))

    def test_majority(self) -> None:
        """A tied or empty cell reverts to all earlier votes."""
        forward = shape((2, 3), (4, 7))
        back = shape((4, 7), (2, 3))
        mixed = shape((1, 4), (2, 3))
        examples = Counter({forward: 2, back: -5, mixed: 0})
        self.assertEqual(vote("joint", examples, forward), 1)
        self.assertEqual(vote("mirror", examples, forward), -1)
        self.assertEqual(vote("joint", examples, mixed), -1)
        self.assertEqual(vote("joint", examples, shape((0, 0), (3, 4))), -1)
        self.assertEqual(vote("source", examples, mixed), 0)

    def test_splits(self) -> None:
        """Require a disjoint reserve even when an entity occurs at two ordinals."""
        with TemporaryDirectory() as tmp:
            folder = Path(tmp)

            def rows(name: str, lines: list[str]) -> None:
                (folder / name).write_text(
                    "".join(w + "\n" for w in lines), encoding="utf-8"
                )

            first = [f"d {i}" for i in range(11)]
            rows("train.first.txt", first)
            rows("train.clean.txt", first)
            keys = ["Q3" if i in {0, 6} else "-" for i in range(11)]
            rows("train.entities", [f"{i}\t1\t{key}" for i, key in enumerate(keys)])
            training(folder, folder)
            self.assertEqual(
                [item.ordinal for item in reserve(folder / "reserved")], [5, 10]
            )
            self.assertEqual((folder / "teach").read_text().count("\n"), 7)
            self.assertEqual((folder / "extra").read_text().count("\n"), 4)
            self.assertEqual(teaching("dev", folder), [folder / "teach"])
            self.assertEqual(teaching("reserve", folder), teaching("dev", folder))
            self.assertEqual(
                teaching("test", folder), [folder / "teach", folder / "extra"]
            )
            self.assertEqual(train(folder, folder), (7, 4, 2))
            prepare(folder, "reserve", reserve(folder / "reserved"))
            self.assertEqual(verify("reserve", folder, folder), (2, 0))
            (folder / "teach").write_bytes(b"a b\t1 1 2 2\n")
            with self.assertRaises(ValueError):
                train(folder, folder)

    def test_unchanged_queries(self) -> None:
        """Check all visible words against independent source reconstruction."""
        with TemporaryDirectory() as tmp:
            folder = Path(tmp)
            first = ["c c a B", "a b", "b y c a", "a c b"]
            labels = ["c a b", "a b", "c a b", "b c a"]
            for name, rows in (("first", first), ("clean", labels)):
                (folder / f"dev.{name}.txt").write_text(
                    "\n".join(rows) + "\n", encoding="utf-8"
                )
            items = [
                observed(i, a.casefold(), b)
                for i, (a, b) in enumerate(zip(first, labels, strict=True))
            ]
            prepare(folder, "dev", items)
            self.assertEqual(verify("dev", folder, folder), (4, 1))
            (folder / "dev.paired.rivals").write_text(
                "c a b\tb c a\n" * 2, encoding="utf-8"
            )
            with self.assertRaises(ValueError):
                verify("dev", folder, folder)


class Writer(unittest.TestCase):
    """Exercise the compiled writer in a folder with no answers."""

    executable: ClassVar[Path]

    @classmethod
    @override
    def setUpClass(cls) -> None:
        """Compile once and discard the executable after the tests."""
        d = cls.enterClassContext(TemporaryDirectory())
        cls.executable = compile_writer(Path(d))

    @cached_property
    def folder(self) -> Path:
        """Start each invented study in an empty directory."""
        return Path(self.enterContext(TemporaryDirectory()))

    def run_open(
        self, rows: list[tuple[str, str]], queries: list[tuple[str, str]]
    ) -> None:
        """Withhold all gold files until every choice is saved."""
        projection = "".join(
            observed(i, a, b).line(hidden=False) for i, (a, b) in enumerate(rows)
        )
        (self.folder / "teach").write_text(projection, encoding="utf-8")
        prepare(
            self.folder, "dev", (observed(i, a, b) for i, (a, b) in enumerate(queries))
        )
        gold = {path: path.read_bytes() for path in self.folder.glob("*.gold")}
        for path in gold:
            path.unlink()
        write("dev", self.folder, self.executable)
        for path, raw in gold.items():
            path.write_bytes(raw)

    def test_reverse(self) -> None:
        """Observed transfer can consistently reverse paragraph order."""
        sample = [("a b", "b a"), ("b a", "a b")]
        self.run_open(sample, sample)
        for restricted in (False, True):
            a, b = answers(
                "dev", folder=self.folder, paired=True, restricted=restricted
            )
            self.assertEqual(margin(a, b, "joint"), 2)
            self.assertEqual(margin(a, b, "source"), -2)
            for row in (a, b):
                self.assertEqual(row.credit("joint"), 1)
                self.assertEqual(row.credit("source"), 0)
                self.assertEqual(row.credit("short"), 0.5)
        score("dev", folder=self.folder)

    def test_independent(self) -> None:
        """Check every winner with repeated words, punctuation and unseen spellings."""
        phrases = ("b a", "b x a", "a z b", "c", "a b a", "c a b", "a b", "z", "a c")
        training_rows: list[tuple[str, str]] = [
            (phrases[i % len(phrases)], " ".join(order))
            for size in range(1, 5)
            for i, order in enumerate(product("abcu", repeat=size))
        ]
        test = [
            (phrases[i % len(phrases)], " ".join(row))
            for i, row in enumerate(product("abcδ", repeat=3))
        ] + [("d e", "c a b a ! é d"), ("a d", "é ! a b c a d")]
        self.run_open(training_rows, test)
        all_answers = list(answers("dev", folder=self.folder))
        self.assertEqual(len(all_answers), 62)
        memory = Observations(all_answers)
        memory.read([self.folder / "teach"])
        for row in all_answers:
            original(row, *test[row.ordinal])
            check(row, memory)
        for row in answers("dev", paired=True, restricted=True, folder=self.folder):
            check(row, memory)

    def test_inconsistent(self) -> None:
        """The writer must reject an unsorted bag and mismatched repeated positions."""
        src = self.folder / "ask"
        training_rows = self.folder / "teach"
        training_rows.write_bytes(b"a b\t1 1 2 2\n")
        for line in (b"b a\t1 1 2 2\n", b"a a b\t1 1 2 2 3 3\n", b"a b\t1 0 0 0\n"):
            src.write_bytes(line)
            with self.assertRaises(subprocess.CalledProcessError):
                subprocess.run(
                    [self.executable, src, self.folder / "out", "-", training_rows],
                    capture_output=True,
                    check=True,
                )


if __name__ == "__main__":
    unittest.main()
