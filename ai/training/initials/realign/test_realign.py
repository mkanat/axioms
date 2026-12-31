"""Check exhaustive paths, reciprocal counts and future-blind output decisions."""

# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]  # Use only unittest.

from __future__ import annotations

import io
import unittest
from collections import Counter, defaultdict
from contextlib import redirect_stdout
from itertools import combinations, product
from unittest.mock import patch

from ai.training.initials.collect import compress, positions
from ai.training.initials.realign import learn
from ai.training.initials.realign.assess import agreement, digits
from ai.training.initials.realign.grid import Grid, base, leftmost, reverse_shape
from ai.training.initials.realign.inverse import qualifies, writable
from ai.training.initials.realign.panel import Vote, validate
from ai.training.initials.realign.paths import Uses, paths
from ai.training.initials.realign.writing import Gate, Generated, propose, winners
from ai.training.initials.write import Choice

OFFICE = ("Office", "of", "Scientific", "Research", "and", "Development")


class TestPositions(unittest.TestCase):
    """Compare the search procedure against exhaustive unguided word subsets."""

    def test_all(self) -> None:
        """Check that every contributing word is possible in exactly the right places."""
        for n in range(2, 7):
            for words in product(("A", "b", "."), repeat=n):
                forms: dict[str, list[str]] = defaultdict(list)
                for size in range(1, n):
                    for which in combinations(range(n - 1), size):
                        bits = (
                            "".join("1" if i in which else "0" for i in range(n - 1))
                            + "1"
                        )
                        shortened = bits.lstrip("0")
                        label = compress(words, shortened)
                        if label:
                            forms[label].append(shortened)
                for label, legal in forms.items():
                    options = paths(words, label)
                    self.assertCountEqual(legal, options)
                    self.assertEqual(positions(words, label), options[0])
                    self.assertEqual(legal[0], leftmost(options))

    def test_example(self) -> None:
        """Keep the two origins separate despite their letter agreement."""
        self.assertEqual(paths(OFFICE, "OSRD"), ("11101", "101101"))
        self.assertEqual(digits("101101"), "4679")
        answers = base(OFFICE, paths(OFFICE, "OSRD"), {"of"})
        self.assertEqual(answers["near"], "11101")
        for key in ("far", "of", "keep", "caps", "both"):
            self.assertEqual(answers[key], "101101")

    def test_limit(self) -> None:
        """Require the immediate final token and at most ten tokens in total."""
        self.assertEqual(paths(("A", *("x",) * 9, "B"), "AB"), ())
        self.assertEqual(paths(("A", *("x",) * 8, "B"), "AB"), ("1000000001",))
        self.assertEqual(paths(("A", "B", "the"), "AB"), ())
        self.assertFalse(qualifies("AB", "the Alpha Beta"))
        self.assertTrue(qualifies("AB", "Alpha and Beta"))
        self.assertEqual(writable("Alpha ( Beta"), "")

    def test_columns(self) -> None:
        """Use the longest attested column with a legal response before shorter ones."""
        table = Grid(
            Counter({("lUsU", "111"): 50, ("lUsU", "101"): 1, ("UUsU", "11"): 40})
        )
        self.assertEqual(table.decide("lUsU", ("11", "101")), "101")
        self.assertEqual(table.decide(".UsU", ("11", "101")), "11")
        self.assertEqual(table.decide(".UsU", ("101", "11"), exact=True), "101")
        self.assertEqual(table.decide("lUsU", ("1001", "1101")), "1001")
        self.assertEqual(reverse_shape("__UlsU.l"), "__.UslUl")
        self.assertEqual(reverse_shape("_______l"), "_______l")

    def test_marks(self) -> None:
        """Use only interior tokens, ten omissions and a strict majority."""
        tally = Uses()
        for _ in range(9):
            tally.add(OFFICE, "101101")
        self.assertFalse(tally.markers())
        tally.add(OFFICE, "101101")
        self.assertEqual(tally.markers(), {"of", "and"})
        self.assertFalse(tally.taken["Office"])
        self.assertFalse(tally.taken["Development"])
        for _ in range(10):
            tally.add(OFFICE, "111111")
        self.assertFalse(tally.markers())


class TestRecount(unittest.TestCase):
    """Check a deterministic two-cycle, and separately the continuation switches."""

    def test_cycle(self) -> None:
        """Force two opposite article groups each to copy the other's previous choice."""
        mask = ("11", "101")
        key = "_____UUU"
        rows = [learn.Item(i, mask, key, key, key, key, key) for i in range(4)]
        a = Counter({(key, "101"): 1})
        b = Counter({(key, "11"): 1})
        with patch.object(learn, "add_votes") as save, redirect_stdout(io.StringIO()):
            learn.classify(rows, {"01": a, "23": b, "single": a + b})
        assignments = {c.args[3]: c.args[1] for c in save.call_args_list}
        self.assertEqual(assignments["once"], bytes(4))
        self.assertEqual(assignments["cross"], bytes([0, 0, 1, 1]))
        self.assertEqual(assignments["later"], assignments["cross"])
        self.assertEqual(assignments["previous"], bytes([1, 1, 0, 0]))
        self.assertEqual(a.total() + b.total(), 2)

    def test_output(self) -> None:
        """Keep the opening denominator separate from total supported assignments."""
        row = winners(Counter({("UUsU", "11"): 2, ("UUsU", "101"): 2}))["UUsU"]
        self.assertEqual(row, Choice(4, 2, "101"))
        z = Gate(Choice(5, 1, "value"), allowed=True)
        pair = Gate(Choice(6, 1, "value here"), allowed=False)
        proposal = propose(("Alpha", "and", "Beta"), row, 10, z, pair)
        self.assertEqual(
            proposal,
            Generated(
                "AB", first=False, first_checked=False, pair=True, pair_checked=False
            ),
        )
        self.assertEqual(proposal, Generated.parse(proposal.compact()))
        self.assertEqual(
            proposal.outputs("x", "x y", old=True),
            ("AB", "x", "x", "AB )", "x y", "AB )"),
        )
        self.assertEqual(
            propose((), row, 10, z, pair),
            Generated(
                "", first=False, first_checked=False, pair=False, pair_checked=False
            ),
        )

    def test_reading(self) -> None:
        """Retain disagreements, negatives and definite non-final choices."""
        display = "01\t6:The 7:Academic 8:Board 9:Branch\t( AB )\t"
        self.assertEqual(validate(display, "01 6 78", 1), Vote("6", "78"))
        self.assertEqual(validate(display, "01 - ?", 1), Vote("-", "?"))
        with self.assertRaises(ValueError):
            validate(display, "01 7 89", 1)
        self.assertEqual(agreement("-", "?"), "flags")
        self.assertEqual(agreement("7", "6"), "disagree")
        self.assertEqual(agreement("7", "7"), "both")


if __name__ == "__main__":
    unittest.main()
