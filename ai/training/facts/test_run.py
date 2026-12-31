"""Small checks of interval discovery, transfer and abstention."""
# ruff: file-ignore[pytest-unittest-assertion]  # Standard library tests.

from __future__ import annotations

import unittest

from ai.training.facts.run import Evidence, adjacent, learn, masses, winners


class AlignmentTest(unittest.TestCase):
    """Toy rows use invented towns and regions."""

    def test_intervals(self) -> None:
        """Names can vary in length. Both directions keep interior order."""
        row = masses("near Red Oak , the seat of West Land .")
        self.assertEqual(
            row, ["near", "Red Oak", ",", "the", "seat", "of", "West Land", "."]
        )
        self.assertEqual(
            list(adjacent(row, 1)), [((5, (",", "the", "seat", "of")), "West Land")]
        )
        self.assertEqual(
            list(adjacent(row, 6)), [((-5, (",", "the", "seat", "of")), "Red Oak")]
        )

    def test_transfer(self) -> None:
        """Withhold the query subject and discover an interval on the left."""
        training = [
            "Red Oak , the seat of West Land .",
            "Bay , the seat of Forest .",
            "the seat of Meadow is Hill or the seat of Meadow is Valley",
            "the seat of Meadow is Brook",
            "the is of the is of",
        ]
        direct, repeated, seeds, _ = learn(training, "the seat of", "is", {"Meadow"})
        self.assertEqual(seeds, {("West Land", "Red Oak"), ("Forest", "Bay")})
        self.assertEqual(set(direct["Meadow"]), {"Hill", "Valley", "Brook"})
        self.assertFalse(repeated)
        rows = [
            "Red Oak in West Land",
            "Bay in Forest",
            "Lime Hill in Meadow",
            "Meadow in Brook",
            "Hill , the seat of Meadow",
        ]
        data = Evidence()
        data.collect(rows, {"West Land", "Forest", "Meadow"}, {"seat"})
        self.assertNotIn("Hill", data.totals)
        scores = data.scores("Meadow", data.frequency(seeds), "seat")
        self.assertEqual(winners(scores["transfer"]), ["Lime Hill"])
        self.assertEqual(winners(scores["one_interval"]), ["Lime Hill"])
        self.assertEqual(winners(scores["reverse"]), ["Brook"])
        self.assertEqual(winners(scores["presence"]), ["Brook", "Lime Hill"])
        self.assertEqual(winners({}), [])
        data.collect(["Lime Hill , the seat of Meadow ."], {"Meadow"}, {"seat"})
        cue = data.scores("Meadow", data.frequency(seeds), "seat")
        self.assertEqual(winners(cue["role"]), ["Lime Hill"])
        self.assertFalse(cue["separate"])
        data.collect(["Meadow in Lime Hill"], {"Meadow"}, {"seat"})
        reversed_pair = data.scores("Meadow", data.frequency(seeds), "seat")
        self.assertFalse(reversed_pair["asymmetric"])
        self.assertEqual(winners(reversed_pair["transfer"]), ["Lime Hill"])

    def test_separate(self) -> None:
        """A role has independent support if any of its rows lacks X."""
        data = Evidence()
        data.collect(["Red Oak , the seat of New West Land ."], {"West Land"}, {"seat"})
        origins = data.roles[("seat", "Red Oak")][-3]
        self.assertIn("West Land", origins)
        data.collect(
            ["Red Oak , the seat of Meadow ."], {"West Land", "Meadow"}, {"seat"}
        )
        self.assertNotIn("West Land", origins)
        self.assertNotIn("Meadow", origins)
