"""Check the complete construction and the two independent reuse tests on tiny rows."""

# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]  # Standard library tests.

from __future__ import annotations

import contextlib
import io
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING
from unittest.mock import patch

from ai.training.beyond.run import Writer
from ai.training.completion.evaluate import key
from ai.training.completion.index import Index, build
from ai.training.insertion.audit import check, edit
from ai.training.insertion.bases import Scorer, candidates, cues
from ai.training.insertion.blind import panels, question, reverse, status
from ai.training.insertion.novel import close_copy, original
from ai.training.insertion.repetition import shared
from ai.training.insertion.report import Readers
from ai.training.insertion.run import Trace, generate
from ai.training.insertion.study import shift

if TYPE_CHECKING:
    from ai.training.insertion.bases import Words

PROMPT = "when i found my key i knew it was time to"
FIXTURE = (
    "it was time to lock up for the night .",
    "a key with which to lock .",
    "this key can be used to lock .",
    "for the rest of that night .",
    "near the rest of that bank today .",
    "near the bank today .",
    "along the rest of that road now .",
    "along the road now .",
    ". , and ! ?",
    *("key .",) * 31,
)


def writer(directory: Path, rows: tuple[str, ...]) -> Writer:
    """Treat each row of a temporary training file as a separate book."""
    source = directory / "train.txt"
    source.write_text("\n".join(rows) + "\n", encoding="utf-8")
    with contextlib.redirect_stdout(io.StringIO()):
        build(source, directory / "index")
    table = Index(directory / "index")
    return Writer(table, list(table.starts[:-1]))


class Construction(unittest.TestCase):
    """Require a joint cue and additional independent intervals."""

    def test_write(self) -> None:
        """Start with just an opening, then trace the new ending to the rows."""
        with TemporaryDirectory() as path:
            w = writer(Path(path), FIXTURE)
            result, counts = generate(w, PROMPT)
            self.assertEqual(counts["positioned"], 1)
            self.assertEqual(result["base"].ending, "lock up for the night .")
            inside = result["inside"]
            self.assertEqual(inside.ending, "lock up for the rest of that night .")
            self.assertEqual(inside.support, 2)
            p = tuple(w.table.encode(PROMPT.split()))
            self.assertEqual(check(w, p, p, inside, "inside")["longest"], 6)
            with self.assertRaisesRegex(ValueError, "joint insertion"):
                check(w, p, p, inside._replace(donor=inside.donor + 1), "inside")

    def test_direction(self) -> None:
        """A second nearby use cannot count if the final prompt Mass is missing."""
        rows = (*FIXTURE[:2], "this key will lock .", *FIXTURE[3:])
        with TemporaryDirectory() as path:
            w = writer(Path(path), rows)
            p = tuple(w.table.encode(PROMPT.split()))
            scorer = Scorer(w, p, candidates(w, p, set()), {})
            x = cues(w.table, p)
            evidence = scorer.evidence(x)
            self.assertFalse(scorer.ordered(x, evidence, positioned=True))
            self.assertTrue(scorer.ordered(x, evidence, positioned=False))

    def test_stops(self) -> None:
        """A terminal mark must stop a search even inside the same paragraph."""
        rows = (*FIXTURE[:2], "this key . go to lock .", *FIXTURE[3:])
        with TemporaryDirectory() as path:
            w = writer(Path(path), rows)
            self.assertFalse(generate(w, PROMPT)[0])

    def test_no_other_gap(self) -> None:
        """A literal insertion is insufficient without two other removable uses."""
        with TemporaryDirectory() as path:
            w = writer(Path(path), (*FIXTURE[:7], *FIXTURE[8:]))
            result, counts = generate(w, PROMPT)
            self.assertEqual(counts["positioned"], 1)
            self.assertFalse(result)

    def test_repeat_screen(self) -> None:
        """Check a repeated passage at a row boundary from an interior position."""
        line = " ".join(["one"] * 24)
        with TemporaryDirectory() as path:
            w = writer(Path(path), (line, line, line[4:], ". , and ! ?"))
            a, b, c = w.starts[:3]
            self.assertTrue(shared(w.table, a + 10, b + 10))
            self.assertFalse(shared(w.table, a + 10, c + 10))


class Novelty(unittest.TestCase):
    """Cover substitutions, both edit directions, and boundaries."""

    def test_edits(self) -> None:
        """Allow either end of the query and holes in the middle to be changed."""
        rows = ("a b c d e f g h .", "z , and ! ?")
        with TemporaryDirectory() as path:
            t = writer(Path(path), rows).table
            base = tuple(t.encode(rows[0].split()[:-1]))
            extra = (t.ids["z"],)
            variants: list[Words] = [base]
            for i in range(len(base) + 1):
                variants.append(base[:i] + extra + base[i:])
                if i < len(base):
                    variants.extend(
                        (base[:i] + extra + base[i + 1 :], base[:i] + base[i + 1 :])
                    )
            for words in variants:
                self.assertTrue(close_copy(t, words), words)
                self.assertTrue(edit(t, words), words)
            many = tuple(t.encode(["a", "z", "c", "d", "e", "z", "g", "h"]))
            self.assertTrue(original(t, many))
            self.assertFalse(edit(t, many))

    def test_no_crossing(self) -> None:
        """A row separator cannot be the deleted or substituted token."""
        rows = ("a b c d", "e f g h", "z , and . ! ?")
        with TemporaryDirectory() as path:
            t = writer(Path(path), rows).table
            for line in ("a b c d e f g h", "a b c d z e f g h"):
                words = tuple(t.encode(line.split()))
                self.assertFalse(close_copy(t, words))
                self.assertFalse(edit(t, words))


class Reading(unittest.TestCase):
    """Exercise assignment, literal exclusion and displacement of origins."""

    def test_assignment(self) -> None:
        """Require complementary presentation and no matching by a literal repeat."""
        self.assertEqual(question("a", "b", "z"), question("b", "a", "z"))
        self.assertNotEqual(reverse("match", "a", "id"), reverse("match", "b", "id"))
        x = ("a car", {"inside": Trace("another car .", 2)})
        y = ("a bus", {"inside": Trace("by noon .", 3)})
        self.assertEqual(status((x, y), "inside"), "literal")
        self.assertEqual(status((x, x), "inside"), "same")
        self.assertEqual(status((x, y), "base"), "missing")

    def test_control(self) -> None:
        """Keep each pair together, disjoint from itself, in the same panel."""
        for n in (40, 48):
            self.assertEqual({shift(i, n) for i in range(2 * n)}, set(range(2 * n)))
            for i in range(2 * n):
                self.assertEqual(i // n, shift(i, n) // n)
                self.assertNotEqual(i // 2, shift(i, n) // 2)
                self.assertEqual(shift(i ^ 1, n), shift(i, n) ^ 1)

    def test_independent_panels(self) -> None:
        """Repeat an output across methods but never show a reader both sides."""
        group = (
            ("a fox", {"base": Trace("one", 1), "inside": Trace("one", 1)}),
            ("a car", {"base": Trace("two", 2), "inside": Trace("three", 3)}),
        )
        with patch("ai.training.insertion.blind.groups", return_value=[group]):
            readings = []
            for judge in ("a", "b"):
                files = panels("match", judge)
                self.assertEqual(len(files), 3)
                self.assertTrue(all(len(rows) == 1 for rows in files.values()))
                readings.append(
                    {
                        rows[0].split("\t")[0]: rows[0].split("\t")[1:]
                        for rows in files.values()
                    }
                )
            for label, (a, b, ending) in readings[0].items():
                self.assertEqual(readings[1][label], [b, a, ending])

    def test_joint_score(self) -> None:
        """Only credit the actual ending when both assignment readers agree."""
        p, q = "a fox", "a car"
        first, other = "in the den .", "in the road ."
        group = ((p, {"inside": Trace(first, 1)}), (q, {"inside": Trace(other, 2)}))
        label = key(f"{p} {first}")
        crossed = key(f"{q} {first}")
        match = key(question(p, q, first))
        readers = Readers(
            {label: ("2", "2")},
            {match: ("B", "B")},
            {label: ("1", "1"), crossed: ("0", "0")},
        )
        self.assertIn("exclusive", readers.evaluate(group, "inside", 0))
        readers.match[match] = ("A", "B")
        self.assertNotIn("joint", readers.evaluate(group, "inside", 0))
        readers.match[match] = ("B", "B")
        readers.strict[label] = ("1", "0")
        outcome = readers.evaluate(group, "inside", 0)
        self.assertIn("joint", outcome)
        self.assertNotIn("checked", outcome)
