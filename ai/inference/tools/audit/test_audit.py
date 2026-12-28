"""Check training consistency, exact proofs, scores, and split behavior."""

# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]  # Keep the tests usable with standard library unittest.
from __future__ import annotations

import json
import sys
import unittest
from io import StringIO
from itertools import permutations
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from ai.inference.tools.audit.audit import Index, Row, audit, main, read_csv, split


class AuditTests(unittest.TestCase):
    """Regression checks for the library and CLI."""

    def test_proofs(self) -> None:
        """A chain through different anchors can include a tie in reverse."""
        train = [
            Row("B", "A", "D", "left"),
            Row("D", "C", "B", "equal"),
            Row("C", "D", "A", "left"),
        ]
        row = Row("A", "C", "B", "right")
        self.assertEqual(Index(train).infer(row), ("right", [1, 2, 3]))
        self.assertEqual(Index(train, local=True).infer(row), (None, []))
        tied = [Row(r.anchor, r.left, r.right, "equal") for r in train]
        self.assertEqual(Index(tied).infer(row), ("equal", [3, 2, 1]))

    def test_cycles(self) -> None:
        """Reject strict cycles, including a strict answer within a tie class."""
        strict = Row("A", "B", "C", "left")
        for bad in (
            [strict, Row("A", "B", "C", "equal")],
            [strict, Row("A", "C", "D", "equal"), Row("A", "D", "B", "left")],
        ):
            for order in permutations(bad):
                with self.assertRaisesRegex(
                    ValueError, "inconsistent training records"
                ):
                    Index(order)

    def test_report(self) -> None:
        """Proofs cite training records alone. Missing predictions are unscored."""
        stream = StringIO()
        report = audit(
            [Row("A", "B", "C", "left"), Row("A", "C", "D", "left")],
            [
                Row("A", "C", "B", "right"),
                Row("A", "B", "D", "left", "left"),
                Row("A", "B", "D", "equal", "right"),
                Row("A", "D", "E", "left"),
                Row("A", "B", "E", "right", "left"),
            ],
            proofs=stream,
        )
        self.assertEqual(
            report["overall"],
            {"count": 5, "scored": 3, "correct": 1, "accuracy": 1 / 3},
        )
        self.assertEqual(report["direct"]["count"], 1)
        self.assertIsNone(report["direct"]["accuracy"])
        self.assertEqual(report["unresolved"]["count"], 2)
        self.assertEqual(report["deducible"]["accuracy"], 1)
        self.assertEqual(report["contradictory"]["accuracy"], 0)
        self.assertEqual(
            [
                json.loads(line)["train_records"]
                for line in stream.getvalue().splitlines()
            ],
            [[1], [1, 2], [1, 2], [], []],
        )

    def test_split(self) -> None:
        """Cold-start includes mixed rows, disjoint excludes them."""
        a, b, c = (
            Row("A", "B", "C", "left"),
            Row("C", "D", "E", "equal"),
            Row("D", "E", "F", "right"),
        )
        self.assertEqual(split([a, b, c], set("DEF")), ([a], [b, c], 0))
        self.assertEqual(split([a, b, c], set("DEF"), disjoint=True), ([a], [c], 1))
        with self.assertRaisesRegex(ValueError, "unknown"):
            split([a, b, c], {"X"})

    def test_files(self) -> None:
        """Check CSV validation and round trips through both commands."""
        with TemporaryDirectory() as tmp:
            source, train, test = (
                Path(tmp) / f"{name}.csv" for name in ("source", "train", "test")
            )
            header = "anchor,left,right,answer\n"
            for invalid in (
                "A,A,B,left",
                "A,B,C,no",
                "A,B,C,right,extra",
                "A,B,,equal",
            ):
                source.write_text(header + invalid, encoding="utf-8")
                with self.assertRaisesRegex(ValueError, "record 1"):
                    read_csv(source)
            source.write_text(header + "A,B,C,left\nC,D,E,equal\n", encoding="utf-8")
            with (
                patch.object(
                    sys,
                    "argv",
                    [
                        "audit",
                        "split",
                        str(source),
                        str(train),
                        str(test),
                        "--holdout",
                        "E",
                    ],
                ),
                patch("sys.stdout", new_callable=StringIO),
            ):
                main()
            self.assertEqual(train.read_text(encoding="utf-8"), header + "A,B,C,left\n")
            with (
                patch.object(sys, "argv", ["audit", "check", str(train), str(test)]),
                patch("sys.stdout", new_callable=StringIO) as out,
            ):
                main()
            self.assertEqual(json.loads(out.getvalue())["unresolved"]["count"], 1)
