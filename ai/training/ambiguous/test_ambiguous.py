"""Tests for noun readings, alternative positions and blinded evaluation."""

# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]  # Standard library test suite.

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from ai.training.ambiguous import positions, repeat, run
from ai.training.ambiguous.openings import PANELS, openings, question, valid_readings
from ai.training.ambiguous.score import complete, displays, interpret, transfer, wording
from ai.training.beyond import run as constructor
from ai.training.beyond.study import Record
from ai.training.completion.evaluate import key
from ai.training.completion.index import Index, build

PIECES = (
    ("bark peeled from trees", "pines trembled near sunset"),
    ("twigs littered small clearings", "bears explored distant hills"),
    ("dogs smelled fresh tracks", "hares hid beside logs"),
    ("snow blanketed brown fields", "trails vanished before dawn"),
)
ITEM = run.Prompt("case", "bark", "oak", "oak bark .")


class TestReadings(unittest.TestCase):
    """Tiny training paragraphs, one book per row, with fully known witnesses."""

    def writer(self, rows: list[str]) -> positions.Flexible:
        """Index a small fixture without needing PG-19."""
        folder = Path(self.enterContext(tempfile.TemporaryDirectory()))
        path = folder / "source"
        path.write_text("\n".join(rows), encoding="utf-8")
        build(path, folder / "index")
        table = Index(folder / "index")
        self.enterContext(patch.object(constructor, "MINIMUM", 1))
        self.enterContext(patch.object(run, "MINIMUM", 1))
        return positions.Flexible(table, list(table.starts[:-1]))

    @staticmethod
    def paragraphs() -> list[str]:
        """Each piece has a use in isolation and an original comma use."""
        rows = [
            ("oak . " if j == 0 else "oak bark . ") + f"{a} , yet {b} ."
            for j, (a, b) in enumerate(PIECES)
        ]
        return rows + [f"start . {z} ." for pair in PIECES for z in pair]

    def test_generate(self) -> None:
        """Every rule keeps the noun only in A and bans the true cue throughout."""
        writer = self.writer(self.paragraphs())
        base = {
            r.method: r for r in run.generate(writer, ITEM, "bears", writer.context)
        }
        follow = {r.method: r for r in positions.generate(writer, ITEM, writer.context)}
        self.assertEqual(tuple(base), run.RULES)
        self.assertEqual(tuple(follow), positions.ARMS)
        self.assertEqual(base["shared"].first, base["shift"].first)
        self.assertEqual(base["together"].first, follow["switch"].first)
        for r in [*base.values(), *follow.values()]:
            self.assertEqual(r.y, "bears" if r.method == "displaced" else "oak")
            self.assertEqual(r.first.split().count("bark"), 1)
            self.assertTrue(r.second)
            self.assertNotIn("bark", r.second)
            self.assertNotIn("oak", r.first + r.second)
        with self.assertRaisesRegex(ValueError, "known, distinct"):
            list(run.generate(writer, ITEM._replace(cue="bark"), "", writer.context))

    def test_single(self) -> None:
        """Only Flexible and Anchored allow an A without another complete use."""
        rows = self.paragraphs()
        rows.remove("start . bark peeled from trees .")
        rows.append("oak trees .")
        writer = self.writer(rows)
        results = list(positions.generate(writer, ITEM, writer.context))
        self.assertEqual([bool(r.second) for r in results], [True, True, False])
        self.assertTrue(all(r.sites.count("-1") == 1 for r in results[:2]))
        rows[0] = rows[0].removeprefix("oak . ")
        other = self.writer(rows)
        results = list(positions.generate(other, ITEM, other.context))
        self.assertEqual([bool(r.second) for r in results], [True, False, False])

    def test_repeat(self) -> None:
        """Verify the replication reproduces the two original rules exactly."""
        writer = self.writer(self.paragraphs())
        base = {
            r.method: r for r in run.generate(writer, ITEM, "bears", writer.context)
        }
        follow = {r.method: r for r in positions.generate(writer, ITEM, writer.context)}
        rows = {r.method: r for r in repeat.generate(writer, ITEM, writer.context)}
        self.assertEqual(tuple(rows), repeat.ARMS)
        self.assertEqual(base["together"], rows["together"])
        self.assertEqual(follow["flexible"], rows["flexible"])
        self.assertTrue(all(r.second for r in rows.values()))
        missing = list(
            repeat.generate(writer, ITEM._replace(x="unknown"), writer.context)
        )
        self.assertEqual(len(missing), len(repeat.ARMS))
        self.assertFalse(any(r.first for r in missing))

    def test_new_inputs(self) -> None:
        """Every new target differs from all original targets."""
        original = {r.x for r in openings()}
        cases = openings(repeat=True)
        self.assertEqual(len(cases), 60)
        self.assertTrue(all(r.x not in original for r in cases))

    def test_anchors(self) -> None:
        """Check the cue around the x actually copied into A, never across rows."""
        ending = "bark peeled from trees , yet pines trembled near sunset ."
        writer = self.writer(
            [
                "oak",
                ending,
                "oak " + "go " * 38 + ". " + ending,
                "oak " + "go " * 39 + ". " + ending,
                "oak bark " + "go " * 31 + ". " + ending,
                "oak " + "go " * 6 + "bark " + "go " * 32 + ". " + ending,
            ]
        )
        x, z = writer.table.encode(("bark", "oak"))
        filtered = positions.anchored(writer, writer.context(x), z)
        self.assertCountEqual(
            [writer.table.row(p) for sites in filtered.values() for p in sites], [2, 4]
        )

    def test_joint(self) -> None:
        """Separate repeated words on a single row from repeated joint rows."""
        writer = self.writer(
            [
                "oak bark ash ash bark ash",
                "bark ash oak , yet other leaves turned yellow .",
                "bark ash",
                "oak ash",
            ]
        )
        x, z, v = writer.table.encode(("bark", "oak", "ash"))
        n, joint = run.together(writer, x, z)
        self.assertEqual((n, joint[v]), (2, 2))
        a, b = writer.context(x), writer.context(z)
        self.assertEqual((a.support[v], b.support[v]), (3, 2))
        window = run.Focus(x, a.support, a.left, a.right, b, joint, n, "shared")
        self.assertEqual(
            writer.related(window, v), min(writer.related(a, v), writer.related(b, v))
        )
        window.rule = "together"
        self.assertEqual(
            writer.related(window, v), 1 + 1 / (2 + writer.table.frequency(v))
        )

    def test_inputs(self) -> None:
        """All displacements must be external to both openings of the pair."""
        cases = openings()
        for panel in PANELS:
            items = [i for i in cases if i.case.startswith(panel + "/")]
            pairs = list(run.prompts(items))
            self.assertEqual(len(pairs), 32)
            self.assertCountEqual([i.cue for i in items], [v for _, v in pairs])
            for j, (_, v) in enumerate(pairs):
                for i in (items[j], items[j ^ 1]):
                    self.assertNotIn(v, i.text.casefold().split())

    def test_blind(self) -> None:
        """One display supports opposite answers to opposite hidden cues."""
        a, b = openings()[:2]
        text = "there was a tune ."
        shown, answer = question(a, text)
        self.assertEqual(question(b, text)[0], shown)
        self.assertNotEqual(question(b, text)[1], answer)
        grades = {key(shown): (answer, answer)}
        self.assertEqual(interpret(a, b, text, grades, later=True).reading, "right")
        self.assertEqual(interpret(b, a, text, grades, later=True).reading, "wrong")
        self.assertTrue(
            valid_readings(
                "extra-passages", ("11111", "11000"), ["the storm continues here", "-"]
            )
        )
        self.assertFalse(
            valid_readings("extra-passages", ("11111", "11000"), ["-", "-"])
        )
        self.assertFalse(valid_readings("first", ("A", "?"), ["-", "-"]))

    def test_totals(self) -> None:
        """Repeated text is read once and a missing addition earns no success."""
        a, b = openings()[:2]
        rows = [
            Record(
                i.case,
                "noun",
                i.text,
                i.x,
                i.cue,
                "air makes a tune .",
                "they heard a tune .",
                "",
                "",
            )
            for i in (a, b)
        ]
        tasks = displays([a, b], {"noun": rows})
        for name in ("first", "second"):
            self.assertEqual(sum(map(len, tasks[name])), 1)
        self.assertEqual(sum(map(len, tasks["passages"])), 2)
        fresh = displays([a, b], {"noun": rows}, tasks)
        self.assertFalse(any(fresh.values()))
        first, left = question(a, rows[0].first)
        last, right = question(a, rows[0].second)
        grades = {
            "first": {key(first): (left, left)},
            "second": {key(last): (right, right)},
            "passages": {key(r.display): ("11111", "11111") for r in rows},
        }
        self.assertEqual(complete([a, b], rows, grades)["joint"], 1)
        self.assertEqual(complete([a, b], rows, grades)["joint pairs"], 0)
        rows[1] = rows[1]._replace(second="")
        counts = wording([a, b], rows, grades["second"], later=True)
        self.assertEqual((counts["missing"], counts["incomplete pair"]), (1, 1))

    def test_transfer(self) -> None:
        """A first-clause improvement may leave the rest of the passage intact."""
        items = openings()[:2]
        r = Record(
            "a",
            "together",
            "",
            "air",
            "",
            "the air was cold , and it was late .",
            "night was falling .",
            "",
            "",
        )
        s = r._replace(
            method="flexible", first="the air was a tune , and it was late ."
        )
        negative, _ = question(items[0], r.first)
        positive, answer = question(items[0], s.first)
        grades = {key(negative): ("?", "?"), key(positive): (answer, answer)}
        counts = transfer(
            items, {"together": [r, r._replace(second="")], "flexible": [s, s]}, grades
        )
        self.assertEqual(counts["common"], 1)
        self.assertEqual(counts["A changed"], 1)
        self.assertEqual(counts["B changed"], 0)
        self.assertEqual(counts["S1 gain same S2"], 1)
