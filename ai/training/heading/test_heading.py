"""Verify signed movement, procedure boundaries and an end-to-end corpus fixture."""

# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]  # Standard library.

from __future__ import annotations

import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from ai.training.boundaries.run import Boundary, Span
from ai.training.heading import origin, prepare
from ai.training.heading.edges import apply
from ai.training.heading.lines import Positions, predict
from ai.training.heading.mirror import Proposal, Table, infer
from ai.training.heading.openings import trials
from ai.training.heading.predict import actions, rotate
from ai.training.heading.prepare import Placement, rules
from ai.training.heading.readings import Display, panels
from ai.training.heading.revision import revise
from ai.training.heading.same import Reading, compare
from ai.training.heading.sequence import chain
from ai.training.heading.writer import (
    DIRECT,
    END,
    LATER,
    LINE,
    RETURN,
    START,
    Aligned,
    Opening,
    Writer,
    best,
    compete,
    decide,
    substitute,
)


class Cases(unittest.TestCase):
    """Use literal counts and spellings to check edge conditions."""

    def test_columns(self) -> None:
        """Retain invisible target spellings and compare each spelling with End."""
        base = (0, 90, 35, 4, 30)
        self.assertEqual(best(base, LINE), (4, 30, 55, 0))
        self.assertEqual(decide(base), (START, 55, 90, 0))
        self.assertEqual(compete(base), (END, 35, 90, 0))
        table = Aligned(
            base, ((5, 25, 10, 8, 15), (6, 35, 5, 7, 15), (7, 21, 1, 9, 10))
        )
        self.assertEqual(table.choose(LINE), (7, 15, 30, 6))
        self.assertEqual(table.choose(LINE, 15), (8, 15, 15, 5))
        self.assertEqual(table.choose(LINE, 40), best(base, LINE))

    def test_movement(self) -> None:
        """Enforce a discovered interval at both ends, including failure."""
        lead = ("The", "Rose", "Bay", "is", "here")
        place = rules(Boundary("the", frozenset({"is"})), lead)
        self.assertEqual(place["edge"], Placement(Span(1, 3), from_end=True))
        self.assertEqual(apply("@-1 =was @-2", lead, place["edge"]), "Bay was Rose")
        self.assertEqual(apply("@-3", lead, place["edge"]), "")
        self.assertEqual(apply("@3", lead, place["start"]), "")
        self.assertEqual(apply("@0", lead, place["start"]), "")
        self.assertEqual(apply("=@2 == =A", lead, place["edge"]), "@2 = A")
        self.assertEqual(substitute("@2 =was @4", lead), "Bay was here")
        self.assertEqual(substitute("=As @5", lead), "")
        with self.assertRaises(ValueError):
            apply("@2", lead, place["edge"])

    def test_short_line(self) -> None:
        """Keep movement inside the right reference interval."""
        p = Positions(("The", "Green", "Bay", "is"), Span(1, 3), ("North", "Shore"))
        self.assertEqual(p.read("#0 @-1 =region"), "North Bay region")
        self.assertEqual(p.read("#0 @-1 =region", 1), "Shore Green region")
        self.assertEqual(p.read("@-3"), "")
        self.assertEqual(p.read("#2"), "")
        self.assertEqual(p.read("@4"), "")

    def test_rotation(self) -> None:
        """Prompts of distinct depth or prior spelling never exchange leads."""
        data = [
            (str(i), i, Opening((), (), h, n))
            for i, (h, n) in enumerate(((4, 1), (4, 2), (5, 1), (4, 1)))
        ]
        self.assertEqual(rotate(data), {0: 3, 1: 1, 2: 2, 3: 0})

    def test_mask(self) -> None:
        """Identical texts share one grade and readers see one variant per page."""
        data = [
            Display(str(i), i, "first", {"a": f"{i}x", "b": f"{i}y", "c": f"{i}x"})
            for i in range(15)
        ]
        for reader in ("a", "b"):
            groups = panels(data, reader)
            self.assertEqual(sum(map(len, groups.values())), 30)
            for lines in groups.values():
                self.assertEqual(
                    len(lines), len({s.split("\t")[1][:-1] for s in lines})
                )


def fixture(folder: Path) -> None:
    """Repeat one heading within each page and another on too few pages."""
    with (
        (folder / "train.pages").open("w", encoding="utf-8") as pages,
        (folder / "train.txt").open("w", encoding="utf-8") as text,
    ):
        total = 0
        suffix = " is a" + " to" * 15
        for i in range(1, 161):
            prefix = "River" if i <= 128 else "Bay"
            rows = [
                f"Name{i} is a {prefix} Origins",
                "",
                "Origins",
                f"Name{i} was made" + suffix,
                "After",
                "From a point" + suffix,
                "Origins",
                "The river flows" + suffix,
            ]
            if i < 32:
                rows.extend(["Rare", "A late row" + suffix] * 2)
            pages.write(f"{i}\t{total}\t{total + len(rows)}\tignored\n")
            text.write("\n".join(rows) + "\n")
            total += len(rows)


@unittest.skipUnless(shutil.which("g++"), "needs a C++20 compiler")
class Trained(unittest.TestCase):
    """Read small, complete training files through every compiled pass."""

    def test_training(self) -> None:
        """Check exact page, cue and positional counts, then change the suffix."""
        root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        fixture(root)
        with patch.object(prepare, "ARTICLES", root):
            prepare.build(root, root)
        w = Writer(root)
        h, a = w.codes["Origins"], w.codes["After"]
        self.assertNotIn("Rare", w.codes)
        self.assertIn("a River", w.cue_ids)
        self.assertNotIn("a Bay", w.cue_ids)
        self.assertEqual(w.align(DIRECT, START).base[1:5], (160, 0, h, 160))
        self.assertEqual(w.align(DIRECT, LATER).base[1:3], (542, 160))
        self.assertEqual(w.align(DIRECT, h).base[1:5], (160, 0, a, 160))
        self.assertEqual(w.align(RETURN, h).base[1:5], (160, 0, h, 160))
        self.assertEqual(w.align(DIRECT, a).base[1:5], (160, 0, h, 160))
        self.verify_visible(w)
        self.verify_mirror(root, w)
        self.verify_lines(root)

    @staticmethod
    def compile_pass(root: Path, name: str, *args: Path | str) -> None:
        """Run one of the supplementary C++ passes in the fixture."""
        exe = root / ("mk-" + name)
        subprocess.run(
            [
                "g++",
                "-std=c++20",
                "-Wall",
                "-Wextra",
                "-Werror",
                prepare.HERE / (name + ".cpp"),
                "-o",
                exe,
            ],
            check=True,
        )
        subprocess.run([exe, *(args or (root,))], check=True)

    def verify_lines(self, root: Path) -> None:
        """Move the shared final word of each lead onto the first line."""
        lines = root / "lines"
        lines.mkdir()
        (root / "edge").mkdir()
        (root / "edge" / "limits").write_bytes(bytes((0, 1, 1)) * 160)
        for item in ("heads.tsv", "cues.tsv", "mass.tsv"):
            shutil.copyfile(root / item, lines / item)
        self.compile_pass(root, "lines")
        subprocess.run([root / "count", lines], check=True)
        w = Writer(lines)
        p = w.context("Lake is a River Spring", [])
        responses = predict(w, p, Boundary("the", frozenset({"is"})))
        self.assertEqual(responses["literal"].answer, "Origins")
        self.assertEqual(responses["lead"].answer, "Spring")
        self.assertEqual(responses["lead"].shifted, "Lake")
        self.assertEqual(responses["edge"].answer, "Origins")
        self.verify_origins(root, p)

    def verify_origins(self, root: Path, prompt: Opening) -> None:
        """Align at a new heading by the position of the word used to write it."""
        table = root / "origin"
        lines = root / "lines"
        table.mkdir()
        for file in ("cues.tsv", "body1.tsv", "body2.tsv", "body3.tsv"):
            shutil.copyfile(lines / file, table / file)
        shutil.copyfile(lines / "heads.tsv", table / "body0.tsv")
        shutil.copyfile(lines / "body0.tsv", table / "heads.tsv")
        self.compile_pass(root, "origin", lines, table, "1")
        subprocess.run([root / "count", table], check=True)
        w = Writer(table)
        mark = Boundary("the", frozenset({"is"}))
        first = origin.predict(w, prompt.lead, "", 0, mark)
        self.assertEqual(first.literal, "Origins")
        self.assertEqual(first.answer, "Spring")
        later = origin.predict(w, prompt.lead, first.answer, 0, mark)
        self.assertEqual(later.prior, w.codes["@4"])
        self.assertEqual(later.answer, "After")

    def verify_mirror(self, root: Path, w: Writer) -> None:
        """Check two positions from one visible body and collapse repetitions by page."""
        self.compile_pass(root, "mirror")
        self.assertEqual(
            (root / "rare.tsv").read_text(encoding="utf-8"), "Rare\t31\t0\t0\n"
        )
        t = Table(root)
        h, a = w.codes["Origins"], w.codes["After"]
        body = ("is", "a")
        q = w.context("Lake is a River", [])
        reply = infer(w, t, q, body, ())
        self.assertEqual(reply["paired"], Proposal(h, a, a))
        q = w.context("Lake is a River", ["Origins"])
        cols = {r.origin: r for r in t.rows(q, w.origins(body))}
        self.assertEqual(cols[0].total, 542)
        self.assertEqual(cols[0].ends, 160)
        self.assertEqual(cols[h].total, 160)
        self.assertEqual(infer(w, t, q, body, ())["paired"], Proposal(a, h, h))
        self.assertEqual(compare(w, t, q, body)["here"], Reading(a, h, h, h))
        self.assertEqual(compare(w, t, q, ()), {})
        self.assertEqual(revise(w, t, q, {"empty": ()})["empty"], (a, h, False))

    def verify_visible(self, w: Writer) -> None:
        """Compare the same prompt with several outcomes and check exact movement."""
        lead = "Lake is a River"
        rows = [lead, "Unknown", " ".join(["there"] * 20)]
        first, last = trials(w, "1", rows, bytes(3))
        (other,) = trials(w, "2", [lead], bytes(1))
        self.assertEqual(first.prompt, other.prompt)
        self.assertEqual(last.prompt.prior, 0)
        self.assertEqual(last.outcome.line, "")
        self.assertEqual(w.complete(first.prompt).body, "Lake was made")
        self.assertEqual(
            chain(w, first.prompt, "linked"), ("Origins", "After", "Origins")
        )
        a = actions(w, first.prompt, first.prompt)
        self.assertEqual(a, actions(w, other.prompt, other.prompt))
        self.assertEqual(a["linked"], "Origins")
        self.assertEqual(a["new_triple"], "Lake was made")
        self.assertEqual(a["moved_rest"], "Lake was made")
        self.assertEqual(a["new_three"], "")


if __name__ == "__main__":
    unittest.main()
