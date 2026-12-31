"""Check replay against the original table using invented places."""
# ruff: file-ignore[pytest-unittest-assertion]  # Standard library tests.

from __future__ import annotations

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.facts.encyclopedia import WORK, Projection, gaps, segments, support
from ai.training.facts.orders import split_counts, strongest
from ai.training.facts.overlap import compare, sample
from ai.training.facts.run import CONTRAST, TEMPLATE, Evidence, Relation

ARTICLES = [
    ("Meadow", "the capital of Meadow is Pond ."),
    ("Lime Hill", "Lime Hill , the capital of Meadow ."),
    ("About Meadow", "Lime Hill in Meadow ."),
    ("Mercury", "Lime Hill in Mercury ."),
    ("Delta", "Red Oak , the capital of West Land ."),
    ("Gamma", "Bay , the capital of Forest ."),
    ("Epsilon", "Red Oak in West Land ."),
    ("Zeta", "Bay in Forest ."),
    ("Eta", "Red Oak , the largest city in West Land ."),
    ("Zinc", "largest capital in Lime Hill ."),
    ("Argon", "Alder in Meadow and Meadow in Alder ."),
    ("Iota", "the the the of of of of is is is is city city in city in ."),
]


class ProjectionTest(unittest.TestCase):
    """Exercise title exclusion, complete totals and unrelated seed pairs."""

    def test_ends(self) -> None:
        """Literal punctuation cuts a repeated cross-boundary alignment."""
        self.assertEqual(
            list(segments("A.B . B ! C ? D")),
            ["A.B .\n", "B !\n", "C ?\n", "D\n"],
        )
        leads = [
            "the capital of North . It slopes",
            "the capital of South . It shines",
            "Oak , the capital of West",
        ]
        split = [s for lead in leads for s in segments(lead)]
        self.assertEqual(
            Relation.discover(leads, TEMPLATE, []).seeds,
            {("North", "It"), ("South", "It")},
        )
        self.assertEqual(
            Relation.discover(split, TEMPLATE, []).seeds, {("West", "Oak")}
        )

    def test_gaps(self) -> None:
        """The trace can reveal an intervening word absent from the prompt."""
        self.assertEqual(
            gaps(
                ["the seat of West Land", "the seat of near West Land"],
                "The seat of [] is",
                "West Land",
            ),
            {(): 1, ("near",): 1},
        )

    def test_support(self) -> None:
        """A segment can omit X when the rest of the article still names it."""
        rows = [
            "Red Oak is the seat . near New West Land .",
            "Bay is the seat .",
            "Hill is the seat of Meadow .",
        ]
        answers = {"West Land": "Red Oak", "Forest": "Bay", "Meadow": "Hill"}
        self.assertEqual(
            support(rows, answers, "seat"), ({"West Land", "Forest"}, {"Forest"})
        )

    def test_order_count(self) -> None:
        """A repeated pair contributes one vote despite many occurrences."""
        cross = (2, (".",))
        local = (-2, ("in",))
        self.assertEqual(
            strongest(
                [
                    (cross, ("Forest", "It")),
                    (cross, ("Forest", "It")),
                    (cross, ("Forest", "It")),
                    (cross, ("Meadow", "It")),
                    (local, ("West", "Bay")),
                    (local, ("East", "Fen")),
                ],
                {"Meadow"},
            ),
            [(local, 2, 2), (cross, 1, 3)],
        )

    def test_merging(self) -> None:
        """A pair shared by parts loses one vote on union."""
        local = (-2, ("in",))
        first = (0, local, ("West", "Bay"))
        second = (7, local, ("West", "Bay"))
        self.assertEqual(split_counts([first, second], set(), 2), [(local, 2, 2, 2)])
        self.assertEqual(split_counts([first, second], set(), 1), [(local, 1, 1, 2)])

    def test_overlap(self) -> None:
        """Match by ID across reordered files and require a whole-token prefix."""
        WORK.mkdir(parents=True, exist_ok=True)
        with TemporaryDirectory(dir=WORK) as folder:
            left = Path(folder) / "left.txt"
            right = Path(folder) / "right.txt"
            left.with_suffix(".ids").write_bytes(b"12\n9\n18\n3\n")
            left.write_bytes(b"Maple\nNorth Town\nNew\nValley\n")
            right.with_suffix(".ids").write_bytes(b"18\n9\n22\n12\n")
            right.write_bytes(b"Newer\nNorth Town\nValley\nMaple Hill\n")
            self.assertEqual(compare(left, right), (3, 1, 1))
            right.with_suffix(".titles").write_bytes(b"X\nY\nZ\nW\n")
            sample(left, right, Path(folder))
            self.assertEqual((Path(folder) / "absent.ids").read_bytes(), b"22\n")
            self.assertEqual((Path(folder) / "absent.txt").read_bytes(), b"Valley\n")
            self.assertEqual((Path(folder) / "shared.ids").read_bytes(), b"9\n")
            self.assertEqual((Path(folder) / "shared.titles").read_bytes(), b"Y\n")

    def test_equivalence(self) -> None:
        """Full and projected predictions agree for all candidates and controls."""
        WORK.mkdir(parents=True, exist_ok=True)
        with TemporaryDirectory(dir=WORK) as folder:
            root = Path(folder)
            source = root / "train.txt"
            source.write_text("".join(s + "\n" for _, s in ARTICLES), encoding="utf-8")
            source.with_suffix(".titles").write_text(
                "".join(t + "\n" for t, _ in ARTICLES), encoding="utf-8"
            )
            for drop in (False, True):
                table = Projection(source, root, {"Meadow"}, drop)
                expected = [s + "\n" for _, s in ARTICLES[2 if drop else 0 :]]
                self.assertEqual(list(table.rows()), expected)
                target = Relation.discover(table.rows(), TEMPLATE, ["Meadow"])
                control = Relation.discover(table.rows(), CONTRAST, ["Meadow"])
                self.assertEqual(
                    table.discover([TEMPLATE, CONTRAST], [["Meadow"]]),
                    [[target], [control]],
                )
                table.gather([target, control])
                full = Evidence()
                full.collect(
                    expected,
                    {"Meadow", "West Land", "Forest"},
                    {target.cue, control.cue},
                )
                for relation in (target, control):
                    self.assertEqual(relation.weights, full.frequency(relation.seeds))
                self.assertEqual(table.data.totals["Lime Hill"], 2)
                self.assertEqual(
                    dict(table.predict(["Meadow"], target, control)),
                    {"Meadow": target.predict("Meadow", full, control)},
                )
