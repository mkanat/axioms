"""Check projection, cluster detection and removing both sides of one vote."""

# ruff: file-ignore[pytest-unittest-assertion]  # Standard library test suite.

from __future__ import annotations

import io
import unittest
from collections import Counter
from contextlib import redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING
from unittest.mock import patch

from ai.training.completion.index import Index, build
from ai.training.utterances.changes import Vote
from ai.training.utterances.concentration import Frame, Revision, third
from ai.training.utterances.cross import Corpus
from ai.training.utterances.observe import observe
from ai.training.utterances.omit import exclusions, majority, predict, revised, votes
from ai.training.utterances.owners import Response, reduced, shape, subset, transfer
from ai.training.utterances.run import Changes, Source

if TYPE_CHECKING:
    from ai.training.utterances.concentration import Hits


class FrameTest(unittest.TestCase):
    """Hold the shared positions fixed and count a third participant only once."""

    def test_a_third_version(self) -> None:
        """Require another wording and a genuinely separate component."""
        old = ("a", "saw", "a", "at", "home", ".")
        new = ("b", "saw", "c", "at", "home", ".")
        item = Revision(
            17, 2, 5, 3, old, new, gain=True, loss=False, novel=False, method="walk"
        )
        frame = item.frame()
        self.assertEqual(frame, Frame.align(new, old))
        extra = ("d", *old[1:])
        self.assertTrue(frame.fits(extra))
        self.assertFalse(frame.fits((*extra, ".")))
        self.assertFalse(frame.fits((*extra[:-1], "?")))
        self.assertFalse(frame.fits((*extra[:3], "home", "at", ".")))
        hits: Hits = {frame: {2: {extra}, 3: {extra}, 4: {old, new}}}
        self.assertFalse(third(item, hits))
        hits[frame][4].add(extra)
        self.assertTrue(third(item, hits))

    def test_equal_samples(self) -> None:
        """Preserve counts by length and eligibility without moving rows."""
        rows = [
            ("A runs now .\n", "1", "CK"),
            ("B comes in ?\n", "2", "Z"),
            ("C , D .\n", "3", "Y"),
            ("A walks out ?\n", "4", "CF"),
            ("C goes in .\n", "5", "X"),
            ("H , O ?\n", "6", "CH"),
        ]
        with (
            TemporaryDirectory() as folder,
            redirect_stdout(io.StringIO()),
            patch("ai.training.utterances.owners.training", return_value=rows),
        ):
            directory = Path(folder)
            path = directory / "train.txt"
            subset("excluded", directory)
            kept = path.read_text(encoding="utf-8").splitlines()
            self.assertEqual(kept, ["B comes in ?", "C , D .", "C goes in ."])
            subset("sample0", directory)
            sample = path.read_text(encoding="utf-8").splitlines()
            self.assertEqual(Counter(map(shape, kept)), Counter(map(shape, sample)))
            self.assertEqual(len(set(map(shape, sample))), 3)
            self.assertEqual(
                [line.strip() for line, _, _ in rows if line.strip() in sample], sample
            )


class VoteTest(unittest.TestCase):
    """Recount complete and opposing evidence, then check the emitted words."""

    def test_transfer(self) -> None:
        """The same spelling may have different IDs in two versions of training."""
        with TemporaryDirectory() as folder, redirect_stdout(io.StringIO()):
            path = Path(folder)
            for label, row in (("full", "f e d c b a"), ("subset", "a b c d")):
                (path / "train").write_text(row + "\n", encoding="utf-8")
                build(path / "train", path / label)
            full, part = Index(path / "full"), Index(path / "subset")
            rules = Changes({(1, 2, 3, 0): Vote(4, 2, 2, 2)}, {}, {})
            table = Corpus(part, rules)
            numbers = [full.ids[w] for w in part.words]
            small = transfer(numbers, table)
            self.assertEqual(small, {(6, 5, 4): 3})
            response = Response(full, {(6, 5, 4): 2}, small, numbers)
            chosen = Source(0, 0, 1, 2, (3, 4))
            row = reduced(table, chosen)
            self.assertEqual(row["oneway"], "d d")
            self.assertEqual(response.restore(row, chosen)["oneway"], "e d")

    def test_remove_component(self) -> None:
        """A vote with two endpoints in one component is removed once."""
        with TemporaryDirectory() as folder, redirect_stdout(io.StringIO()):
            path = Path(folder)
            (path / "train").write_text(
                "X sees red apples .\nY sees green apples .\n"
                "X eats red berries .\nY eats green berries .\n"
                "X ate red fruit .\nY ate blue fruit .\n"
                "X takes red figs .\nY takes blue figs .\n",
                encoding="utf-8",
            )
            build(path / "train", path / "index")
            book = Index(path / "index")
            pairs = path / "pairs"
            observe(book, pairs)
            table = votes(book, pairs)
            omit = exclusions(book, table, [1, 1, 2, 3, 4, 4, 4, 6], {1, 4}, pairs)
            x, y, red, green, blue = book.encode(["x", "y", "red", "green", "blue"])
            direct, reverse = (x, y, red), (y, x, green)
            self.assertEqual(table[direct], Counter({green: 2, blue: 2}))
            self.assertIsNone(majority(table[direct]))
            self.assertEqual(majority(table[reverse]), red)
            self.assertEqual(omit[1][direct], Counter({green: 1}))
            self.assertIsNone(revised(table, omit[1])[reverse])
            self.assertEqual(revised(table, omit[4])[direct], green)
            base = {key: majority(c) for key, c in table.items()}
            source = Source(4, 0, x, y, (red, blue))
            self.assertEqual(predict(book, source, base, {}), ("red blue", "red blue"))
            patch = revised(table, omit[4])
            patch[(red, green, blue)] = red
            self.assertEqual(
                predict(book, source, base, patch), ("green blue", "green red")
            )
