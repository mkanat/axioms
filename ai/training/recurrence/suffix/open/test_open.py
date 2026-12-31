"""Check support, pruning and scoring on small first-Collection examples."""

# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]  # Standard library.

from __future__ import annotations

import contextlib
import io
import subprocess
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, ClassVar, override
from unittest.mock import patch

from ai.training.completion.index import Index, build
from ai.training.recurrence.ledger import numbers, records
from ai.training.recurrence.openings import Vocab
from ai.training.recurrence.suffix import write as literal
from ai.training.recurrence.suffix.open import audit, show, write
from ai.training.recurrence.suffix.open.novel import find
from ai.training.recurrence.suffix.open.score import Opening, Unique, parse
from ai.training.recurrence.survey import prepare

if TYPE_CHECKING:
    from ai.training.recurrence.suffix.open.score import Return

TRAIN = (
    "Filler green grey red blue",
    "Oak Tree one garden outside then Oak Tree Hill blooms at noon .",
    "Ash Leaf two garden outside then Ash Leaf Hill blooms at noon .",
    "Elm three garden outside then Elm Hill blooms at noon .",
    "Yarrow blue melody Yarrow plays a tune all day",
    "Yellow red melody Yellow plays a tune all day",
    "Rock green melody time goes by very slowly indeed",
    "Star grey melody time goes by very slowly indeed",
    "Rock green reply time comes now",
    "Star grey reply time comes now",
    "Yarrow blue reply Yarrow plays a tune",
    "Yellow red reply Yellow plays a tune",
    "Wind green stone Wind rises " * 6,
    "Palm stone behind the house",
    "Valley stone near a river",
    "Lake map tribe Lake meets dawn",
    "Lake road tribe Lake meets dawn",
    "Lake green tribe Lake meets dawn",
    "Meadow blue tail Meadow",
    "Field grey tail Field",
    "Pond green tail Pond",
    "Old City by the bridge leads to a place called Old City",
    "Oak House by the bridge leads to a place called Oak House",
    "New Place by the bridge leads to a place called New Place",
)
PROMPTS = (
    "Lux Berry absent garden outside",
    "Sun chant melody",
    "Sun chant reply",
    "Breeze near stone",
    "Samples of tribe",
    "Unknown new tail",
    "Big Tree by the bridge",
    "Lux garden outside",
    "Garden outside",
    "4 near melody",
    "Lux near missing",
)


class Unscreened(unittest.TestCase):
    """Use real literal and marker writers on every opening in the toy corpus."""

    root: ClassVar[Path]
    v: ClassVar[Vocab]
    ledger: ClassVar[dict[tuple[int, int], dict[str, str]]]

    @classmethod
    @override
    def setUpClass(cls) -> None:
        """Generate the literal file and use it to fix the suffix choices."""
        cls.root = Path(cls.enterClassContext(TemporaryDirectory()))
        train = cls.root / "train"
        train.write_text("\n".join(TRAIN) + "\n", encoding="utf-8")
        with contextlib.redirect_stdout(io.StringIO()):
            build(train, cls.root)
        prepare(cls.root, cls.root)
        cls.v = Vocab(cls.root)
        (cls.root / "toy.txt").write_text("\n".join(PROMPTS) + "\n", encoding="utf-8")
        for visible in PROMPTS:
            cls.v.encode(visible)
        req = cls.root / "toy.all.requests"
        with patch.multiple(literal, INDEX=cls.root, SOURCE=cls.root):
            literal.openings("toy", req)
        exe = cls.root / "program"
        here = Path(__file__).parent
        for cpp, args in (
            (here.parent / "write.cpp", [cls.root, req, cls.root / "toy.all", "--all"]),
            (here / "write.cpp", [cls.root, cls.root, cls.root / "toy"]),
        ):
            subprocess.run(["g++", "-std=c++20", cpp, "-o", exe], check=True)
            subprocess.run([exe, *args], check=True, capture_output=True)
            if cpp.parent != here:
                with patch.multiple(
                    write,
                    INDEX=cls.root,
                    OUT=cls.root,
                    OUTPUT=cls.root,
                    SOURCE=cls.root,
                ):
                    write.requests("toy")
        cls.ledger = {
            (int(d["row"]), int(d["cut"])): d for d in records(cls.root / "toy.tsv")
        }

    def row(self, i: int) -> dict[str, str]:
        """Look up the last cut of one of the prompts."""
        return self.ledger[(i, len(PROMPTS[i].split()))]

    def vote(self, i: int) -> Return:
        """Read an activated Own decision."""
        x = parse(self.row(i)["own"])
        if not x:
            self.fail("No switch")
        return x

    def text(self, i: int) -> tuple[str, ...]:
        """Use empty text for End."""
        return tuple(self.v.words[x] for x in self.vote(i).marker.proposal)

    def test_disjoint(self) -> None:
        """For identical suffixes vary how much of the start can be copied."""
        self.assertEqual(self.text(0), ("then", "lux", "berry", "hill", "blooms", "at"))
        self.assertEqual(self.row(0)["one"], "-")
        self.assertEqual(self.text(7), ("then", "lux", "hill", "blooms", "at", "noon"))
        self.assertEqual(self.vote(7).marker.width, 1)
        for i in (8, 9, 10):
            with self.assertRaises(KeyError):
                self.row(i)

    def test_literal_ties(self) -> None:
        """Rank by training coordinates even if the index stores sites out of order."""
        self.assertTrue(self.vote(1).tied)
        self.assertEqual(self.text(1), ("sun", "plays", "a", "tune", "all", "day"))
        self.assertEqual(numbers(self.row(1)["one"])[1], 2)
        self.assertEqual(self.row(2)["own"], "-")

    def test_independence(self) -> None:
        """Page and form multiplicities distinguish repeated donors."""
        for i, pages, names in ((0, True, True), (3, False, False), (4, True, False)):
            m = self.vote(i)
            self.assertEqual((m.pages, m.names), (pages, names))

    def test_limits(self) -> None:
        """Keep End. Clip the return after one position when it starts at five."""
        self.assertEqual(self.text(5), ("unknown", ""))
        self.assertEqual(self.text(6), ("leads", "to", "a", "place", "called", "big"))
        self.assertEqual(self.vote(6).marker.width, 2)

    def test_dedup(self) -> None:
        """Take the first decision per key even if its reference is too short."""
        effect = Unique()
        x = self.vote(1)
        y = x.marker.proposal
        for r, truth in ((11, (0,)), (11, y), (12, y)):
            t = Opening(
                r,
                tuple(self.v.encode(PROMPTS[1])),
                truth,
                (),
                None,
                eligible=True,
                one=None,
                own=x,
                clear=False,
            )
            effect.add(t, self.v)
        self.assertEqual(effect.counts["prompt"].values()[:2], (1, 0))
        self.assertEqual(effect.counts["return"].values()[:2], (2, 1))
        self.assertEqual(effect.counts["unseen"].values()[:2], (3, 2))

    def test_check(self) -> None:
        """Check every count, winning vote and rejection from the training text."""
        t = Index(self.root)
        with (
            patch.multiple(audit, OUT=self.root, OUTPUT=self.root),
            patch.object(audit, "load", return_value=self.v),
        ):
            totals, answers = audit.claims("toy")
        for k, n in totals.items():
            audit.check(t, k, n, answers.get(k, {}))

    def test_exposure(self) -> None:
        """Look up every toy span, plus spans that would cross a row boundary."""
        expected: dict[tuple[int, ...], tuple[int, int]] = {}
        pending = {tuple(self.v.encode("Unknown new tail"))}
        previous = ()
        for r, line in enumerate(TRAIN):
            words = tuple(self.v.encode(line))
            pending.add((*previous[-2:], *words[:2]))
            for i in range(len(words)):
                for j in range(1, 7):
                    expected.setdefault(words[i : i + j], (88 + r, i))
            previous = words
        exe = self.root / "look"
        subprocess.run(
            ["g++", "-std=c++20", Path(__file__).with_name("look.cpp"), "-o", exe],
            check=True,
        )
        with contextlib.redirect_stdout(io.StringIO()):
            got = find(exe, self.v, pending.union(expected), self.root, 88)
        self.assertEqual(got, expected)

    def test_live(self) -> None:
        """Check the same decisions for the stand-alone prompt interface."""
        rows = {int(d["row"]): d for d in records(self.root / "toy.all.tsv")}
        lines = [tuple(self.v.encode(x)) for x in PROMPTS]
        with (
            patch.multiple(show, INDEX=self.root, OUTPUT=self.root),
            patch.object(show, "compile_program", return_value=self.root / "program"),
        ):
            result = show.decisions(lines, self.v, list(rows.values()))
        for i, words in enumerate(lines):
            self.assertEqual(result.get(i), self.ledger.get((i, len(words))))
