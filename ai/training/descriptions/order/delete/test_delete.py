# ruff: file-ignore[pytest-unittest-assertion,suspicious-non-cryptographic-random-usage]
"""Test unmarked removals, membership, distance transfer and exact ordering."""

from __future__ import annotations

import unittest
from itertools import permutations, product
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory
from typing import ClassVar, override

from ai.training.descriptions.order.delete.audit import Independent
from ai.training.descriptions.order.delete.prepare import project, prompt
from ai.training.descriptions.order.delete.score import score
from ai.training.descriptions.order.delete.write import (
    compile_proposer,
    complete,
    propose,
    read,
)
from ai.training.descriptions.order.prepare import observed, prepare
from ai.training.descriptions.order.write import compile_writer, write


class Omission(unittest.TestCase):
    """A multiset alone should suffice to reconstruct identical challenges."""

    def test_form(self) -> None:
        """Keep all permutations of a multiset identical for the same draw."""
        choices = {prompt(row, Random(4)) for row in permutations("abac")}
        self.assertEqual(len(choices), 1)
        known, omitted = choices.pop()
        self.assertEqual(sorted((*known, omitted)), list("aabc"))

    def test_distinct(self) -> None:
        """Draw over spellings, so adding repeated copies cannot alter the draw."""
        for seed in range(100):
            a = prompt(tuple("abbccc"), Random(seed))
            b = prompt(tuple("abc"), Random(seed))
            self.assertEqual(a[1], b[1])
            self.assertEqual(len(a[0]), 5)


class Writer(unittest.TestCase):
    """Run compiled decisions with invented sources and no access to reference rows."""

    proposer: ClassVar[Path]
    ordering: ClassVar[Path]

    @classmethod
    @override
    def setUpClass(cls) -> None:
        """Compile both independent stages."""
        tmp = Path(cls.enterClassContext(TemporaryDirectory()))
        cls.proposer = compile_proposer(tmp)
        cls.ordering = compile_writer(tmp)

    @staticmethod
    def training(folder: Path, pairs: list[tuple[str, str]]) -> list[Path]:
        """Construct a short teaching stream."""
        table = folder / "teach"
        table.write_text(
            "".join(observed(i, *p).line(hidden=False) for i, p in enumerate(pairs)),
            encoding="utf-8",
        )
        return [table]

    def test_transfer(self) -> None:
        """Turn two shared distances into a new word and check the unknown-bag fallback."""
        with TemporaryDirectory() as name:
            folder = Path(name)
            sources = self.training(
                folder, [("a after bush", "bush a"), ("a after fern", "fern a")]
            )
            (folder / "dev.asks").write_text(
                "a\tseed a after stone\na c\tseed a after stone\na\tstone a after stone\n",
                encoding="utf-8",
            )
            propose("dev", folder, sources, self.proposer)
            first, second, third = read("dev", folder)
            self.assertEqual(first.choices["position"].word, "stone")
            self.assertEqual(first.choices["literal"].word, "bush")
            self.assertEqual(first.choices["presence"].ties, 2)
            self.assertEqual(first.choices["mirror"].word, "bush")
            self.assertEqual(first.choices["exchange"].word, "stone")
            self.assertFalse(second.choices["position"].word)
            self.assertEqual(second.choices["combined"].word, "stone")
            self.assertEqual(third.choices["free"].word, "stone")
            self.assertEqual(third.choices["position"].word, "bush")
            check = Independent([first, second, third])
            check.scan(sources)
            for item in (first, second, third):
                check.check(item)

    def test_all(self) -> None:
        """Recount repeated Masses, every direction control and the two-stage answer."""
        with TemporaryDirectory() as name:
            folder = Path(name)
            stage = folder / "delete"
            stage.mkdir()
            paragraphs = (
                "a x a",
                "a b c",
                "c x b",
                "a c b a",
                "b c x",
                "d c a b d",
                "b",
            )
            teaching: list[tuple[str, str]] = [
                (paragraphs[i % len(paragraphs)], " ".join(row))
                for k in (2, 3, 4)
                for i, row in enumerate(product("abcu", repeat=k))
            ]
            sources = self.training(folder, teaching)
            pairs = [
                (paragraphs[i % len(paragraphs)], " ".join(order))
                for i, order in enumerate(product("abcd", repeat=3))
            ]
            for j, key in enumerate(("first", "clean")):
                (folder / f"dev.{key}.txt").write_text(
                    "".join(t[j] + "\n" for t in pairs), encoding="utf-8"
                )
            self.assertEqual(project("dev", stage, folder), 60)
            gold = stage / "dev.gold"
            hidden = gold.read_bytes()
            gold.unlink()
            propose("dev", stage, sources, self.proposer)
            complete("dev", stage, sources, self.ordering)
            gold.write_bytes(hidden)
            items = list(read("dev", stage))
            control = Independent(items)
            control.scan(sources)
            for item in items:
                control.check(item)
            prepare(folder, "dev", (observed(i, *p) for i, p in enumerate(pairs)))
            write("dev", folder, self.ordering)
            score("dev", stage, folder)
            self.assertIn(
                "repeated\tposition\t",
                (stage / "dev.score.tsv").read_text(encoding="utf-8"),
            )
