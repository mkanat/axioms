"""Check exact and folded lookup against short enumerated paragraphs."""

# ruff: file-ignore[pytest-unittest-assertion,pytest-unittest-raises-assertion]  # Standard library tests.

from __future__ import annotations

import shutil
import tempfile
import unittest
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.completion.index import build
from ai.training.initials.inventory import project
from ai.training.initials.novel import Location
from ai.training.initials.provenance import audit, issued, score, tally
from ai.training.initials.scan import Example
from ai.training.initials.score import Row
from ai.training.initials.write import Choice

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.initials.collect import Words

ROWS = (
    "A A A A A ( AA )",
    "Aß Bank ( AB )",
    "Aß Bank ( ab )",
    "Aß BANK ( AB )",
    "Aß",
    "Bank ( AB )",
    "Alpha Aß Bank ( AB )",
    "",
    "Road End ( RE )",
    "Road Ended ( REF )",
    "prefixRoad End ( RE )",
)


def raw(source: tuple[str, ...]) -> Iterator[Example]:
    """Provide all opening marks, including misspellings and interrupted names."""
    for n, text in enumerate(source):
        row = tuple(text.split())
        for j, word in enumerate(row):
            if word == "(":
                yield Example(n, j, row[:j], row[j + 1 :])


def brute(q: Words, *, fold: bool) -> tally.Hit:
    """Examine each offset directly without any lookup tables."""
    witness = []
    sought = tally.folded(q) if fold else q
    for i, text in enumerate(ROWS):
        words = tuple(text.split())
        observed = tally.folded(words) if fold else words
        witness.extend(
            (i, j) for j in range(len(words)) if observed[j : j + len(q)] == sought
        )
    if not witness:
        return tally.EMPTY
    row, col = (-1, -1) if fold and len(q) == 1 else witness[0]
    return tally.Hit(len(witness), row, col)


def run(base: Path, terms: list[Words]) -> tuple[tally.Results, Path]:
    """Put a part boundary in the middle of a possible Collection."""
    source = base / "corpus"
    source.write_text("\n".join(ROWS) + "\n", encoding="utf-8")
    parts = []
    for start, stop in ((0, 5), (5, len(ROWS))):
        path = base / f"rows-{start}"
        path.write_text("\n".join(ROWS[start:stop]) + "\n", encoding="utf-8")
        directory = base / f"index-{start}"
        build(path, directory)
        parts.append((directory, start))
    hits, freq = tally.search(parts, terms)
    tally.prepare(terms, hits, freq, base / "trial")
    return hits, source


def queries() -> list[Words]:
    """Include case variants, overlaps, interior triples and absent words."""
    terms = {
        q
        for example in raw(ROWS)
        if (label := tally.label(example))
        for q in label.queries()
    }
    terms.update(
        {
            ("A", "A", "A", "A"),
            ("A", "A", "A", "A", "A"),
            ("Ass", "BANK"),
            ("A", "Aß"),
            ("Aß", "Aß"),
            ("XX",),
            ("missing", "Bank"),
        }
    )
    return sorted(terms)


class Locations(unittest.TestCase):
    """Keep row boundaries, folding, exact case and overlap independent."""

    def test_index(self) -> None:
        """Count all witnesses across both parts, retaining the first global position."""
        with tempfile.TemporaryDirectory() as tmp:
            terms = queries()
            results, _ = run(Path(tmp), terms)
            for q in terms:
                self.assertEqual(results[tally.folded(q)], brute(q, fold=True))
            self.assertEqual(results[("a",) * 4].n, 2)
            self.assertEqual(results[("ass", "bank")].n, 4)

    @unittest.skipUnless(shutil.which("g++"), "requires a C++20 compiler")
    def test_literal(self) -> None:
        """Verify overlapping and Unicode anchors against the unmodified paragraphs."""
        with tempfile.TemporaryDirectory() as tmp:
            terms = queries()
            dest = Path(tmp) / "trial"
            _, source = run(Path(tmp), terms)
            tally.exact(dest.with_suffix(".keys"), source, dest.with_suffix(".exact"))
            results = audit.read(dest, terms)
            for q in terms:
                self.assertEqual(results[q].exact, brute(q, fold=False))
            audit.recount(results, raw(ROWS))
            with self.assertRaises(ValueError):
                audit.recount(results, raw(ROWS[1:]))

    def test_partitions(self) -> None:
        """Detect impossible counts and retain each stage where evidence can end."""
        cases = {
            (0, 0, 0): "missing_L",
            (5, 0, 0): "missing_open",
            (6, 3, 0): "missing_whole",
            (7, 3, 2): "witnessed",
        }
        for x, y in cases.items():
            self.assertEqual(score.first_absence(*x), y)
        with self.assertRaises(ValueError):
            score.first_absence(2, 1, 2)


class Choices(unittest.TestCase):
    """Distinguish the author's inferred positions from those used by the writer."""

    def test_short(self) -> None:
        """The two-letter category includes unmatched short forms."""
        self.assertIsNone(tally.label(Example(0, 0, (), ("A", ")"))))
        self.assertIsNone(tally.label(Example(0, 0, (), ("AX", "."))))
        observed = tally.label(Example(0, 0, (), ("AX", ")")))
        self.assertEqual(observed, tally.Label("AX", ()))

    def test_different_spans(self) -> None:
        """Two distinct passages through the earlier positions can spell the same Mass."""
        near = Example(0, 3, ("At", "Alpha", "Beta"), ("AB", ")"))
        elsewhere = near._replace(later=("in", "a", "hurry"))
        location = Location("one", 0, 3, ())
        out = {"pair.#use": "1", "z.#use": "0", "pair.revised": "AB )", "revised": "AB"}
        masks = {project(near.prior, set()).revised: Choice(20, 7, "101")}
        actual = tally.label(near)
        proposed = tally.projected(Row(near, location, out), masks, set())
        self.assertEqual(actual, tally.Label("AB", ("Alpha", "Beta")))
        self.assertEqual(proposed, tally.Label("AB", near.prior))
        self.assertEqual(
            proposed, tally.projected(Row(elsewhere, location, out), masks, set())
        )
        bad = {**out, "pair.revised": "AA )"}
        with self.assertRaises(ValueError):
            tally.projected(Row(near, location, bad), masks, set())

    def test_joint(self) -> None:
        """Novelty of the writer's two parts can be checked without an answer."""
        guess = tally.Label("AB", ("Alpha", "Beta"))
        nothing = audit.Counts(tally.EMPTY, tally.EMPTY)
        table = dict.fromkeys(guess.queries(), nothing)
        self.assertIn("joint", list(issued.groups(guess, table)))
        table[("AB",)] = audit.Counts(tally.EMPTY, tally.Hit(7, -1, -1))
        self.assertNotIn("joint", list(issued.groups(guess, table)))
        self.assertIn("exact_joint", list(issued.groups(guess, table)))
