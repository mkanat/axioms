"""Cross-check order, virtual node tables and all scores against eager closure."""
# ruff: file-ignore[pytest-unittest-assertion]

from __future__ import annotations

import subprocess
import unittest
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from ai.training.allpairs.collections.run import Index, summarize
from ai.training.completion.index import build

from .run import Lookup, integers

if TYPE_CHECKING:
    from ai.training.allpairs.collections.run import Span


class ReplicationTest(unittest.TestCase):
    """Include row edges, overlaps, repeated rows, and an excluded tail."""

    def test_equivalence(self) -> None:
        """Check each queried cut, count and the original comparator."""
        with TemporaryDirectory() as work:
            directory = Path(work)
            source = directory / "rows"
            rows: list[Span] = [
                *product("ab", repeat=7),
                tuple("xabcx"),
                tuple("yabcy"),
                tuple("aaaaaaa"),
                tuple("b"),
            ]
            source.write_text(
                "".join(" ".join(row) + "\n" for row in rows) + "abc y a b c y\n",
                encoding="utf8",
            )
            build(source, directory)
            binary = directory / "order"
            subprocess.run(
                [
                    "g++",
                    "-std=c++20",
                    str(Path(__file__).with_name("order.cpp")),
                    "-o",
                    str(binary),
                ],
                check=True,
            )
            prefix_end = integers(directory / "starts")[-2]
            order = directory / "positions2"
            subprocess.run(
                [str(binary), str(directory), str(prefix_end), str(order)], check=True
            )
            eager = Index(rows)
            other = Lookup(directory, order)
            for span in [
                *eager.nodes,
                tuple("aaaaaaa"),
                tuple("abc"),
                ("abc",),
                ("unknown",),
            ]:
                self.assertEqual(eager.count(span), other.count(span))
                expected = eager.nodes.get(span)
                found = other.nodes.get(span)
                self.assertEqual(expected and expected[2:], found and found[2:])
                if expected:
                    self.assertCountEqual(
                        eager.occurrences(span), other.occurrences(span)
                    )
            for hard in (False, True):
                self.assertEqual(
                    summarize(eager, rows, hard=hard), summarize(other, rows, hard=hard)
                )
