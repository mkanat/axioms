"""Exercise complete variable orders, role comparisons and disjoint observations."""

# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]  # Standard library tests.

from __future__ import annotations

import unittest
from collections import Counter
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import override
from unittest.mock import patch

from ai.training.answers.audit import contains, match
from ai.training.answers.discover import (
    OUT,
    START,
    Example,
    Exchange,
    Frame,
    X,
    Y,
    discover,
    exchange,
    recognize,
)
from ai.training.answers.indirect import Indirect, triples
from ai.training.answers.links import Counts, Links, Witnesses, shorten
from ai.training.answers.readings import Exchange as Display
from ai.training.answers.readings import allocate
from ai.training.answers.report import Item, actions, correct, references
from ai.training.answers.roles import Offer, Table, agreement, fills, occurrences, table
from ai.training.answers.run import Rank, Writer
from ai.training.completion.index import Index, build

QUESTION = Frame(("Where", "is", X, "?"), (X, "is", "in", Y, "."))
PAIRS = [
    Exchange(("Where", "is", x, "?"), (x, "is", "in", y, "."), i)
    for i, (x, y) in enumerate((("Alba", "Amber"), ("Blu", "Beige")))
]


def offer(name: str, n: int, role: float) -> Offer:
    """Use a role comparison that can be reversed independently of row counts."""
    return Offer((name,), n, 3, (n, n), role, 1 - role, (1 - role,) * 5)


def fixture(path: Path, rows: list[str]) -> Index:
    """Build a tiny version of the shared text index."""
    path.mkdir(parents=True, exist_ok=True)
    source = path / "train.txt"
    source.write_text("\n".join(rows) + "\n", encoding="utf-8")
    with redirect_stdout(StringIO()):
        build(source, path / "index")
    return Index(path / "index")


class AnswerTests(unittest.TestCase):
    """Check positions and evidence using only small invented texts."""

    @override
    def setUp(self) -> None:
        """Keep fixture files in the disposable experiment directory."""
        OUT.mkdir(exist_ok=True, parents=True)
        folder = TemporaryDirectory(dir=OUT)
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)

    def test_orders(self) -> None:
        """Both columns must change, and the order must match each unchanged end."""
        self.assertFalse(discover([PAIRS[0], PAIRS[0]]))
        self.assertFalse(
            discover(
                [
                    PAIRS[0],
                    Exchange(PAIRS[1].question, ("Blu", "is", "in", "Amber", "."), 1),
                ]
            )
        )
        choices = discover(PAIRS)
        self.assertEqual(list(choices), [QUESTION])
        self.assertEqual(
            recognize(choices, "where IS New Alba?"), (QUESTION, ("New", "Alba"))
        )
        self.assertEqual(
            QUESTION.reply(("New", "Alba"), ("dark", "green")),
            ("New", "Alba", "is", "in", "dark", "green", "."),
        )
        self.assertEqual(
            match(
                choices,
                ("Where", "is", "Blu", "?"),
                ("Blu", "is", "in", "many", "places", "."),
            ),
            ("Where is <X> ?", True),
        )
        for prompt in ("Where is?", "Where is Alba.", "Where is A, B?"):
            with self.assertRaises(ValueError):
                recognize(choices, prompt)

    def test_exchanges(self) -> None:
        """Require two quoted turns and an explicit question boundary."""
        self.assertEqual(
            exchange("“ Where is Alba ? ” “ Alba is in Amber . ”", 0), PAIRS[0]
        )
        self.assertIsNone(exchange('" First ? " " Then . " " Third . "', 0))
        self.assertIsNone(exchange('" First . " " Then . "', 0))
        self.assertEqual(
            list(fills(("in", "two", "words", "."), ("in", "."))), [("two", "words")]
        )
        self.assertEqual(
            list(fills(("one", "two", "three", "four", "five", "."), (START, "."))), []
        )
        self.assertEqual(list(fills(("in", "a", ",", "b", "."), ("in", "."))), [])

    def test_index(self) -> None:
        """Never cross a row boundary, including after punctuation is stripped."""
        index = fixture(self.folder, ["x a b c d", "z a b c d", "a , b c", "d"])
        hits = list(occurrences(index, tuple(index.encode(("x", "a", "b", "c", "d")))))
        self.assertEqual(hits, [index.starts[0]])
        self.assertEqual(
            list(occurrences(index, tuple(index.encode(("d", "z", "a", "b"))))), []
        )
        self.assertTrue(contains(index, "A b c"))
        self.assertFalse(contains(index, "d z"))

    def test_role(self) -> None:
        """Ignore both paired rows and the placement admitting every candidate."""
        positions = [(1, 2), (3, 4), (5, 6)]
        self.assertEqual(
            agreement(set(positions), [set(positions[:1]), set(positions[1:])]),
            ((1, 2), 1 / 3),
        )
        rows = [
            '" Where is Alba ? " " Alba is in Amber . "',
            '" Where is Blu ? " " Blu is in Beige . "',
        ]
        colors = [
            "Amber",
            "Beige",
            "Cyan",
            "Pink",
            "Green",
            "Rose",
            "Gray",
            "Red",
            "Purple",
            "White",
            "Blue",
            "Yellow",
        ]
        rows.extend(f"stand in {name} ." for name in colors)
        rows.extend(f"say {name} now" for name in colors[:3])
        index = fixture(self.folder, rows)
        with patch("ai.training.answers.roles.CORPUS", self.folder):
            result = table(index, PAIRS, QUESTION, discover(PAIRS)[QUESTION])
        self.assertEqual(result.options[("cyan",)].normal, 1)
        self.assertEqual(result.options[("rose",)].normal, 0)
        self.assertEqual(result.options[("amber",)].witnesses, 1)
        self.assertEqual(len({s for group in result.shifts for s in group}), 10)

    def test_link(self) -> None:
        """A repeated observation counts once per row, separately by direction."""
        index = fixture(
            self.folder, ["x in y", "x in y x in y", "y in x", "x . y", "x", "y"]
        )
        choices = Table({("y",): offer("y", 1, 1)}, [], [])
        links = Links(
            index, choices, [Example("x", "y", 0)], {index.starts[0]}, punctuation=True
        )
        # The entire observed set also contains the reverse direction. Limit
        # to one original gap to test reversal without changing the rows.
        links.shared = {(1, (index.ids["in"],))}
        seen = links.observe(("x",))
        self.assertEqual(seen.rows, 4)
        self.assertEqual(seen.items[("y",)], Counts(2, 1, 1))
        self.assertEqual(shorten(index, ("other", "x", "words")), ("x",))

    def test_rank(self) -> None:
        """Keep the same inventory and counts across the two role interventions."""
        choices = Table({("a",): offer("a", 2, 0), ("b",): offer("b", 1, 1)}, [], [])
        rank = Rank(choices, Counter(), capital=False)
        results = rank.choose(
            Witnesses(("x",), 5, {("a",): Counts(5, 1, 1), ("b",): Counts(1, 0, 0)})
        )
        self.assertEqual(results["combined"].word, ("b",))
        for key in ("adjusted", "shift0", "reflect", "raw"):
            self.assertEqual(results[key].word, ("a",))
        self.assertNotIn("combined", rank.choose(Witnesses(("x",), 0, {})))

    def test_disjoint(self) -> None:
        """Rows with any target are barred first and rows with X are barred second."""
        colors = [
            "Amber",
            "Beige",
            "Cyan",
            "Pink",
            "Green",
            "Rose",
            "Gray",
            "Red",
            "Purple",
            "White",
            "Blue",
            "Yellow",
        ]
        rows = [
            '" Where is Alba ? " " Alba is in Amber . "',
            '" Where is Blu ? " " Blu is in Beige . "',
        ]
        rows.extend(f"stand in {name} ." for name in colors)
        rows.extend(f"say {name} now" for name in colors[:3])
        dialogue = fixture(self.folder / "short", rows)
        text = fixture(
            self.folder / "large",
            [
                "Peak route",
                "Peak route Amber",
                "Peak Cyan",
                "route Cyan",
                "route . Beige",
                *(["route"] * 96),
            ],
        )
        with patch("ai.training.answers.roles.CORPUS", self.folder / "short"):
            writer = Writer(dialogue, text, PAIRS, QUESTION)
        indirect = Indirect(writer)
        first = indirect.first(("Peak",))
        self.assertEqual(first.rows, {0, 1, 2})
        self.assertEqual(first.left, 1)
        self.assertEqual(first.links, {text.ids["route"]: 1})
        chosen = indirect.project(("Peak",))
        self.assertEqual(chosen.routes["through"], {"route": 1})
        self.assertEqual(chosen.chosen["through"].word, ("cyan",))
        self.assertEqual(triples("abcd"), {"abc", "bcd"})

    def test_evaluation(self) -> None:
        """Check author restrictions, complete-country matching and blind allocation."""
        actions()
        self.assertEqual(len(references()), 100)
        item = Item("Peak", "Cyan", "known", "")
        self.assertTrue(correct(item, "PEAK is in the Cyan."))
        self.assertFalse(correct(item, "Peak is in Cyan"))
        self.assertFalse(correct(item, "Peak is in the the Cyan."))
        a, b = Display("Q", "x", "x"), Display("Q", "y", "y")
        sheets = allocate({"Q": {"a": a, "again": a, "b": b}})
        self.assertEqual(len(sheets), 4)
        self.assertEqual(
            Counter(e for group in sheets.values() for e in group),
            Counter({a: 2, b: 2}),
        )
