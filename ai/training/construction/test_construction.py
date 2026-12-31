"""Small controlled alignments that require no downloaded data."""

# ruff: file-ignore[pytest-unittest-assertion]  # Use standard library tests.

from __future__ import annotations

from unittest import TestCase

from ai.training.construction.engine import Evidence
from ai.training.construction.interval import Intervals
from ai.training.construction.pairs.check import near
from ai.training.construction.pairs.crossing import Across, positions
from ai.training.construction.pairs.generate import Rearrange
from ai.training.construction.pairs.unit import Collections, Side


def sample(*rows: str) -> Evidence:
    """Feed space-separated rows to the same signed-position index."""
    return Evidence((str(i), tuple(row.split())) for i, row in enumerate(rows))


class ConstructionTest(TestCase):
    """Check actual witnesses, signed offsets, direction and borrowing limits."""

    def test_positions(self) -> None:
        """The same neighbors in reverse give no immediate Mobility overlap."""
        bank = sample("a x b", "b y a", "a z b")
        self.assertEqual(bank.profiles["x"], {("a", 1), ("b", -1)})
        self.assertEqual(bank.compare("x", "y"), 0)
        self.assertEqual(bank.compare("x", "z"), 1)

    def test_pivot(self) -> None:
        """One or two requested words can yield the same free construction."""
        bank = sample("we saw his nose .", "in his red hat .")
        for request in [("his",), ("we", "hat"), ("hat", "we")]:
            selected = bank.choices(request)
            self.assertEqual(set(selected), {"mass", "both", "one", "plain"})
            for result in selected.values():
                self.assertEqual(result.text, "we saw his red hat.")
                self.assertEqual(bank.longest(result.words), 3)
        self.assertFalse(bank.choices(("missing",)))

    def test_ties(self) -> None:
        """Several witnesses for one output are distinct from a tie of outputs."""
        rows = ("we saw his nose .", "in his red hat .", "in his red hat .")
        tied: set[str] = set()
        sample(*rows).choices(("his",), tied)
        self.assertNotIn("mass", tied)
        sample(*rows, "in his soft shoes .").choices(("his",), tied)
        self.assertIn("mass", tied)

    def test_substring(self) -> None:
        """An unrelated third row can disqualify a proposed construction."""
        bank = sample(
            "we saw his nose .", "in his red hat .", "earlier , we saw his red car ."
        )
        self.assertFalse(bank.choices(("we", "hat")))

    def test_interval(self) -> None:
        """An outer row and an inner row supply an unseen combination."""
        bank = sample(
            "they plan to pass beyond the forest .",
            "we love to jump high enough beyond the gate .",
        )
        for request in [("high", "forest"), ("forest", "high")]:
            picks = Intervals(bank).choices(request)
            self.assertFalse(bank.seen_offset("high", "forest", 4))
            self.assertTrue(bank.seen_offset("high", "gate", 4))
            self.assertTrue(bank.seen_offset("gate", "high", -4))
            self.assertEqual(set(picks), {"inside", "transfer", "outside"})
            for pick in picks.values():
                self.assertEqual(
                    pick.text, "they plan to jump high enough beyond the forest."
                )
                self.assertEqual(len(pick.donor.inside) - len(pick.frame.inside), 2)
                self.assertEqual(bank.longest(pick.words), 6)

    def test_new_link(self) -> None:
        """Require an independent witness for the two shared positions."""
        first = "we saw bright clouds yesterday ."
        last = "i want green colors today ."
        bank = sample(first, last, "we saw green clouds today .")
        picks, counts = Rearrange(bank).choices("colors", "bright", set())
        self.assertEqual(counts, {"bright": (1, 1), "colors": (1, 0)})
        self.assertEqual(set(picks), {"loose", "linked", "middle"})
        for pick in picks.values():
            self.assertEqual(pick.text, "we saw bright colors today.")
            self.assertEqual(pick.sources, ("0", "2", "1"))
        self.assertFalse(bank.observed(("bright", "colors")))
        contaminated = sample(first, last, "we saw green clouds today bright .")
        options, _ = Rearrange(contaminated).choices("colors", "bright", set())
        self.assertEqual(set(options), {"loose"})

    def test_crossing(self) -> None:
        """Only positions relative to Start and the period survive this join."""
        bank = sample("we saw bright clouds yesterday .", "i want green colors today .")
        across = Across(bank)
        picks, _, _ = across.choose("bright", "colors", construct=True)
        self.assertEqual(set(picks), {"loose", "direction", "matrix", "alignment"})
        measures = across.evidence_at_join(
            picks["matrix"],
            "bright",
            positions(bank, "bright"),
            positions(bank, "colors"),
        )
        self.assertEqual(measures, ((1 / 3, 1 / 2), (0, 0)))

    def test_collection(self) -> None:
        """Replace one Mass with a pair whose boundary links were seen independently."""
        bank = sample(
            "we saw bright clouds yesterday .",
            "i want green colors today .",
            "we saw sunlight today .",
        )
        picks = Collections(bank).matched("bright", "colors", set())
        self.assertEqual(len(picks), 7)
        for pick in picks.values():
            self.assertEqual(pick.text, "we saw bright colors today.")
            self.assertEqual(pick.origin, "sunlight")
            self.assertEqual(pick.sources, ("0", "2", "1"))

    def test_columns(self) -> None:
        """All positions can be observed separately without one complete witness."""
        bank = sample("we saw bright clouds .", "many people find bright colors .")
        left = Side(bank, "bright", left=True)
        self.assertEqual(left.coverage(("find", "we", "<Start>")), 1)
        self.assertEqual(left.observed(("find", "we", "<Start>")), 1 / 3)

    def test_edit_screen(self) -> None:
        """Check substitutions, length changes and two simultaneous changes."""
        words = ("they", "saw", "colors")
        for edited in (
            words,
            ("they", "saw"),
            ("they", "saw", "bright", "colors"),
            ("they", "liked", "colors"),
        ):
            self.assertTrue(near(words, edited))
            self.assertTrue(near(edited, words))
        self.assertFalse(near(words, ("they", "liked", "bright", "colors")))
        self.assertFalse(near(words, ("she", "liked", "colors")))
