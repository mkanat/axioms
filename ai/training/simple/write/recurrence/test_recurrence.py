# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]
"""Boundary, correspondence, and duplicate-display tests for the recurrence study."""

from __future__ import annotations

import subprocess
import unittest
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.simple.write.recurrence import long, panel, run, score


class TestRecurrence(unittest.TestCase):
    """Verify repeat requests, distances, interruptions and complete coverage."""

    def test_source(self) -> None:
        """Exercise the same C++ code used for every recurrence decision."""
        run.OUT.mkdir(parents=True, exist_ok=True)
        with TemporaryDirectory(dir=run.OUT) as folder:
            binary = Path(folder) / "test"
            subprocess.run(
                [
                    "g++",
                    "-std=c++20",
                    "-O1",
                    "-Wall",
                    "-Wextra",
                    "-Werror",
                    run.HERE / "test.cpp",
                    "-o",
                    binary,
                ],
                check=True,
            )
            self.assertEqual(subprocess.run([binary], check=True).returncode, 0)

    def test_movement(self) -> None:
        """Never count across paragraphs or allow a future occurrence to help."""
        t = (4, 5, 3, 4, 5, 8, 4, 5)
        source = score.locations((4, 5, 9, 9, 4, 5))
        state = score.Recurrence(t, {(4, 5): {3}}, source)
        self.assertEqual(state.query(4, 5), (0, 0))
        self.assertEqual(score.seen([1, 4, 7]), {3, 6})
        for i in range(4):
            state.advance(i)
        self.assertEqual(state.query(4, 5), (3, 11))
        state.advance(4)
        self.assertEqual(state.query(7, 5), (3, 11))

    def test_overlap(self) -> None:
        """Allow overlapping repeated sixes and references to the supplied prefix."""
        self.assertTrue(long.repeats(tuple("abababab"), 6))
        self.assertFalse(long.repeats(tuple("abababa"), 6))
        self.assertTrue(long.recycled(("the", "red", "the"), ("red",)))
        self.assertFalse(long.recycled(("the", "red", "the", "red"), ("fan",)))
        self.assertTrue(long.recycled((), ("ice", "ice", "ice")))

    def test_cut(self) -> None:
        """Do not confuse an interrupted exact prefix with an answer through End."""
        goal = ("a", "b")
        self.assertTrue(long.Draft(goal, "end").through(goal))
        self.assertFalse(long.Draft(goal, "pass").through(goal))
        self.assertTrue(long.Draft(("a",) * 36, "limit").through(("a",) * 36))
        sample = run.Prompt("demo", 1, ("a",), (), goal)
        tally: Counter[str] = Counter()
        long.count(
            tally, sample, long.Draft(("a", "c"), "end"), long.Draft(goal, "end")
        )
        self.assertEqual(tally["outside"], 1)
        self.assertEqual(tally["loss"], 1)
        self.assertEqual(tally["match"], 1)
        self.assertEqual(tally["premature"], 0)

    def test_panel(self) -> None:
        """Deduplicate visible answers including author identities and stops."""
        candidate = panel.Candidate("A B", "A", "B", "end")
        cut = candidate._replace(status="cut")
        blank = cut._replace(words="")
        owners = {
            (0, "one"): candidate,
            (0, "two"): candidate,
            (0, "three"): cut,
            (0, "four"): blank,
        }
        text, ids = panel.sheet("R", owners)
        self.assertEqual(len(ids), 2)
        self.assertEqual(text.count("Question"), 1)
        self.assertEqual(panel.combine((1, 1, 1, 0))[-1], 1)
        self.assertEqual(panel.combine((1, 1, 1, 1))[-1], 0)
        run.OUT.mkdir(parents=True, exist_ok=True)
        with TemporaryDirectory(dir=run.OUT) as folder:
            f = Path(folder) / "ratings.tsv"
            f.write_text("R001\t1010\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Missing"):
                panel.ballots(f, ids)
            f.write_text("R001\t1010\nR001\t1110\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Invalid"):
                panel.ballots(f, ids)
            f.write_text("R001\t1010\nR002\t1110\n", encoding="utf-8")
            self.assertEqual(len(panel.ballots(f, ids)), 2)

    def test_fiction(self) -> None:
        """Preserve the fixed eight positions and both repeated-word panels."""
        prompts = run.invented()
        self.assertEqual(len(prompts), 44)
        self.assertTrue(all(len(q.prefix) == 8 for q in prompts[:32]))
        self.assertTrue(
            all(long.recycled(q.prefix, q.ending[:1]) for q in prompts[32:])
        )


if __name__ == "__main__":
    unittest.main()
