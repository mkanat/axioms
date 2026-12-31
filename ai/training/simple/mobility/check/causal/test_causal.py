# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]
"""Test the deletion procedure on complete synthetic training runs."""

from __future__ import annotations

import io
import sqlite3
import tempfile
import unittest
from contextlib import closing, redirect_stdout
from pathlib import Path

from ai.training.simple.mobility.check.causal.forward import (
    Reading,
    check_origins,
    read,
)
from ai.training.simple.mobility.check.causal.paths import (
    Lesson,
    collect,
    reaches,
    targets,
)
from ai.training.simple.mobility.check.causal.revoke import Case, Change, remaining
from ai.training.simple.mobility.check.causal.study import analyze, describe, verify
from ai.training.simple.mobility.check.replay import run, teachers
from ai.training.simple.mobility.check.test_replay import chain

GOAL = Lesson(("project", "plan"), 7)
PORT = ("port", "harbor")
CITY = ("port city", "harbor town")
MIDDLE = ("major", "large")


def alternatives() -> list[tuple[str, str]]:
    """Put two usable teacher widths on each of two intermediate rows."""
    return [
        ("a port in", "a harbor in"),
        ("the major port city today", "the large harbor town today"),
        ("a major project at", "a large plan at"),
        ("my port on", "my harbor on"),
        ("our major port city now", "our large harbor town now"),
        ("our major project at", "our large plan at"),
        ("a port city in", "a harbor town in"),
        ("", ""),
        ("my major project at", "my large plan at"),
        ("my port city on", "my harbor town on"),
        ("", ""),
        ("our major project in", "our large plan in"),
    ]


class CausalTest(unittest.TestCase):
    """Protect the distinction between an alternative pair and another page."""

    def test_words(self) -> None:
        """On a single path, each pair matters while every source page is redundant."""
        with closing(sqlite3.connect(":memory:")) as db:
            run(db, chain)
            self.assertEqual(targets(db), [GOAL])
            graph = collect(db, [GOAL], chain)
            case = Case.trace(graph, GOAL)
            self.assertEqual(case.seeds, {PORT})
            self.assertEqual(case.intermediate, {MIDDLE})
            self.assertEqual(case.final, {2, 5, 8})
            self.assertEqual(case.sources, {0, 1, 3, 4, 6, 7})
            results = verify(graph, case, read(chain, set(range(9))))
            self.assertEqual(len(results), 13)
            for k, r in results.items():
                if k.banned:
                    self.assertEqual(r, ())
                else:
                    self.assertEqual(len(r), 2 if k.page in case.final else 3)

    def test_overlapping_routes(self) -> None:
        """Deleting a single page can erase what no single seed can erase."""
        with closing(sqlite3.connect(":memory:")) as db:
            run(db, alternatives)
            graph = collect(db, [GOAL], alternatives)
            case = Case.trace(graph, GOAL)
            self.assertEqual(case.seeds, {PORT, CITY})
            self.assertEqual(case.intermediate, {MIDDLE})
            text = read(alternatives, set(case.sources | case.final))
            check_origins(graph, text, teachers(db, 2))
            results = verify(graph, case, text)
            for t in case.seeds:
                self.assertEqual(results[Change(frozenset({t}))], results[Change()])
            self.assertEqual(results[Change(case.seeds)], ())
            self.assertEqual(results[Change(page=1)], ())
            self.assertEqual(results[Change(page=4)], ())
            self.assertEqual(describe(case, results)[6:10], (2, 2, 1, 1))

    def test_omitted_route(self) -> None:
        """Find an alternative omitted from the backward trace even if both suffice."""
        with closing(sqlite3.connect(":memory:")) as db:
            run(db, alternatives)
            graph = collect(db, [GOAL], alternatives)
            node = Lesson(MIDDLE, 3)
            first, second = graph[node]
            self.assertEqual(len(first.via), 2)
            graph[node] = (first._replace(via=first.via[:1]), second)
            text = read(alternatives, set(range(12)))
            with self.assertRaisesRegex(ValueError, "Different routes"):
                check_origins(graph, text, teachers(db, 2))

    def test_context_loss(self) -> None:
        """An unchanged count threshold can hide a failure of context diversity."""
        rows = alternatives()
        rows[5] = rows[8] = rows[2]
        with closing(sqlite3.connect(":memory:")) as db:
            run(db, lambda: rows)
            graph = collect(db, [GOAL], lambda: rows)
            case = Case.trace(graph, GOAL)
            r = remaining(graph, case, Change(page=11))
            self.assertEqual(len(r), 3)
            self.assertFalse(reaches(r, 3))
            with tempfile.TemporaryDirectory() as folder:
                out = Path(folder)
                with redirect_stdout(io.StringIO()):
                    analyze(db, out, lambda: rows)
                counts = (out / "counts.tsv").read_text(encoding="utf-8")
                self.assertIn("final\tlost_by_diversity\t1\t1", counts)

    def test_literal_intermediate(self) -> None:
        """Retain direct support alongside a second-round placement."""
        rows = alternatives()
        rows[1] = ("the major town", "the large town")
        with closing(sqlite3.connect(":memory:")) as db:
            run(db, lambda: rows)
            graph = collect(db, [GOAL], lambda: rows)
            self.assertEqual([s.place.stage for s in graph[Lesson(MIDDLE, 3)]], [1, 2])
            case = Case.trace(graph, GOAL)
            text = read(lambda: rows, set(range(len(rows))))
            self.assertEqual(remaining(graph, case, Change(page=1)), ())
            self.assertEqual(
                Reading(text, case.sources | case.final).placements(
                    GOAL.pair, Change(page=1)
                ),
                (),
            )

    def test_shifted_classes(self) -> None:
        """Moving every row together preserves its relationship to every teacher."""
        for offset in (1, 2):
            with self.subTest(offset=offset):
                self.shift(offset)

    def shift(self, offset: int) -> None:
        """Move the evidence intact, preserving the original blank rows."""
        rows = [("", "")] * offset + alternatives()
        with closing(sqlite3.connect(":memory:")) as db:
            run(db, lambda: rows)
            graph = collect(db, [GOAL], lambda: rows)
            case = Case.trace(graph, GOAL)
            self.assertEqual(case.final, {p + offset for p in (2, 5, 8, 11)})
            text = read(lambda: rows, set(range(len(rows))))
            check_origins(graph, text, teachers(db, 2))
            results = verify(graph, case, text)
            self.assertEqual(results[Change(page=1 + offset)], ())
            self.assertEqual(describe(case, results)[6:10], (2, 2, 1, 1))

    def test_missing_text(self) -> None:
        """Fail on an incomplete source even when the row number is large."""
        with self.assertRaisesRegex(ValueError, "supporting text"):
            read(chain, {8, 200})
