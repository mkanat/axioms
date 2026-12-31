"""Check position arithmetic, exposure, exclusions and two-edit composition."""
# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]  # Standard library tests.

from __future__ import annotations

import unittest
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING
from unittest.mock import patch

from ai.training.rephrase import exchanges, optional, positions, run
from ai.training.rephrase.compose import Combined, independent, transfer
from ai.training.rephrase.exchanges import Exchange, compare, discover, minimal
from ai.training.rephrase.families import families, siblings
from ai.training.rephrase.families import transfer as spelling
from ai.training.rephrase.optional import slots
from ai.training.rephrase.run import (
    Edit,
    Inventory,
    capitals,
    choice,
    different,
    preserved,
    rank,
)
from ai.training.rephrase.score import categories, trim
from ai.training.rephrase.study import parse, record

if TYPE_CHECKING:
    from ai.training.rephrase.exchanges import Words


def words(line: str) -> Words:
    """Make the positions explicit in compact examples."""
    return tuple(line.split())


class Learning(unittest.TestCase):
    """The whole-row count is distinct from placement and occurrence counts."""

    def test_full_frame(self) -> None:
        """Repeated copies and padding cannot create new witnesses."""
        a = words("we cannot go now .")
        b = words("we can not go now .")
        c = words("we can not sleep now .")
        result = discover([a, a, b, c])
        self.assertEqual(result[("we", ("can", "not"), ("cannot",), "go")], 1)
        self.assertEqual(result[("not", ("go",), ("sleep",), "now")], 1)
        self.assertNotIn(("we", ("can", "not", "go"), ("cannot", "go"), "now"), result)

    def test_narrow(self) -> None:
        """Count different occupants and remove shared interval edges."""
        self.assertEqual(list(minimal([(str(i),) for i in range(5)])), [])
        self.assertEqual(list(minimal([("a", "z"), ("a", "b"), ("a", "z")])), [])
        self.assertEqual(list(minimal([("a", "z"), ("b", "z")])), [])

    def test_co_use(self) -> None:
        """Overlapping copies do not count as independent co-use."""
        x, y = words("new york"), ("york",)
        result = list(
            compare(
                [words("new york"), words("york and new york")], Counter({(x, y): 1})
            )
        )
        self.assertEqual(result, [Exchange(x, y, 1, 2, 3, 1)])
        self.assertEqual(result[0].flip().flip(), result[0])

    def test_optional(self) -> None:
        """Both the bare and the expanded utterance must occur."""
        examples = {
            words("i think he knows ."),
            words("i think that he knows ."),
            words("i know that he left ."),
        }
        self.assertEqual(optional.optional(examples), {("think", ("that",), "he"): 1})
        self.assertIn((0, ("<start>", (), "i")), set(slots(words("i"), empty=True)))
        self.assertIn((1, ("i", (), "<end>")), set(slots(words("i"), empty=True)))

    def test_coverage(self) -> None:
        """Sharing more slots can still mean covering less of each other's uses."""
        high = choice(Exchange(("a",), ("b",), 36, 50, 40, 0), set(), 3)
        low = choice(Exchange(("a",), ("c",), 42, 50, 400, 1), set(), 2)
        choices = rank([low, high])
        self.assertEqual(choices["shared"], low)
        self.assertEqual(choices["coverage"], high)
        self.assertEqual(high.share, 36 / 54)
        self.assertEqual(parse(words("a"), record(high)), (high.edit, 3, 36))

    def test_capitals_and_letters(self) -> None:
        """Use only interior case evidence and ordered letters."""
        self.assertEqual(
            capitals(["Once Alice went .", "One ALICE went .", "alice went ."]),
            {"alice"},
        )
        self.assertTrue(preserved(words("we are"), words("we're")))
        self.assertFalse(preserved(words("bar"), words("rab")))
        self.assertTrue(different(words("everyone"), words("everybody")))
        self.assertFalse(different(words("it isn't"), words("it's not")))

    def test_spelling(self) -> None:
        """The current stem cannot be its own second witness."""
        pairs = [
            Exchange((t + "body",), (t + "one",), 5, 10, 15, 0)
            for t in ("any", "every", "some")
        ]
        variants = {"somebody", "someone", "a somebody", "a someone"}
        self.assertEqual(list(spelling(variants, families(pairs[:1] + pairs[2:]))), [])
        guesses = list(spelling(variants, families(pairs)))
        self.assertEqual(len(guesses), 1)
        self.assertEqual(guesses[0].count, 10)
        self.assertEqual(guesses[0].stems, 2)
        self.assertIsNone(siblings("someone", "somebody", {"some": (2, 0.5)}))

    def test_reference(self) -> None:
        """The held-out edit records one change even at the start or end."""
        x, y = words("he could have left ."), words("he could've left .")
        d = trim(x, y)
        self.assertEqual(d.apply(x), y)
        self.assertEqual(list(categories(d)), ["all", "exchange", "letter"])
        self.assertEqual(
            list(categories(trim(x, ("maybe", *x)))), ["all", "optional", "rest"]
        )
        self.assertEqual(list(categories(trim(x, y[:-1]))), ["all", "wide"])

    def test_after_move(self) -> None:
        """Shift a second position after changing the first interval's width."""
        a = Edit(1, ("can", "not"), ("cannot",))
        item = choice(Exchange(("leave",), ("go",), 4, 5, 10, 0), set(), 2)
        b = run.here(item, 3)
        self.assertTrue(independent(a, b.edit, changed=False))
        self.assertFalse(independent(a, Edit(2, ("not",), ()), changed=False))
        self.assertFalse(independent(a, Edit(1, ("cannot",), ()), changed=True))
        self.assertEqual(
            transfer(a, b).edit.apply(a.apply(words("i can not leave ."))),
            words("i cannot go ."),
        )
        with self.assertRaisesRegex(ValueError, "Changed source"):
            a.apply(words("i will not leave ."))

    def test_all_rules(self) -> None:
        """Exercise every ranking with enough alternatives to compact the tables."""
        with TemporaryDirectory() as directory:
            root = Path(directory)
            demo = root / "train.txt"
            demo.write_text("i think you can .\n", encoding="utf-8")
            (root / "pairs.tsv").write_text(
                "header\n"
                + "".join(
                    f"think\t{x}\t{i}\t10\t12\t0\n"
                    for i, x in enumerate(["wish", "wonder", "worry", "yell"], 3)
                ),
                encoding="utf-8",
            )
            (root / "anchors.tsv").write_text(
                "".join(
                    f"i\tthink\t{x}\tyou\t3\n"
                    for x in ["wish", "wonder", "worry", "yell"]
                ),
                encoding="utf-8",
            )
            (root / "optional.tsv").write_text(
                "".join(
                    f"think\t{x}\tyou\t{n}\n"
                    for x, n in [("that", 10), ("maybe", 3), ("perhaps", 3), ("now", 3)]
                ),
                encoding="utf-8",
            )
            (root / "positions.tsv").write_text(
                "".join(
                    f"think\t{x}\tyou\t12\n"
                    for x in ["", "that", "maybe", "perhaps", "now"]
                ),
                encoding="utf-8",
            )
            with (
                patch.object(exchanges, "OUT", root),
                patch.object(optional, "OUT", root),
                patch.object(positions, "OUT", root),
                patch.object(run, "TRAIN", demo),
            ):
                bank = Inventory()
                row = words("i think you can .")
                plain = bank.proposals(row)
                bank.compact()
                self.assertEqual(plain, bank.proposals(row))
                self.assertEqual(
                    plain["free"].edit.apply(row), words("i yell you can .")
                )
                first = Combined().answer(row)["either"]
                self.assertEqual(
                    first.edit.apply(row) if first else (),
                    words("i think that you can ."),
                )
