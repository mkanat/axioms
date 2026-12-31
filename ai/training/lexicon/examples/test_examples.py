# ruff: file-ignore[pytest-unittest-assertion,pytest-unittest-raises-assertion]
"""Exercise the draw, controls, two-sided book observations and held continuations."""

from __future__ import annotations

import subprocess
import unittest
from array import array
from fractions import Fraction
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.lexicon.examples import (
    assess,
    audit,
    combine,
    compare,
    draw,
    panels,
    positions,
    predict,
    report,
    source,
)


class Questions(unittest.TestCase):
    """Use invented source material with explicit character positions."""

    def test_boundaries(self) -> None:
        """Reject substrings, repeated centers, incorrect case and invalid offsets."""
        row = draw.Source(
            1, "oak", 0, 1, "a", "example", "An oak is here.", "", "[[3,6]]"
        )
        use = draw.occurrence(row)
        self.assertEqual(
            use, draw.Use((1, 0, 1), "a", "", ("An", "oak", "is", "here", "."), 1)
        )
        for text in (
            "An oaken jug was here.",
            "An oak or an Oak.",
            "An Oak is here.",
            "An oak-tree is here.",
            "An oak is.",
        ):
            self.assertIsNone(draw.occurrence(row._replace(text=text)))
        self.assertIsNone(draw.occurrence(row._replace(offsets="[[3,7]]")))

    def test_draw(self) -> None:
        """Question order must preserve within-entry assignment after both reversals."""
        items = [
            draw.Use(
                (8, i, j), str(i), f"c{i}" if j else "", ("word", str(i), str(j)), 0
            )
            for i in (0, 1)
            for j in (0, 1)
        ]
        panel = draw.choose(items, "mixed")
        if panel is None:
            self.fail("expected a compatible panel")
        answer, shown = panel.present()
        self.assertEqual(shown[0].key[1], shown[2 + answer].key[1])
        self.assertEqual(shown[1].key[1], shown[3 - answer].key[1])
        self.assertEqual(list(draw.unique([panel, panel])), [panel])
        self.assertIsNone(
            draw.choose([x._replace(glosses="common") for x in items], "mixed")
        )
        self.assertIsNone(
            draw.choose(
                [x._replace(reference="same" if x.reference else "") for x in items],
                "mixed",
            )
        )

    def test_literal(self) -> None:
        """Do not accept quotation fragments or mismatched definition depth."""
        text = """==English==
===First===
# One
#: {{ux|en|A '''bold''' spot.}}
#* {{quote-web|en|passage=This '''one'''.|title=Test}}
## Two
#: {{ux|en|No.}}
##* {{quote-book|en|passage=Other.|passage=Ambiguous.}}
==Other==
# One
#: {{ux|en|No.}}"""
        self.assertEqual(
            list(source.numbered(text)),
            [
                (3, 4, "example", "A '''bold''' spot."),
                (3, 5, "quotation", "This '''one'''."),
            ],
        )

    def test_credit(self) -> None:
        """Test both reversals, a tie between companions and a tied ending."""
        key = assess.Key(
            1, "mixed", -1, 1, checked=True, source="agree", screen=True, strict=False
        )
        predictions = {
            "match": 0,
            "own": -1,
            "direct": 1,
            "donor0": 1,
            "donor1": -1,
            "sum0": 1,
            "sum1": 0,
        }
        match, ending = assess.score({"signed": -1}, predictions, key)
        self.assertEqual(report.credit(match["signed"]), 1.0)
        self.assertEqual(report.credit(ending["donor_actual"]), 0.0)
        self.assertEqual(report.credit(ending["sum_actual"]), 0.5)
        self.assertEqual(report.credit(ending["sum_other"]), 1.0)
        self.assertEqual(report.credit(ending["sum"]), 0.75)
        self.assertEqual(report.credit(ending["sum_random"]), 0.75)
        self.assertEqual(report.credit(ending["own"]), 0.0)
        _, swapped = assess.score({}, predictions, key._replace(offer=-1))
        self.assertEqual(report.credit(swapped["sum"]), 0.25)
        self.assertEqual(report.credit(swapped["own"]), 1.0)

    def test_source_ambiguity(self) -> None:
        """Do not infer an agreement from repeated source definitions."""
        labels = {1: {(14, 5)}, 2: {(14, 7)}, 3: {(14, 7)}, 4: {(14, 5)}}
        self.assertEqual(assess.markup(labels, 1, -1), "agree")
        self.assertEqual(assess.markup(labels, 1, 1), "swapped")
        labels[3].add((14, 6))
        self.assertEqual(assess.markup(labels, 1, 1), "partial")

    def test_independent_offsets(self) -> None:
        """Walk past the center on each side but never beyond a paragraph break."""
        words = array("I", [1, 0, 2, 3, 4, 5, 0, 1])
        self.assertEqual(list(audit.neighbors(words, 3)), [(-1, 4), (-2, 5), (1, 2)])

    def test_shift(self) -> None:
        """One exposure rank in either direction. The endpoint wraps around."""
        self.assertEqual(compare.shifted(1, 8, 4), Fraction(1, 3))
        self.assertEqual(compare.shifted(1, 4, 4), 0)
        self.assertEqual(compare.shifted(3, 14, 4), compare.shifted(14, 3, 4))
        self.assertEqual(compare.similarity(0, 0), 0)
        self.assertEqual(compare.similarity(3, 14), Fraction(1, 4))


FIRST = [[2, 65, 6], [3, 66, 7], [8, 8, 9], [2, 1, 7]]
LAST = [[4, 65, 6], [5, 66, 7], [8, 8, 9], [12, 13, 14, 15, 16, 17, 18, 19]]
EXCLUDED = [[2, 66, 7], [3, 65, 6]]


def book_data(folder: Path) -> None:
    """Build the smallest possible two-part corpus with a bit past the first 64."""
    n = 70
    labels = list(range(1, n + 1))
    (folder / "alpha.bin").write_bytes(bytes([0] + [1] * n))
    (folder / "exposure.bin").write_bytes(array("I", [0] + [1200] * n).tobytes())
    for name in ("rows", "origins", "alphabetic", "central", "cues"):
        panels.store(folder / (name + ".tsv"), labels)
    stream: array[int] = array("I", [0, 0])
    with (folder / "books.tsv").open("w", encoding="ascii") as output:
        for k, rows in enumerate((FIRST, EXCLUDED, LAST)):
            print(
                "doc" + str(k), len(rows), sum(map(len, rows)), int(k != 1), file=output
            )
            for row in rows:
                stream.extend([*row, 0])
    (folder / "text").write_bytes(stream.tobytes())
    binary = folder / "book_test"
    cpp = Path(__file__).with_name("collect.cpp")
    subprocess.run(
        ["g++", "-std=c++20", "-O1", "-Wall", "-Wextra", "-Werror", cpp, "-o", binary],
        check=True,
    )
    subprocess.run(
        [binary, folder, folder / "text", "1"], check=True, capture_output=True
    )
    combine.combine(folder)


def expected(rows: list[list[int]]) -> set[tuple[int, int, int]]:
    """Enumerate every pair within a single paragraph, without a sliding window."""
    return {
        (u, i - j, r)
        for row in rows
        for i, u in enumerate(row)
        for j, r in enumerate(row)
        if i - j in panels.FULL
    }


class Observations(unittest.TestCase):
    """Check every signed bit in four complete tables against a separate enumerator."""

    def test_signs_and_writing(self) -> None:
        """Confirm paragraph boundaries, exclusion, independent support and reversal."""
        with TemporaryDirectory() as temporary:
            path = Path(temporary)
            book_data(path)
            first = expected(FIRST)
            last = expected(LAST)
            for name, evidence in (
                ("early", first),
                ("late", last),
                ("matrix", first | last),
                ("shared", first & last),
            ):
                with positions.table(path, name) as t:
                    for u in t.row:
                        for i in panels.FULL:
                            self.assertEqual(
                                t.at(u, i),
                                sum(
                                    t.bit(r)
                                    for v, d, r in evidence
                                    if v == u and d == i
                                ),
                            )
            with positions.table(path, "matrix") as t:
                rows = tuple(((-1, u),) for u in (2, 3, 4, 5))
                case = positions.Case(1, 1, (6, 7), rows)
                self.assertEqual(
                    t.allowed(case) & sum(t.bit(w) for w in range(1, 8)), 0
                )
                result = compare.ending(t, case)
                self.assertEqual(
                    result,
                    {
                        "match": 1,
                        "own": 1,
                        "direct": 1,
                        "donor0": 1,
                        "donor1": -1,
                        "sum0": 1,
                        "sum1": 0,
                    },
                )
                switched = case._replace(offers=(7, 6))
                self.assertEqual(compare.ending(t, switched)["own"], -1)
                reversed_case = case._replace(uses=(*rows[:2], *reversed(rows[2:])))
                self.assertEqual(compare.ending(t, reversed_case)["match"], -1)
                self.assertEqual(compare.ending(t, reversed_case)["sum1"], -1)
                conflict = case._replace(uses=tuple(((-1, 2), (-2, 6)) for _ in rows))
                self.assertEqual(compare.cues(t, conflict)[1], ((), (), (), ()))
                self.assertEqual(set(compare.ending(t, conflict).values()), {0})
                self.assertEqual(
                    compare.passage(t, case._replace(offers=()))[0]["signed"], 1
                )
                with self.assertRaises(ValueError):
                    compare.ending(t, case._replace(uses=(((1, 2),), *rows[1:])))
            with (path / "prefix.tsv").open("w", encoding="ascii") as f:
                print(
                    1,
                    1,
                    6,
                    7,
                    *(w for u in (2, 3, 4, 5) for w in (0, 0, 0, 0, u)),
                    file=f,
                )
            predict.predict(path, "matrix", prefix=True)
            self.assertEqual(
                (path / "end.matrix.tsv")
                .read_text(encoding="ascii")
                .splitlines()[1]
                .split(),
                ["1", "1", "1", "1", "1", "-1", "1", "0"],
            )


if __name__ == "__main__":
    unittest.main()
