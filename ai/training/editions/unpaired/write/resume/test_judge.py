"""Check crossed displays and the all-replies reading protocol."""

from __future__ import annotations

# ruff: file-ignore[pytest-unittest-assertion,pytest-unittest-raises-assertion]
import unittest
from pathlib import Path

from ai.training.editions.unpaired.write.resume.judge import (
    Ballot,
    Case,
    choose,
    decode,
    prepare,
    swapped,
    votes,
)
from ai.training.editions.unpaired.write.test_write import work


def sample(ref: str, group: str, direction: str = "x-y") -> Case:
    """Use deterministic distinct source strings without embedding the answer key."""
    return Case(direction, ref, group, f"a b {ref}", "a", "a c", "a d")


class TestJudge(unittest.TestCase):
    """Reject duplicate labels, isolate display effects and preserve all votes."""

    def test_selection(self) -> None:
        """Take at most one distinct address per direction and condition."""
        cases = (
            sample("1", "far"),
            sample("1", "other"),
            sample("2", "other"),
            sample("1", "far", "z-q"),
        )
        chosen = choose(cases)
        self.assertEqual(choose(reversed(cases)), chosen)
        self.assertEqual({c.ref for c in chosen}, {"1", "2"})
        self.assertEqual({c.group for c in chosen}, {"far", "other"})
        self.assertEqual(len(chosen), 2)

    def test_order(self) -> None:
        """Each second display reverses the order even if the first display flipped."""
        self.assertEqual([swapped(i) for i in range(4)], [False, True, True, False])
        first = Ballot.read("A | B | minor | major | missing detail", reverse=False)
        second = Ballot.read("B | A | major | minor | missing detail", reverse=True)
        self.assertEqual(first, second)
        display = sample("1", "far").display(reverse=True)
        self.assertIn("A\na d\n\nB\na c\n", display)
        self.assertNotIn("x-y", display)

    def test_all(self) -> None:
        """Count paired preferences and disagreements after both votes arrive."""
        cases = [sample("1", "far")]
        with work() as tmp:
            out = Path(tmp)
            prepare(cases, out)
            ballots = out / "votes.tsv"
            ballots.write_text(
                "00\tA|B|minor|major|missed a clause\n", encoding="utf-8"
            )
            with self.assertRaisesRegex(ValueError, "Missing"):
                votes(ballots, 1)
            with ballots.open("a", encoding="utf-8") as f:
                print("01\tB|B|major|ok|changed the speaker", file=f)
            decode(cases, out, ballots)
            table = (out / "summary.tsv").read_text(encoding="utf-8")
        self.assertIn("all\tfidelity\tkept\t1", table)
        self.assertIn("far\treadability\tsplit\t1", table)
        self.assertIn("all\treset\tmajor\t1", table)
        self.assertIn("all\tkept\tsplit\t1", table)
