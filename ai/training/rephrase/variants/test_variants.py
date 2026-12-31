"""Check omission, alignment of spellings, controls and placement of rewrites."""
# ruff: file-ignore[pytest-unittest-assertion]  # Standard library tests.

from __future__ import annotations

import unittest
from collections import Counter
from fractions import Fraction
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from ai.training.rephrase.variants import collect
from ai.training.rephrase.variants.check import EMPTY, Row, direction, position
from ai.training.rephrase.variants.collect import Counts, eligible
from ai.training.rephrase.variants.panel import passages
from ai.training.rephrase.variants.placement import Row as Passage
from ai.training.rephrase.variants.placement import answers
from ai.training.rephrase.variants.variants import (
    RULES,
    Evidence,
    Table,
    aligned,
    best,
    open_edits,
    related,
    rotations,
)


def winners(table: Table, x: str) -> dict[str, str]:
    """Apply each score to the same list of options."""
    return dict(zip(RULES, (w for w, _ in best(table.offers(x))), strict=True))


class Partitions(unittest.TestCase):
    """Exercise discovery, ranking and the two forms of scoring."""

    def test_held_text(self) -> None:
        """Omit the complete group before counting witnesses or exposures."""
        lines = [
            f"{who} should {action} the group .\n"
            for who in ("We", "They", "You", "All")
            for action in ("call", "help")
        ]
        with (
            TemporaryDirectory() as directory,
            patch.object(collect, "DATA", Path(directory)),
        ):
            (Path(directory) / "train.txt").write_text("".join(lines), encoding="utf-8")
            groups = bytes([0, 0, 1, 1, 2, 2, 3, 3])
            pairs = list(collect.build(groups, 3))
        self.assertEqual(len(pairs), 1)
        self.assertEqual(pairs[0].frames, 3)
        self.assertEqual((pairs[0].first, pairs[0].second), (3, 3))

    def test_eligibility(self) -> None:
        """Require genuinely different beginnings and alphabetic words."""
        self.assertTrue(eligible("halted", "stopped"))
        self.assertFalse(eligible("talk", "talked"))
        self.assertFalse(eligible("do", "make"))
        self.assertFalse(eligible("can't", "cannot"))

    def test_family(self) -> None:
        """Check direction, extent and final-letter conditions."""
        self.assertTrue(related("allow", "allowed"))
        self.assertTrue(related("permitted", "permit"))
        self.assertFalse(related("run", "runningly"))
        self.assertFalse(related("fool", "food"))
        self.assertFalse(related("catalogue", "catch"))
        self.assertTrue(aligned("allowed", "permitted", "allow", "permit"))
        self.assertTrue(aligned("permit", "allow", "permitted", "allowed"))
        self.assertFalse(aligned("permit", "allowed", "permitted", "allow"))
        self.assertFalse(aligned("permit", "allow", "permitted", "allowing"))

    def test_parallel(self) -> None:
        """Check a close decision, supporter direction and the rotation control."""
        rules = Table(
            [
                ("allowed", "permitted", Counts(7, 57, 0)),
                ("permitted", "required", Counts(8, 58, 0)),
                ("allow", "permit", Counts(4, 44, 0)),
            ]
        )
        take = winners(rules, "permitted")
        self.assertEqual(take["coverage"], "required")
        self.assertEqual(take["parallel"], "allowed")
        self.assertEqual(take["bounded"], "allowed")
        self.assertEqual(rotations(rules.offers("permitted")), Counter(required=1))
        self.assertEqual(rotations(rules.offers("permit")), Counter(allow=1))

    def test_distractor(self) -> None:
        """A similar Mass alone can suggest a false relationship."""
        table = Table(
            [
                ("here", "these", Counts(3, 303, 0)),
                ("these", "those", Counts(15, 315, 0)),
                ("her", "them", Counts(9, 99, 0)),
            ]
        )
        take = winners(table, "these")
        self.assertEqual(take["parallel"], "here")
        self.assertEqual(take["bounded"], "those")

    def test_together(self) -> None:
        """Spend one frame per co-use, never allowing negative support."""
        item = Evidence.make("mother", "father", Counts(3, 103, 5))
        self.assertEqual(item.coverage, Fraction(3, 100))
        self.assertEqual(item.apart, 0)
        self.assertEqual(
            Evidence.make("mom", "mother", Counts(4, 104, 1)).apart, Fraction(3, 100)
        )

    def test_open(self) -> None:
        """An unrestricted decision can leave the reference position unchanged."""
        rules = {
            "sit": (("stand", 1),) * len(RULES),
            "eat": (("drink", 2),) * len(RULES),
        }
        self.assertEqual(
            open_edits("Sit and eat and eat .", rules), ("2/drink",) * len(RULES)
        )
        self.assertEqual(open_edits("Rest .", rules), EMPTY)
        src = Row("9", "A", ("sit", "and", "eat", "."), ("2/drink",) * len(RULES))
        dst = Row("9", "B", ("stand", "and", "eat", "."), EMPTY)
        trial = direction(
            src, dst, 0, (rules, {"sit": {"stand": 1}}), {("sit", "stand")}
        )
        self.assertTrue(trial.separate)
        self.assertEqual(trial.given[1], trial.y)
        self.assertNotEqual(trial.free[1], trial.target)

    def test_recombination(self) -> None:
        """Use the new occupant of the earlier site even after a site switch."""
        rules: dict[str, tuple[tuple[str, int], ...]] = {
            "sit": (("stand", 3),) * 2 + (("rest", 4),) * 4,
            "eat": (("sip", 2),) * 2 + (("drink", 5),) * 4,
        }
        words = ("sit", "and", "eat")
        chosen = answers(words, rules)
        self.assertEqual(chosen[:3], ("0/stand", "0/rest", "2/drink"))
        row = Passage("0", words, chosen)
        self.assertEqual(row.display(1), "sit and eat\trest and eat")
        self.assertEqual(row.display(2), "sit and eat\tsit and drink")
        self.assertEqual(answers(words, {}), EMPTY)

    def test_reference(self) -> None:
        """Reject a second changed position, even one changed punctuation mark."""
        self.assertEqual(position(("they", "stop", "."), ("they", "halt", ".")), 1)
        self.assertIsNone(position(("they", "stop", "."), ("they", "halt", "!")))
        self.assertIsNone(position(("stop",), ("stop", "now")))
        self.assertIsNone(position(("stop",), ("stopped",)))

    def test_passages(self) -> None:
        """Keep a closing quote and drop the unfinished tail."""
        self.assertEqual(
            list(passages('" yes ! " can we ? more')),
            [('"', "yes", "!", '"'), ("can", "we", "?")],
        )


if __name__ == "__main__":
    unittest.main()
