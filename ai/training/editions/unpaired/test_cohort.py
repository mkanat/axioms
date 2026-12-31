# ruff: file-ignore[pytest-unittest-assertion,pytest-unittest-raises-assertion]
"""Small closed examples for the separation of discovery, writing and evaluation."""

from __future__ import annotations

import io
import unittest
from collections import Counter
from contextlib import redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING
from unittest.mock import patch

from ai.training.corpus.editions.lookup import Ref, Row
from ai.training.editions.unpaired import cohort, prompts
from ai.training.editions.unpaired.controls import (
    DIRECT,
    Inventories,
    anonymous,
    exchange,
    load,
    nearby,
    shuffle,
)
from ai.training.editions.unpaired.recovery import Adjudicator, coverage
from ai.training.editions.unpaired.references import Truth, reference_pairs
from ai.training.editions.unpaired.report import Contrast, Reading, combined
from ai.training.editions.unpaired.transfer import Support, Texts

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.editions.unpaired.cohort import Words


def line(text: str) -> Words:
    """Turn the test examples into token tuples."""
    return tuple(text.split())


class Preparation(unittest.TestCase):
    """Vary the input order, fields and available addresses."""

    def test_independent(self) -> None:
        """Shuffle just the left inventory in the absence of editorial addresses."""
        with TemporaryDirectory() as tmp, redirect_stdout(io.StringIO()):
            root = Path(tmp)
            left = root / "train.bbe.txt"
            right = root / "train.ylt.txt"
            left.write_text(
                "Blue , now .\nÁdd .\nBLUE , now .\na !\n", encoding="utf-8"
            )
            right.write_text("Now .\nAfter .\nFoo .\nBar .\n", encoding="utf-8")
            with patch.object(cohort, "DEST", root):
                cohort.inputs("bbe-ylt", root)
                old = Inventories.open(root / "bbe-ylt")
                left.write_text(
                    "Ádd .\na !\nBLUE , now .\nBlue , now .\n", encoding="utf-8"
                )
                cohort.inputs("bbe-ylt", root)
                self.assertEqual(old, Inventories.open(root / "bbe-ylt"))
            self.assertEqual(
                old.left,
                list(map(line, ("a !", "blue , now .", "blue , now .", "ádd ."))),
            )
            self.assertEqual(old.right[0], line("after ."))

    def test_mask(self) -> None:
        """Select the same retained addresses by membership alone."""
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            fresh = root / "fresh"
            fresh.mkdir()
            (root / "train.ids").write_text(
                "GEN 1 1\nGEN 1 2\nGEN 1 3\n", encoding="utf-8"
            )
            (fresh / "train.ids").write_text("GEN 1 1\nGEN 1 3\n", encoding="utf-8")
            (root / "train.bbe.txt").write_text("Here\nOmit\nThere\n", encoding="utf-8")
            (fresh / "train.one.txt").write_text("Now\nThen\n", encoding="utf-8")
            with patch.object(cohort, "DEST", root), patch.object(cohort, "ROOT", root):
                rows = list(cohort.joined("one-bbe", "train"))
                self.assertEqual(
                    rows[-1],
                    Row(1, Ref("GEN", 1, 3), {"one": ("then",), "bbe": ("there",)}),
                )
                (fresh / "train.ids").write_text("GEN 1 1\nGEN 1 9\n", encoding="utf-8")
                with self.assertRaises(ValueError):
                    list(cohort.joined("one-bbe", "train"))

    def test_unknown_suffix(self) -> None:
        """Write even identical and terminal openings, with no hidden fields."""
        examples = [
            Row(i, Ref("EZR", 1, i + 1), {"a": line("two"), "b": line(s)})
            for i, s in enumerate(("a train", "a bus", "b"))
        ]
        expected = [(0, 0), (1, 0), (2, 0), (0, 1), (1, 1), (2, 1), (1, 2), (0, 2)]
        self.assertEqual(list(prompts.requests(examples, "a", "b")), expected)
        with (
            TemporaryDirectory() as tmp,
            patch.object(prompts, "joined", return_value=examples),
            redirect_stdout(io.StringIO()),
        ):
            root = Path(tmp)
            prompts.prepare("a-b", "dev", prompts.Exposure({1}, set()), root)
            requests = (
                (root / "a-b" / "requests.tsv").read_text(encoding="utf-8").splitlines()
            )
            self.assertEqual(
                requests,
                ["two\t"] * 3
                + ["two\ta"] * 2
                + ["two\tb", "two\ta bus", "two\ta train"],
            )
            self.assertEqual(
                (root / "a-b" / "positions.tsv")
                .read_text(encoding="utf-8")
                .splitlines()[1],
                "1\t0\t0\t0",
            )

    def test_exposure(self) -> None:
        """Project for overlap and keep punctuation for six-position novelty."""
        texts = {
            "train": ["before a b c d e f g h after", "red cat"],
            "dev": ["at a later stage this was new too"],
            "test": [
                "a , b c d e f g h",
                "red , cat",
                "at a later stage this was new too",
                "a b c d e f x y z",
            ],
        }

        def readings(split: str, *, pilot: bool) -> Iterator[tuple[int, Words]]:
            self.assertFalse(pilot)
            return enumerate(map(line, texts[split]))

        with patch.object(prompts, "inventory", readings):
            study = prompts.Exposure.build("test")
        self.assertEqual(study.blocked, {0, 1, 2})
        self.assertFalse(study.novel((), (), line("a b c d e f")))
        self.assertTrue(study.novel((), (), line("a , b c d e")))
        self.assertTrue(study.novel((), (), line("at a later stage this was")))
        self.assertFalse(
            study.novel(
                (), line("at a later stage this was"), line("at a later stage this was")
            )
        )
        self.assertFalse(
            study.novel(
                line("at a later stage this was"), (), line("at a later stage this was")
            )
        )
        self.assertFalse(study.novel((), (), line("red , cat")))


class PairTests(unittest.TestCase):
    """Check what each alteration holds fixed."""

    def test_margins(self) -> None:
        """Lose the association but keep both exact inventories, for odd and even n."""
        for n in range(2, 8):
            x: list[Words] = [(f"a{i}",) for i in range(n)]
            y = [(f"b{i}",) * (i + 1) for i in range(n)]
            paired = [(i, n - i - 1) for i in range(n)]
            for offered in (shuffle(paired, x, y), nearby(paired, y)):
                self.assertFalse(set(paired) & set(offered))
                self.assertEqual(sorted(i for i, _ in offered), list(range(n)))
                self.assertEqual(sorted(j for _, j in offered), list(range(n)))
            self.assertEqual(shuffle(paired, x, y), shuffle(paired[::-1], x, y))

    def test_reverse(self) -> None:
        """Use backward one-way choices for reverse writing and no external IDs."""
        x, y = [(a,) for a in "abc"], [(b,) for b in "xyz"]
        with TemporaryDirectory() as tmp, redirect_stdout(io.StringIO()):
            root = Path(tmp)
            base = root / "a-b"
            align = base / "align"
            align.mkdir(parents=True)
            (base / "left.txt").write_text("a\nb\nc\n", encoding="utf-8")
            (base / "right.txt").write_text("x\ny\nz\n", encoding="utf-8")
            diagonal = [(i, i) for i in range(3)]
            for name in (*DIRECT, "backward"):
                paired = {
                    "forward": [(0, 0), (1, 0)],
                    "backward": [(2, 0), (2, 1)],
                }.get(name, diagonal)
                ids = "".join(f"{i}\t{j}\n" for i, j in paired)
                texts = "".join(f"{x[i][0]}\t{y[j][0]}\n" for i, j in paired)
                (align / f"{name}.ids").write_text(ids, encoding="ascii")
                (align / f"{name}.tsv").write_text(texts, encoding="utf-8")
            anonymous("a-b", root)
            self.assertEqual(
                load(root / "b-a" / "slots" / "forward.ids"), [(0, 2), (1, 2)]
            )
            self.assertEqual(
                (root / "b-a" / "pairs" / "second.tsv").read_text(encoding="utf-8"),
                "x\ta\ny\tb\nz\tc\n",
            )

    def test_repaired(self) -> None:
        """Repair a selected set by keeping the source or by keeping the target."""
        data = Inventories([(w,) for w in "abcd"], [(w,) for w in "lmno"])
        truth = [(0, 1), (1, 3), (2, 0), (3, 2)]
        proposed = [(0, 1), (1, 0)]
        controls = dict(reference_pairs(data, proposed, truth))
        self.assertEqual(controls["verified"], [(0, 1)])
        self.assertEqual(controls["source"], [(0, 1), (1, 3)])
        self.assertEqual(controls["target"], [(0, 1), (2, 0)])
        self.assertEqual(len(controls["quota"]), len(proposed))
        self.assertLessEqual(set(controls["quota"]), set(truth))
        reverse = dict(
            reference_pairs(data.swap(), exchange(proposed), exchange(truth))
        )
        self.assertEqual(reverse["source"], exchange(controls["target"]))

    def test_duplicate(self) -> None:
        """Credit at most the multiplicity of a known duplicate text pairing."""
        data = Inventories([(w,) for w in "aabc"], [(w,) for w in "llmn"])
        truth = Truth(
            [Row(i, Ref("GEN", 1, i + 1), {}) for i in range(4)],
            list(range(4)),
            list(range(4)),
        )
        scorer = Adjudicator(data, truth)
        offered = [(0, 0), (1, 0), (0, 1), (2, 2), (3, 2)]
        score = scorer.counts(offered)
        self.assertEqual(score.hits, 1)
        self.assertEqual(score.ambiguous, 3)
        self.assertEqual(score.possible, 3)
        self.assertEqual(score.same_chapter, 1)
        self.assertEqual(
            coverage(scorer, truth.pairs(), offered), (4, 2, 1, 0, 1, 0, 0)
        )
        with self.assertRaises(ValueError):
            list(reference_pairs(data, [(0, 0)], truth.pairs()))


class ScoringTests(unittest.TestCase):
    """Check scoring rules independently of the large writing files."""

    def test_pooled(self) -> None:
        """Add gains within a book across directions before counting signs."""
        key = ("GEN", "six", "second", "first")

        def row(c: Contrast) -> Reading:
            c.check()
            return Reading(
                ("GEN",), Counter(), {key: c}, Counter({("first", "six"): 4})
            )

        data = [row(Contrast(10, 3, 1, 3, 1)), row(Contrast(11, 2, 4, 1, 3))]
        self.assertEqual(
            combined(data, "six", "second", "first"), (21, 5, 5, 4, 4, 8, 1, 1, 1, 0, 0)
        )
        with self.assertRaises(ValueError):
            Contrast(10, 3, 3, 3, 0).check()

    def test_transfer(self) -> None:
        """Count positions in corresponding passages only with exclusive spellings."""
        texts = Texts(
            {"a": {1, 2}, "b": {3}}, {"x": {1, 3}}, {"a": {1}, "b": {3}}, {"x": {1}}
        )
        self.assertEqual(
            texts.score({("a", "x"), ("b", "x"), ("c", "x")}), Support(3, 2, 2, 1, 1, 1)
        )


if __name__ == "__main__":
    unittest.main()
