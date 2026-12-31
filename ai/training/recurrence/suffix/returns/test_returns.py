"""Check complete and shortened returns, competing votes and changed scope."""

# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]  # Standard library.

from __future__ import annotations

import contextlib
import io
import subprocess
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import ClassVar, override
from unittest.mock import patch

from ai.training.completion.index import Index, build
from ai.training.recurrence.ledger import numbers, records
from ai.training.recurrence.openings import Vocab
from ai.training.recurrence.suffix.returns import audit
from ai.training.recurrence.suffix.returns.score import Marked, apply
from ai.training.recurrence.suffix.returns.write import legal
from ai.training.recurrence.survey import prepare

ROWS = (
    "Oak Tree is a town the seat of Oak Tree District .",
    "Ash Leaf is a town the seat of Ash Leaf District .",
    "Elm is a town the seat of Elm District .",
    "Rain meets snow rain after two hours",
    "Rain meets snow rain after three hours",
    "Rain meets snow rain after four hours",
    "Wind Forest will return to wind and wind forest",
    "Wind Valley will return to wind and wind valley",
    "Wind City will return to wind and wind city",
    "Stone City is just here in the land of old Stone City .",
    "Stone Forest is just here in the land of old Stone Forest .",
    "Stone Park is just here in the land of old Stone Park .",
    "One needs some luck when it rains .",
    "Two needs some luck when it rains .",
    "Three needs some luck Three times .",
)
PROMPTS = (
    ("Lux tree was once is a town", 1),
    ("Quiet rain arrived as rain meets snow", 1),
    ("A new site now will return to", 2),
    ("Barley Bar was once is just here", 2),
    ("Alice often goes and needs some luck", 1),
)


class Returns(unittest.TestCase):
    """Use the real writer on prompts unrelated to either held partition."""

    root: ClassVar[Path]
    v: ClassVar[Vocab]
    ledger: ClassVar[list[dict[str, str]]]

    @classmethod
    @override
    def setUpClass(cls) -> None:
        """Create local word IDs and one row per training occurrence."""
        cls.root = Path(cls.enterClassContext(TemporaryDirectory()))
        source = cls.root / "train"
        source.write_text("\n".join(ROWS) + "\n", encoding="utf-8")
        with contextlib.redirect_stdout(io.StringIO()):
            build(source, cls.root)
        prepare(cls.root, cls.root)
        cls.v = Vocab(cls.root)
        with (cls.root / "toy.requests").open("w", encoding="ascii") as f:
            for i, (text, w) in enumerate(PROMPTS):
                p = tuple(cls.v.encode(text))
                print(i, len(p), 3, 3, w, legal(cls.v, p), *p, file=f)
        exe = cls.root / "write"
        subprocess.run(
            ["g++", "-std=c++20", Path(__file__).with_name("write.cpp"), "-o", exe],
            check=True,
        )
        subprocess.run(
            [exe, cls.root, cls.root, cls.root / "toy"], check=True, capture_output=True
        )
        cls.ledger = list(records(cls.root / "toy.tsv"))

    def text(self, case: int, method: str) -> tuple[str, ...]:
        """Read the surface answer, including the empty End spelling."""
        return tuple(self.v.words[x] for x in numbers(self.ledger[case][method])[6:])

    def test_opening_width(self) -> None:
        """Two donors repeat two words. A third repeats only one."""
        self.assertEqual(
            self.text(0, "shared"), ("the", "seat", "of", "lux", "district", ".")
        )
        self.assertEqual(
            self.text(0, "own"), ("the", "seat", "of", "lux", "tree", "district")
        )
        self.assertIsNone(apply(self.ledger[0]["one"]))
        self.assertEqual(numbers(self.ledger[0]["own"])[1], 3)

    def test_overlap(self) -> None:
        """Allowing return of a word inside the aligned suffix changes the start."""
        self.assertIsNone(apply(self.ledger[1]["shared"]))
        self.assertEqual(self.text(1, "shared")[0], "rain")
        self.assertEqual(self.text(1, "shared_open")[0], "quiet")

    def test_earliest(self) -> None:
        """A short return comes before a second, longer return."""
        vote = numbers(self.ledger[2]["shared"])
        self.assertEqual(vote[4:6], (1, 0))
        self.assertEqual(self.text(2, "shared")[:4], ("a", "new", "and", "wind"))

    def test_clipping(self) -> None:
        """The last visible word is only part of a repeated two-position name."""
        vote = numbers(self.ledger[3]["shared"])
        self.assertEqual(vote[4:6], (2, 5))
        self.assertEqual(self.text(3, "shared")[-1], "barley")
        self.assertEqual(len(self.text(3, "shared")), 6)

    def test_nonreturns_vote(self) -> None:
        """A single repeated Mass loses to two unchanged observations."""
        self.assertEqual(self.ledger[4]["disjoint"], "1")
        self.assertIsNone(apply(self.ledger[4]["shared"]))
        self.assertEqual(self.text(4, "shared")[:2], ("when", "it"))

    def test_shift(self) -> None:
        """Keep all positions but change which visible letters supply them."""
        moved = Marked((5, 6, 1, 2, 3, 4), 2, 2)
        self.assertEqual(moved.shift((1, 2, 7, 8)).proposal, (5, 6, 2, 7, 3, 4))
        with self.assertRaisesRegex(ValueError, "Incorrect"):
            moved.shift((6, 2, 7, 8))

    def test_replay(self) -> None:
        """Verify the complete set of choices without trusting the C++ counts."""
        index = Index(self.root)
        with (
            patch.object(audit, "OUTPUT", self.root),
            patch.object(audit, "load", return_value=self.v),
        ):
            groups = audit.group("toy")
        for key, claim in groups.items():
            audit.verify(index, key, claim)
