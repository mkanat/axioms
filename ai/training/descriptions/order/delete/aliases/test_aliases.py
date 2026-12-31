# ruff: file-ignore[pytest-unittest-assertion,pytest-unittest-raises-assertion]
"""Check alias preservation and both frozen writers on a tiny invented corpus."""

from __future__ import annotations

import unittest
from csv import DictReader
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.descriptions.order.delete.aliases.score import measure
from ai.training.descriptions.order.delete.aliases.write import (
    NAMES,
    masked,
    prepare,
    restore,
    write,
)
from ai.training.descriptions.order.delete.audit import Independent
from ai.training.descriptions.order.delete.prepare import project
from ai.training.descriptions.order.delete.write import compile_proposer, propose, read
from ai.training.descriptions.order.prepare import observed
from ai.training.descriptions.order.prepare import prepare as ordinary_questions
from ai.training.descriptions.order.write import compile_writer
from ai.training.descriptions.order.write import write as ordinary_orders


class Masks(unittest.TestCase):
    """Only exact supplied Masses can retain their names in the paragraph."""

    def test_names(self) -> None:
        """Keep positions, repetitions, punctuation and the full supplied multiset."""
        line = "a b b z\tb d c d . a\n"
        forward, one = masked(line, reverse=False)
        backward, two = masked(line, reverse=True)
        self.assertEqual(forward, "a b b z\tb §000002 §000001 §000002 §000000 a\n")
        self.assertEqual(backward, "a b b z\tb §000000 §000001 §000000 §000002 a\n")
        self.assertEqual(one["§000002"], two["§000000"])
        self.assertEqual(one["§000001"], "c")
        self.assertEqual(masked("x\tx x", reverse=True), ("x\tx x\n", {}))

    def test_collision(self) -> None:
        """Reject pre-existing names even if used for a supplied word."""
        with self.assertRaises(ValueError):
            masked("§000122\ta b\n", reverse=False)
        with self.assertRaises(ValueError):
            masked("a\ta §000000\n", reverse=False)

    def test_full(self) -> None:
        """Check spelling decisions independently before restoring the chosen words."""
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            ordinary = root / "delete"
            ordinary.mkdir()
            folder = ordinary / "aliases"
            examples = [
                ("a b a t", "b a"),
                ("a c a t", "c a"),
                ("b t a", "a t b"),
                ("a d t", "d t a"),
            ]
            teacher = root / "teach"
            teacher.write_text(
                "".join(
                    observed(i, *p).line(hidden=False) for i, p in enumerate(examples)
                ),
                encoding="utf-8",
            )
            rows = [
                (f"x {a} t {b} x", f"{a} {b} x") for a, b in product("abcd", repeat=2)
            ]
            for j, suffix in enumerate(("first", "clean")):
                (root / f"dev.{suffix}.txt").write_text(
                    "".join(p[j] + "\n" for p in rows), encoding="utf-8"
                )
            project("dev", ordinary, root)
            reference = ordinary / "dev.gold"
            reference.rename(root / "sealed")
            prepare(ordinary, folder)
            write(ordinary, folder, root)
            with self.assertRaises(ValueError):
                restore(ordinary, folder / "ascending", reverse=True)
            propose("dev", ordinary, [teacher], compile_proposer(root))
            ordinary_questions(
                root, "dev", (observed(i, *p) for i, p in enumerate(rows))
            )
            ordinary_orders("dev", root, compile_writer(root))
            (root / "sealed").rename(reference)
            for setting in NAMES:
                site = folder / setting
                items = list(read("dev", site))
                auditor = Independent(items)
                auditor.scan([teacher])
                for item in items:
                    auditor.check(item)
                measure(site, ordinary, root, reverse=setting == "descending")
                self.assertFalse(any(folder.rglob("dev.gold")))
                with (site / "dev.score.tsv").open(encoding="utf-8") as lines:
                    full = {
                        row["method"]: row
                        for row in DictReader(lines, delimiter="\t")
                        if row["group"] == "all"
                    }
                self.assertEqual(int(full["generic"]["questions"]), len(rows))
                self.assertGreater(int(full["generic"]["aliases"]), 0)
                self.assertEqual(int(full["literal"]["changed"]), 0)
