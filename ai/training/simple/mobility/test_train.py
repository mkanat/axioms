# ruff: file-ignore[pytest-unittest-assertion]
"""Independent tiny examples for two changes of origin and exchange controls."""

from __future__ import annotations

import io
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import ClassVar, override

from ai.training.simple.mobility.train import (
    assignments,
    compiler,
    discover,
    encode,
    token_rows,
)

type Rows = list[tuple[str, str]]


class TestPlacement(unittest.TestCase):
    """Follow new placements, including several in which no placement should be learned."""

    program: ClassVar[Path]
    folder: Path

    @classmethod
    @override
    def setUpClass(cls) -> None:
        """Compile once without any downloads."""
        cls.program = compiler(Path(cls.enterClassContext(TemporaryDirectory())))

    @override
    def setUp(self) -> None:
        """Use fresh files for each example."""
        self.folder = Path(self.enterContext(TemporaryDirectory()))

    def table(
        self, rows: Rows, method: str = "paired"
    ) -> dict[tuple[str, str], tuple[int, int]]:
        """Read a table from two provided sets of rows."""
        with redirect_stdout(io.StringIO()):
            encode(
                (
                    (tuple(x.casefold().split()), tuple(y.casefold().split()))
                    for x, y in rows
                ),
                self.folder,
            )
            discover(self.program, self.folder, self.folder, method)
        answer = {}
        for line in (
            (self.folder / "exchanges.tsv").read_text(encoding="utf-8").splitlines()
        ):
            x, y, r, count = line.split("\t")
            answer[(x, y)] = (int(r), int(count))
        self.assertEqual(list(answer), sorted(answer))
        return answer

    def test_three_steps(self) -> None:
        """A third change of alignment requires the two previous correspondences."""
        seed = [
            ("our port in", "our harbor in"),
            ("a port on", "a harbor on"),
        ] * 3
        second = [
            ("a major port near", "a large harbor by"),
            ("this major port has", "this large harbor is"),
        ] * 3
        third = [
            ("a historic major district", "a old large borough"),
            ("our historic major site", "our old large area"),
        ] * 3
        table = self.table(seed + second + third)
        self.assertEqual(table[("port", "harbor")], (1, 6))
        self.assertEqual(table[("major", "large")], (2, 6))
        self.assertEqual(table[("historic", "old")], (3, 6))
        # Leave the other two steps present while removing the first.
        self.assertNotIn(("historic", "old"), self.table(second + third))
        self.assertNotIn(("historic", "old"), self.table(seed + third))
        self.assertNotIn(
            ("major", "large"), self.table(seed + second + third, "direct")
        )

    def test_disjoint(self) -> None:
        """Ten witnesses in one's own group cannot supply a new origin there."""
        rows = [
            ("a port near", "a haven near"),
            ("the port at", "the haven at"),
            ("the major port", "the large haven"),
            ("one major port", "one large haven"),
        ]
        blanks = ("", "")
        data = [row for pair in rows * 5 for row in [pair, blanks, blanks]]
        table = self.table(data)
        self.assertIn(("port", "haven"), table)
        self.assertNotIn(("major", "large"), table)

    def test_unequal_origins(self) -> None:
        """Align on a three-word Collection functioning like a single word."""
        first = [
            ("he takes part in music", "he joins music"),
            ("she takes part in races", "she joins races"),
        ] * 3
        second = [
            ("one takes part in the parade", "one joins our parade"),
            ("tim takes part in the band", "tim joins our band"),
        ] * 3
        table = self.table(first + second)
        self.assertEqual(table[("takes part in", "joins")], (1, 6))
        self.assertEqual(table[("the", "our")], (2, 6))

    def test_anchors_and_spelling(self) -> None:
        """The article count alone is insufficient. Repeated or copied phrases fail too."""
        self.assertFalse(self.table([("the sea of", "the lake of")] * 5))
        table = self.table(
            [
                ("sea of", "lake of"),
                ("sea is", "lake is"),
                ("the Sea", "the lake"),
                ("sea sea is", "lake is"),
                ("by sea or lake", "by lake or lake"),
                ("our sea", "our lake !"),
            ]
        )
        self.assertEqual(table[("sea", "lake")], (1, 3))
        self.assertNotIn(("!", "sea"), table)

    def test_no_common_words(self) -> None:
        """A common word inside an interval excludes the whole candidate."""
        rows = [
            ("the old port too", "the new port here"),
            ("my old port too", "my new port here"),
        ] * 2
        self.assertNotIn(("old port too", "new port here"), self.table(rows))

    def test_displaced_origins(self) -> None:
        """Looking across a neighbor and learning its exchange are distinct tests."""
        rows = [
            ("a historic pier at", "a old wharf at"),
            ("the historic station is", "the old railway is"),
            ("that historic street has", "that old road has"),
        ]
        self.assertNotIn(("historic", "old"), self.table(rows))
        self.assertEqual(self.table(rows, "skip1")[("historic", "old")], (2, 3))

    def test_omissions(self) -> None:
        """Apply exactly the same ordinary-row omissions in the key control."""
        folder = self.folder / "align"
        folder.mkdir()
        (folder / "train.pairs.tsv").write_text(
            "0\t1\t1\t1\t0\n1\t0\t1\t1\t1\n2\t-1\t0\t0\t0\n", encoding="utf-8"
        )
        self.assertEqual(assignments(self.folder, "mutual"), [1, 0, -1])
        self.assertEqual(assignments(self.folder, "matched"), [0, 1, -1])
        self.assertEqual(assignments(self.folder, "strict"), [-1, 0, -1])
        self.assertEqual(assignments(self.folder, "matched-strict"), [-1, 1, -1])
        self.assertEqual(assignments(self.folder, "wrong"), [0, 1, -1])

    def test_casefold(self) -> None:
        """Leave separate punctuation and blank input rows in place."""
        p = self.folder / "words"
        p.write_text("Weiß !\n\nHi\n", encoding="utf-8")
        self.assertEqual(list(token_rows(p)), [("weiss", "!"), (), ("hi",)])
