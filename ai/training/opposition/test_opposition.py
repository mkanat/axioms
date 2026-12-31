"""Check the distinction between co-occurrence, reversal and construction."""

# ruff: file-ignore[pytest-unittest-assertion]  # Standard library tests.

from __future__ import annotations

from collections import Counter
from unittest import TestCase
from unittest.mock import patch

from ai.training.opposition.construct import discover, proposals, triples
from ai.training.opposition.partners import additions, predictions
from ai.training.opposition.run import Evidence, outcomes
from ai.training.opposition.swaps import panel


class TestReversal(TestCase):
    """Use invented Masses so no English vocabulary is required."""

    def test_witnesses(self) -> None:
        """Repeated rows and endpoints separated by punctuation cannot force reversal."""
        e = Evidence()
        for doc, row in [("one", "x m y"), ("two", "x m y"), ("one", "y , x")]:
            e.observe(doc, row.split(), {"x", "y"})
        self.assertEqual(e.frames["x"], {("", "m"), (",", "")})
        self.assertEqual(e.ranks("x", "y")["repeated"][0], -1)
        self.assertEqual(e.ranks("x", "y")["reversal"][0], 0)
        e.observe("two", ["y", "m", "x"], {"x", "y"})
        self.assertEqual(e.ranks("x", "y")["independent"][0], -1)
        self.assertEqual(e.ranks("x", "y"), e.ranks("y", "x"))

    def test_same_document(self) -> None:
        """One row can reverse a pair, but independent evidence takes two sources."""
        e = Evidence()
        e.observe("one", ["x", "m", "y", "m", "x"], {"x", "y"})
        self.assertEqual(e.ranks("x", "y")["reversal"][0], -1)
        self.assertEqual(e.ranks("x", "y")["independent"][0], 0)
        self.assertEqual(outcomes(e, ("x", "y", "z", "w"))["reversal"], [0] * 8)

    def test_transfer(self) -> None:
        """Discover m/k on u/v. Use that alignment to propose one new order of x/y."""
        rows = ["u m v", "v m u", "v k u", "u k v", "x m y", "x k y", "y k x"]
        counts = Counter(t for row in rows for t in triples(row.split()))
        shared, individual = discover(set(counts))
        self.assertEqual(shared, {("k", "m"): 1})
        self.assertEqual(individual, {"k": 2, "m": 1})
        self.assertEqual(
            list(proposals(("k", "m"), counts)), [(("y", "m", "x"), "both", True)]
        )
        counts[("y", "m", "x")] += 1
        self.assertEqual(list(proposals(("k", "m"), counts)), [])

    def test_initial_letters(self) -> None:
        """Learn initial additions from either order without assuming specific letters."""
        train = additions(
            ("m", "k"),
            [
                ("food", "m", "zofood"),
                ("zofood", "k", "food"),
                ("late", "m", "xlate"),
                ("taste", "w", "xtaste"),
                ("snow", "k", "snowy"),
            ],
        )
        self.assertEqual(train, {"zo": {"food": {True, False}}, "x": {"late": {True}}})
        e = Evidence()
        for row in ["a food b", "a mood b", "g late d"]:
            e.observe("doc", row.split(), {"food", "mood", "late"})
        choices = predictions("mood", train, {"xmood"}, e)
        self.assertEqual(choices["both"], ["x"])
        self.assertEqual(choices["no lookup"], ["zo"])
        self.assertEqual(set(choices["support"]), {"zo", "x"})

    def test_exchange(self) -> None:
        """An edit exchanges only the two named endpoints within their source span."""
        rows = [("train00002", ["z", ".", "a", "x", "m", "y", "c", ".", "k"])]
        with patch("ai.training.opposition.swaps.rows", return_value=iter(rows)):
            sheet = panel({("x", "m", "y"): "same"})
        self.assertEqual(list(sheet.values()), [("same", "a x m y c .", "a y m x c .")])
