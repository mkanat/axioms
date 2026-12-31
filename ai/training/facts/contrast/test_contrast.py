"""Check both searches, exclusion boundaries and the handling of tied pairs."""
# ruff: file-ignore[pytest-unittest-assertion]  # Standard library tests.

from __future__ import annotations

import unittest
from collections import Counter
from fractions import Fraction
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from ai.training.facts.contrast.coverage import inspect, screens
from ai.training.facts.contrast.positions import choose, frequency, report
from ai.training.facts.contrast.run import Place, places, study
from ai.training.facts.contrast.score import Case, alternatives, labels, tally
from ai.training.facts.encyclopedia import Projection
from ai.training.facts.run import TEMPLATE, Relation

if TYPE_CHECKING:
    from ai.training.facts.contrast.run import Predictions

ARTICLES = (
    "Port , the capital of Field .",
    "Dune is the largest city in Field .",
    "Port in Field . Dune in Field .",
    "Oak , the capital of Cliff .",
    "Bay is the largest city in Cliff .",
    "Oak in Cliff . Bay in Cliff .",
    "River in Cliff . Mint is the capital .",
    "Oak is the capital . near CLIFF .",
    "Bay is the largest city . near cliff .",
    "the the the of of of of of is is is is city city city city in city in .",
)


def example(*, article: bool, witness: bool = False) -> tuple[Predictions, Predictions]:
    """One query and its different city, plus a single discovery pair per cue."""
    with TemporaryDirectory() as tmp:
        folder = Path(tmp)
        source = folder / "train.txt"
        extra = ["Oak is the capital ."] if witness else []
        source.write_text("\n".join([*ARTICLES, *extra]) + "\n", encoding="utf-8")
        [(_, left, right)] = study(source, ["Cliff"], folder, article=article)
        return left, right


class ContrastTest(unittest.TestCase):
    """Test on previously supplied prompts and invented evidence only."""

    def test_panel(self) -> None:
        """The two independent readers must produce the same 55 origins."""
        self.assertEqual([x.name for x in places()], [x for x, _, _ in labels()])
        self.assertEqual(
            Counter(p.group for p in places()),
            {"state": 32, "province": 5, "other": 18},
        )

    def test_screen(self) -> None:
        """One distant cue can block transfer, one distant origin can block a role."""
        a, b = example(article=False)
        c, d = example(article=True)
        self.assertEqual(a["transfer"], ["Bay", "Oak", "River"])
        self.assertEqual(c["transfer"], ["Bay", "Oak"])
        self.assertEqual((a["separate"], b["separate"]), (["Oak"], ["Bay"]))
        self.assertEqual((c["separate"], d["separate"]), ([], []))
        self.assertEqual((c["role"], d["role"]), (["Oak"], ["Bay"]))
        self.assertEqual(c["discovered"], a["discovered"])
        self.assertEqual(d["discovered"], b["discovered"])
        e, f = example(article=True, witness=True)
        self.assertEqual((e["separate"], f["separate"]), (["Oak"], []))

    def test_swap(self) -> None:
        """A cue swap changes both answers while the interval lists are equal."""
        choices = alternatives(*example(article=False))
        self.assertEqual(choices["role"], (["Oak"], ["Bay"]))
        self.assertEqual(choices["other_role"], (["Bay"], ["Oak"]))
        self.assertEqual(choices["role/capital_cue"], (["Oak"], ["Oak"]))
        self.assertEqual(choices["role/largest_cue"], (["Bay"], ["Bay"]))
        self.assertEqual(choices["role/capital_intervals"], choices["role"])
        self.assertEqual(choices["role/largest_intervals"], choices["role"])

    def test_possessive(self) -> None:
        """A possessive is a separate token spelling in the prepared text."""
        articles = (
            "Oak is the capital . Near West Cliff's hills .",
            "Bay is the capital of West Cliff\u2019s neighbour .",
            "Grove is the capital of West Clifford .",
        )
        local, strict = screens(articles, {"West Cliff"}, {"capital"})
        for city in ("Oak", "Bay"):
            self.assertEqual(local.roles[("capital", city)][-3], set())
            self.assertEqual(strict.roles[("capital", city)][-3], {"West Cliff"})
        self.assertEqual(strict.roles[("capital", "Grove")][-3], set())

    def test_credit(self) -> None:
        """Fractional single answers can never earn an exact pair."""
        choices = alternatives(*example(article=False))
        trial = Case(Place("Cliff", "other"), "Oak", "Bay", choices)
        self.assertFalse(trial.unsupported())
        counts = tally([trial], "transfer")
        self.assertEqual(counts["crossed"], Fraction(2, 3))
        self.assertEqual(counts["capital"], Fraction(1, 3))
        self.assertEqual(counts["both"], 0)
        self.assertEqual(tally([trial], "role")["gain"], 1)
        self.assertEqual(tally([trial], "other_role")["flipped"], 1)

    def test_repetition(self) -> None:
        """One vote per segment regardless of repeated names or repeated cues."""
        lines = ["Oak is the capital and Oak was the capital . Oak near the capital ."]
        self.assertEqual(frequency(lines, {"capital"}), {("capital", "Oak"): 2})
        methods = {"role": (["Oak"], ["Bay"]), "segments": (["Bay"], ["Bay"])}
        trial = Case(Place("Cliff", "other"), "Oak", "Bay", methods)
        self.assertEqual(tally([trial], "segments", baseline="role")["loss"], 1)
        report([trial])

    def test_distinct_positions(self) -> None:
        """Two signs in one segment can beat many witnesses at a single offset."""
        lines = [
            "Port , the capital of Field .",
            "Port in Field .",
            "Oak in Cliff .",
            "Bay in Cliff .",
            "Bay in the capital is in Bay .",
            *(["Oak , the capital of Cliff ."] * 12),
            "the of is " * 20 + ".",
        ]
        with TemporaryDirectory() as tmp:
            folder = Path(tmp)
            source = folder / "train.txt"
            source.write_text("\n".join(lines) + "\n", encoding="utf-8")
            table = Projection(source, folder, {"Cliff"}, ends=True)
            order = Relation.discover(lines, TEMPLATE, ["Cliff"])
            table.gather([order])
            counts = frequency(lines, {order.cue})
            [answer] = choose(table, ["Cliff"], order, counts)
        self.assertEqual(answer["role"], ["Bay"])
        self.assertEqual(answer["unsigned"], ["Bay", "Oak"])
        self.assertEqual(answer["segments"], ["Oak"])
        self.assertEqual(answer["capped"], ["Oak"])

    def test_candidate(self) -> None:
        """An eligible name can lose a selection when position counts disappear."""
        values = {"Oak": Fraction(1), "Bay": Fraction(2)}
        roles = {"Oak": Fraction(3), "Bay": Fraction(2)}
        scores = {"presence": values, "transfer": values, "role": roles, "separate": {}}
        row = inspect(scores, {"Oak": 1, "Bay": 9}, "Oak")
        self.assertTrue(row.eligible["role/any"])
        self.assertFalse(row.eligible["separate"])
        self.assertEqual(row.winners["role/any"], ["Bay"])
        self.assertEqual(row.winners["role/scaled"], ["Oak"])
        self.assertEqual(row.winners["role"], ["Oak"])
