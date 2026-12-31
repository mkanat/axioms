# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]
"""Exercise blind ballot checks and the complete second writing procedure."""

from __future__ import annotations

import unittest

from ai.training.lexicon.opposites.blind import Case
from ai.training.lexicon.opposites.continue_pairs import Count, Pattern, extensions
from ai.training.lexicon.opposites.double import replies
from ai.training.lexicon.opposites.readings import matches, rate_pair
from ai.training.lexicon.opposites.retie import Positions
from ai.training.lexicon.opposites.unseen import Compare, openings, pair
from ai.training.lexicon.opposites.write import Origin


class BlindTests(unittest.TestCase):
    """Preserve pairing and require complete assignments."""

    def test_paired(self) -> None:
        """Require both readers and count a joint-only agreement once."""
        a = Case("joint", 2, "never", "always", 1, 2)
        b = Case("control", 2, "never", "sometimes", 1, 2)
        d = {a: "AA", b: "AO"}
        rows = list(rate_pair("x", matches(d), d))
        self.assertEqual(rows[-2], "x joint alone 1 1 0 0 0 0 0 -")
        self.assertEqual(rows[-1], "x control alone 1 0 0 0 0 0 0 -")
        with self.assertRaises(KeyError):
            matches({a: "AA"})


class Origins(unittest.TestCase):
    """Verify transfer decisions without outside corpora."""

    def test_earlier(self) -> None:
        """Use the longest prior and permit another opening in the next position."""
        a = Pattern(3, 2, (1, 2), (9,))
        b = Pattern(5, 2, (2,), (9,))
        c = Pattern(7, 4, (1, 2), (9, 8))
        row = (1, 2, 3, 9, 8, 2, 7, 9)
        expected = [(4, (3, 3)), (5, (7, 3)), (8, (5, 7))]
        self.assertEqual(list(openings(row, {9: [a, b], 8: [c]})), expected)

    def test_extend(self) -> None:
        """Demand both the same earlier positions and more than half the observations."""
        a = Pattern(3, 2, (1, 2), (9,))
        b = Pattern(5, 4, (1, 2), (9, 8))
        c = Pattern(7, 4, (3, 2), (9, 8))
        m = {
            (3, 0): Count(8, 3, 1, 5),
            (5, 0): Count(2, 1, 3, 3),
            (7, 0): Count(2, 1, 3, 3),
        }
        self.assertEqual(extensions([a, b, c], m), {3: b})
        m[(3, 0)] = Count(8, 3, 1, 6)
        self.assertFalse(extensions([a, b, c], m))

    def test_origin(self) -> None:
        """Recognize a vote from a different interval or the opposite orientation."""
        p = Positions()
        p.joint[(3, 1)] = 2
        p.joint[(2, 3)] = 3
        p.marked[(3, 1, 2)] = 2
        p.same_gap[(3, 2, 2)] = 12
        p.same_gap[(3, 1, 2)] = 11
        p.origins[(5, 1)] = {3, 7}
        p.origins[(5, 2)] = {5, 3, 8}
        p.peers[3] = {7, 8}
        p.contrasts[3] = {7}
        result = p.select(Origin(5, 2, 0), 3, (1, 2))
        for method in (
            "suffix",
            "both",
            "reversed",
            "other",
            "origins",
            "peers",
            "eligible",
        ):
            self.assertEqual(result[method], 2, method)
        for method in ("ordered", "contrasts"):
            self.assertEqual(result[method], 1, method)

    def test_double(self) -> None:
        """Issue both tokens before observing any of the target."""
        method_names = (
            "visible last pool joint direction inside use suffix ordered other peers"
        )
        table: dict[str, int] = dict.fromkeys(method_names.split(), 7)
        table["ordered"] = 8
        self.assertEqual(replies((2, 3), 4, table, known=False)["hybrid"], (4, 8))
        self.assertEqual(replies((2, 3), 4, table, known=True)["hybrid"], (2, 3))
        self.assertEqual(replies((4, 3), 4, table, known=True)["hybrid"], (4, 8))
        self.assertEqual(pair(0, 0), 0)
        with self.assertRaisesRegex(ValueError, "past End"):
            pair(0, 1)

    def test_compare(self) -> None:
        """Cancel opposite changes in a single document and retain distinct prompts."""
        stats = Compare()
        stats.enter(7, (1, 2), 8, 8, (7, 8))
        stats.enter(7, (1, 3), 8, 7, (7, 6))
        self.assertEqual(list(stats.final()), [1, 2, 1, 1, 0, 0, 1, 1, 0, 0])
