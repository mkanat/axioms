"""Small tests of construction, reuse and the reading controls."""

# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]  # Standard library test suite.

from __future__ import annotations

import tempfile
import unittest
from dataclasses import replace
from pathlib import Path
from unittest.mock import patch

from ai.training.beyond import carry, run
from ai.training.beyond.audit import lexical, same_row
from ai.training.beyond.judge import batches
from ai.training.beyond.order import ARMS, cases, construct, rotation
from ai.training.beyond.recheck import singles
from ai.training.beyond.run import Frame, Writer, occurrences
from ai.training.beyond.score import question, valid
from ai.training.beyond.strict import PASS, identify
from ai.training.beyond.study import Record, check, matched, record
from ai.training.completion.evaluate import key
from ai.training.completion.index import Index, build

PIECES = (
    ("wolves chased five horses", "pines trembled near sunset"),
    ("wolves watched small rabbits", "bears explored distant hills"),
    ("dogs smelled fresh tracks", "hares hid beside logs"),
    ("snow blanketed brown fields", "trails vanished before dawn"),
)


class TestBeyond(unittest.TestCase):
    """Check every occurrence against directly readable rows."""

    def writer(self, rows: list[str]) -> Writer:
        """Treat each fixture paragraph as a separate book."""
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        folder = Path(temp.name)
        path = folder / "source"
        path.write_text("\n".join(rows), encoding="utf-8")
        build(path, folder / "index")
        table = Index(folder / "index")
        return Writer(table, list(table.starts[:-1]))

    def test_transfer(self) -> None:
        """Join four books and keep an independent witness for each piece."""
        rows = [
            ("" if j < 2 else "wolves ran . ") + f"{a} , yet {b} ."
            for j, (a, b) in enumerate(PIECES)
        ]
        alone = [f"start . {z} ." for pair in PIECES for z in pair]
        writer = self.writer(rows + alone)
        table = writer.table
        self.assertEqual(table.words[writer.link], "yet")
        x = table.ids["wolves"]
        with patch.object(run, "MINIMUM", 1):
            draft = dict(writer.continue_from((x,)))["hold"]
            limited = self.writer(rows)
            self.assertFalse(list(limited.continue_from((x,))))
        result = record(writer, "1", "wolves .", "hold", draft)
        self.assertIn("wolves", result.first)
        self.assertNotIn("wolves", result.second)
        self.assertTrue(result.second)
        self.assertFalse(
            set(result.first.split()) & set(result.second.split()) - {"yet", ",", "."}
        )
        if not draft.first:
            self.fail("Missing first sentence")
        broken = draft.first._replace(sites=draft.first.sites[::-1])
        with self.assertRaisesRegex(ValueError, "Missing source"):
            check(writer, broken, x)
        wrong = draft.first._replace(separate=draft.first.sites)
        with self.assertRaisesRegex(ValueError, "Missing separate"):
            check(writer, wrong, x)
        position = replace(
            draft, first=draft.first._replace(separate=(-1, draft.first.separate[1]))
        )
        self.assertEqual(
            record(writer, "1", "wolves .", "first-position", position).first,
            result.first,
        )
        with self.assertRaisesRegex(ValueError, "Wrong Mobility"):
            record(writer, "1", "wolves .", "hold", position)
        with patch.object(run, "MINIMUM", 1):
            control = matched(writer, result)
        pair = record(writer, "1", "wolves .", "length", control)
        for body in (pair.first, pair.second):
            self.assertEqual(len(body.split()), 11)
            self.assertEqual(body.split().index(","), 4)
        with patch.object(run, "MINIMUM", 1):
            arms = construct(writer, (x,), writer.context)
        self.assertEqual(tuple(arms), ARMS)
        for name, trial in arms.items():
            self.assertEqual(draft.first, trial.first)
            self.assertTrue(record(writer, "1", "wolves .", name, trial).second)
        self.assertEqual(arms["books"].second, draft.second)

    def test_bounds(self) -> None:
        """Keep paragraph walls intact even when a period is missing."""
        writer = self.writer(
            [
                "wolves chased five horses",
                "trees grew very tall , yet dogs smelled fresh tracks .",
            ]
        )
        wolf = writer.table.ids["wolves"]
        window = writer.context(wolf)
        self.assertEqual(window.left, {})
        self.assertEqual(window.right, {})
        self.assertNotIn(writer.table.ids["dogs"], window.support)
        self.assertFalse(list(writer.continue_from((-1,))))

    def test_punctuation(self) -> None:
        """Find an entire copy disguised with punctuation and stop at each row."""
        left, right = PIECES[0]
        writer = self.writer(
            [
                f"{left} , yet bright stars were shining .",
                f"more words appear here , yet {right} .",
                "wolves chased five horses ; yet -- pines trembled near sunset .",
                "wolves chased five horses yet .",
                "pines trembled near sunset .",
            ]
        )
        table = writer.table
        target = tuple(table.encode(left.split())), tuple(table.encode(right.split()))
        self.assertEqual(lexical(table, writer.link, {target}), {target: 9})
        self.assertSetEqual(same_row(table, {target}), {target})
        self.assertEqual(len(list(occurrences(table, target[0]))), 3)
        # At a row break there is no continuing occurrence.
        limited = self.writer(
            [
                f"{left} , yet bright stars were shining .",
                f"more words appear here , yet {right} .",
                "wolves chased five horses yet .",
                "pines trembled near sunset .",
            ]
        )
        other = (
            tuple(limited.table.encode(left.split())),
            tuple(limited.table.encode(right.split())),
        )
        self.assertEqual(lexical(limited.table, limited.link, {other}), {other: 5})
        self.assertSetEqual(same_row(limited.table, {other}), set())

    def test_blind(self) -> None:
        """Changing the assignment changes the answer with identical displays."""
        a = Record("", "", "the tide rose .", "", "", "", "boats .", "", "")
        b = a._replace(prompt="the wind rose .", second="kites .")
        display, answer = question(a, b)
        self.assertTrue(display)
        self.assertEqual(question(b, a), (display, answer))
        switched = question(a._replace(second=b.second), b._replace(second=a.second))
        self.assertEqual(display, switched.text)
        self.assertNotEqual(answer, switched.answer)
        self.assertEqual(question(a._replace(second="the wind ."), b).answer, "literal")
        self.assertEqual(question(a._replace(second=b.second), b).answer, "identical")
        self.assertEqual(question(a._replace(second=""), b).answer, "missing")
        self.assertTrue(valid("11111"))
        self.assertTrue(valid("11010"))
        self.assertFalse(valid("11011"))

    def test_order(self) -> None:
        """Test position changes and separation of repeated topic displays."""
        prompt = "The wolf sniffed the old trail at twilight ."
        self.assertTrue(
            rotation(prompt, "At twilight the wolf sniffed the old trail .")
        )
        self.assertFalse(rotation(prompt, "At night the wolf sniffed the old trail ."))
        self.assertEqual(len(dict(cases())), 128)
        contents = {"wolf": {str(i): f"example{i}" for i in range(8)}}
        self.assertEqual(list(map(len, batches(contents))), [1] * 8)
        contents["wolf"]["extra"] = "extra"
        with self.assertRaisesRegex(ValueError, "Cannot separate"):
            batches(contents)

    def test_priorities(self) -> None:
        """Force three distinct choices by varying standalones and joint use."""
        left = "the sun had risen"
        options = (
            "the rose was red",
            "the grass lay still",
            "a cloud stood motionless",
        )
        writer = self.writer(
            [
                f"wolves . {left} , yet red berries were growing .",
                *(f"wolves . one family saw something , yet {z} ." for z in options),
                *([f"outside . {left} .", f"outside . {options[0]} ."] * 4),
                *(f"outside . {z} ." for z in options[1:]),
                *(["the"] * 35),
                *(["wolves sun grass cloud"] * 5),
                *(["wolves sun cloud"] * 5),
            ]
        )
        x = writer.table.ids["wolves"]
        window = writer.context(x)
        frame = Frame((x,), set(), set(), mobile=True)
        with patch.object(run, "MINIMUM", 1), patch.object(run, "DISTINCTIVE", 30):
            for name, expected in zip(ARMS[:-1], options, strict=True):
                sentence = writer.join(window, frame, named=False, priority=name)
                if not sentence:
                    self.fail(f"No proposal under {name}")
                check(writer, sentence, x)
                self.assertEqual(
                    writer.display(sentence.words), f"{left} , yet {expected} ."
                )

    def test_isolated(self) -> None:
        """Separate correct assignment from actual use of the changed origin."""
        a = Record("", "", "the tide rose .", "tide", "", "first .", "boats .", "", "")
        b = a._replace(prompt="the wind rose .", x="rose", second="kites .")
        marks = {key(p.text): (p.correct, p.correct) for p in singles("", (a, b))}
        self.assertEqual(len(marks), 2)
        labels = {key(r.display): PASS for r in (a, b)}
        values = identify([a, b], marks, labels, {key(a.display)})
        self.assertEqual(values["chosen right"], 1)
        self.assertEqual(values["other right"], 1)
        self.assertEqual(values["whole"], 2)
        self.assertEqual(values["strict"], 1)

    def test_carry(self) -> None:
        """Allow either ranking while requiring or excluding the same Mass."""
        pieces = (
            *PIECES[:2],
            ("bears grew very old", "shadows crossed the path"),
            ("foxes hunted small mice", "birds built great nests"),
            ("lions ate many meals", "ponds froze solid yesterday"),
        )
        rows = [
            ("" if j < 3 else "bears ran . ") + f"{a} , yet {b} ."
            for j, (a, b) in enumerate(pieces)
        ]
        writer = self.writer(rows + [f"start . {z} ." for pair in pieces for z in pair])
        source = f"{pieces[0][0]} , yet {pieces[1][1]} ."
        starts = writer.table.starts
        sites = (starts[0] + 4, starts[1] + 4, starts[5] + 2, starts[8] + 2)
        original = Record(
            "x",
            "move",
            "wolves .",
            "wolves",
            "bears",
            source,
            "",
            ",".join(map(str, sites)) + "/",
            "",
        )
        window = writer.context(writer.table.ids["bears"])
        with patch.object(run, "MINIMUM", 1):
            for arm in carry.ARMS:
                row = carry.extend(writer, original, window, arm)
                self.assertTrue(row.second)
                self.assertEqual(row.first, source)
                self.assertEqual(
                    "bears" in row.second, arm.endswith(("echo", "repeat"))
                )
                self.assertNotIn("wolves .", carry.display(row))
