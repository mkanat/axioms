"""Check the accelerated panel against whole occurrences and literal subsets."""

# ruff: file-ignore[pytest-unittest-assertion]  # Standard library tests.
from __future__ import annotations

import subprocess
import unittest
from itertools import combinations, product
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from .reference import Matrix, ladder
from .run import clues, compile_engine
from .score import Case, paired, parse

if TYPE_CHECKING:
    from .reference import Label


def match(binary: Path, matrix: Matrix, questions: list[list[Label]]) -> None:
    """Compare every output and tie break, including repeated calls in one run."""
    train = binary.parent / "tiny.train"
    train.write_text(
        "".join(" ".join(map(str, [doc, *row])) + "\n" for doc, row in matrix.rows),
        encoding="utf-8",
    )
    lines = "".join(
        " ".join(map(str, [i, *(x for label in q for x in label)])) + "\n"
        for i, q in enumerate(questions)
    )
    output = subprocess.run(
        [str(binary), str(train)],
        input=lines,
        text=True,
        capture_output=True,
        check=True,
    ).stdout.splitlines()
    for i, (line, q) in enumerate(zip(output, questions, strict=True)):
        oracle = matrix.answer(i, q)
        found = parse(line)
        if oracle != found:
            raise AssertionError((matrix.rows, q, oracle, found))


class TestCondition(unittest.TestCase):
    """Exercise depth, path compression, grouping, ranking and visibility."""

    def test_literal_panel(self) -> None:
        """Try every visible word assignment on two sides up to width three."""
        root = Matrix.top(
            [
                (0, [1, 2, 3, -2, 1, -2, 3, 1]),
                (1, [1, 1, -2, 2, 1, 2, 1]),
                (2, [1, 2, 3, -2, 1]),
                (0, [2, 1, 2, 1, -1]),
                (3, [2, 1, 3, -2, 1, 2, 1]),
                (4, [-1, -2, 1, 3, 2, 2, -1]),
            ]
        )
        offsets = (-1, 1, -2, 2, -3, 3)
        prompts = [
            list(zip(offsets[:n], ws, strict=True))
            for n in range(5)
            for ws in product([0, 1, 2, 3, -2], repeat=n)
        ]
        prompts.extend(
            [list(zip(offsets, ws, strict=True)) for ws in product([1, 2], repeat=6)]
        )
        with TemporaryDirectory() as name:
            binary = Path(name) / "cells"
            compile_engine(binary)
            match(binary, root, prompts)
            match(
                binary,
                Matrix.top([(0, [1, -1, -2]), (1, [1, -1, -2])]),
                [[(1, -1), (2, -2)], [], [(1, 0)]],
            )
            match(
                binary,
                Matrix.top([(0, [1]), (1, [2]), (1, [1])]),
                [[], [(1, -1)], [(-1, 2)]],
            )
            for d in (1, 3, 5):
                matrix, labels = ladder(d)
                match(binary, matrix, [labels, labels[:-1]])
            # Exercising bit 63 with 63 unknown clues does not require
            # enumerating 2**64 subsets in the acceleration.
            train = binary.parent / "tiny.train"
            train.write_text(
                "".join(f"{i} 8 " + "-2 " * 63 + "-1\n" for i in range(2)),
                encoding="utf-8",
            )
            result = subprocess.run(
                [str(binary), str(train)],
                input="0 " + " ".join(f"{i} 0" for i in range(1, 64)) + " 64 -1\n",
                text=True,
                check=True,
                capture_output=True,
            )
            response = parse(result.stdout)
            self.assertEqual(
                (response.labels, response.path, response.full), (64, 1 << 63, 8)
            )
            oversized = subprocess.run(
                [str(binary), str(train)],
                input="0 " + " ".join(f"{i} 0" for i in range(1, 66)) + "\n",
                text=True,
                check=False,
                capture_output=True,
                cwd=binary.parent,
            )
            self.assertNotEqual(oversized.returncode, 0)

    def test_joint_origin(self) -> None:
        """Two matches of one spelling in one row do not imply one joint use."""
        root = Matrix.top([(1, [-1, 1, -1, 1, -2]), (2, [-1, 2, -2]), (3, [-1, 2, -2])])
        a = (-1, -1)
        b = (1, -2)
        # Change just one neighbor below to break joint support.
        self.assertEqual(root[(a, b)].masses(), {1, 2})
        separate = Matrix.top(
            [(1, [-1, 1, -3, 1, -2]), (2, [-1, 2, -2]), (3, [-1, 2, -2])]
        )
        r = separate.answer(0, [a, b])
        self.assertEqual(separate[(a, b)].masses(), {2})
        self.assertEqual((r.pooled, r.path, r.full, r.docs), (2, 3, 2, 2))
        self.assertNotEqual(separate[(a, a)].evidence, separate[(b, b)].evidence)
        self.assertEqual(len(separate[(a, a)].evidence), len(separate[(b, b)].evidence))

    def test_alias(self) -> None:
        """A globally shortest path may depend on an unavailable label."""
        m = Matrix.top(
            [
                (0, [1, -1, -2, -3]),
                (1, [1, -1, -2, -3]),
                (2, [2, -1, -4, -4]),
                (3, [2, -4, -2, -4]),
            ]
        )
        a, b, c = (1, -1), (2, -2), (3, -3)
        e = m[(a, b)].evidence
        self.assertEqual(m.states([a, b, c])[e], (2,))
        self.assertEqual(m.states([a, b])[e], (0, 1))
        self.assertEqual(m[(a, b)].evidence, m[(c, c)].evidence)
        self.assertNotEqual(m[(a, b)].evidence, m[(a, a)].evidence)
        self.assertEqual(m[(a, b)][(c, c)], m[(c, c)][(b, a)])

    def test_restrict(self) -> None:
        """Select legal paths before sharing their destinations."""
        m = Matrix.top([(0, [1, 2, 1]), (1, [1, 3, 1]), (0, [1, 1])])
        labels = [(d, w) for d in (-1, 1, -2, 2) for w in (1, 2)]
        all_paths = {
            p: m.descend(p).evidence
            for k in range(1, len(labels) + 1)
            for p in combinations(labels, k)
        }
        for width in range(len(labels) + 1):
            for subset in combinations(labels, width):
                legal = {e for p, e in all_paths.items() if e and set(p) <= set(subset)}
                self.assertEqual(set(m.states(list(subset))), legal)

    def test_any_depth(self) -> None:
        """Witness a strict split after the 65th cell without full enumeration."""
        matrix, labels = ladder(66)
        cell = matrix
        for i in range(0, len(labels), 2):
            self.assertEqual(cell.masses(), {1, 2})
            cell = cell[(labels[i], labels[i + 1])]
        self.assertEqual(cell.masses(), {1})
        self.assertEqual(cell.documents(cell.evidence), 2)
        for i in range(len(labels)):
            self.assertEqual(
                matrix.descend(labels[:i] + labels[i + 1 :]).masses(), {1, 2}
            )
        small, q = ladder(4)
        self.assertEqual(len(small.states(q)), 255)
        self.assertEqual(small.answer(0, q).decisive, {1: 8})

    def test_visibility(self) -> None:
        """Withhold later words and the target entirely in prefix questions."""
        words = {"a": 1, "b": 2, "c": 3}
        before = clues(["A", "b", "c"], 1, words, "prefix")
        self.assertEqual(before, [(-1, 1)])
        self.assertEqual(before, clues(["a", "x", "x", "b", "c"], 1, words, "prefix"))
        self.assertEqual(before, clues(["a"], 1, words, "prefix"))
        self.assertEqual(clues(["a", "b", "c"], 1, words, "both"), [(-1, 1), (1, 3)])
        self.assertEqual(clues(["a", "x", "c"], 1, words, "both"), [(-1, 1), (1, 3)])

    def test_score(self) -> None:
        """Count paired gains and reversals once, balancing signs per document."""
        root, q = ladder(2)
        r = root.answer(0, q)
        self.assertEqual((r.one, r.two, r.full), (0, 1, 1))
        r.near = 2
        examples = [Case(r, "a", 1), Case(r, "a", 2), Case(r, "b", 2), Case(r, "c", 1)]
        self.assertEqual(
            paired(examples, "full", "one"), [4, 4, 2, 2, 4, 2, 2, 1, 1, 1]
        )
