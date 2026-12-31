"""Small checks on chronology-independent controls and completions before using any corpus."""

# ruff: file-ignore[pytest-unittest-assertion]  # Use the standard library.
from __future__ import annotations

import subprocess
import tempfile
import unittest
from datetime import date, timedelta
from pathlib import Path

from ai.training.dialogue.generate import FIRST, SHORT, SOURCE, unpack
from ai.training.dialogue.pairs import END, Entry, derange
from ai.training.dialogue.references import close
from ai.training.dialogue.steps import PathCounts


def fixture() -> list[tuple[str, str]]:
    """Supply two right donors, a tie, and enough other rows for a distinctive link."""
    return (
        [("other weather here ?", "i can see bright weather today .")] * 6
        + [("where is beacon now ?", "i can see bright lights near port .")] * 6
        + [("where is beacon now ?", "we can find bright lights over sea .")] * 6
        + [("what changes now ?", "we plan to discuss this today .")] * 282
    )


def run_engine(
    engine: Path, folder: Path, prompts: list[str], *, rotate: bool = False
) -> list[list[str]]:
    """Present the same answers with two different question orders."""
    training = folder / "pairs"
    outside = folder / "other"
    pairs = fixture()
    with training.open("w", encoding="utf-8") as output:
        for i, (_, r) in enumerate(pairs):
            day = date(2017, 1, 1) + timedelta(days=i)
            j = (i + 7) % len(pairs) if rotate else i
            print(day, pairs[j][0], r + " " + END, sep="\t", file=output)
    outside.write_text(
        (
            "i can see bright weather .\ni can see bright lights .\ni can find a solution .\n"
        )
        * 4,
        encoding="utf-8",
    )
    result = subprocess.run(
        [str(engine), str(training), str(outside), "run"],
        input="\n".join(prompts) + "\n",
        encoding="utf-8",
        capture_output=True,
        check=True,
    )
    return [line.split("\t") for line in result.stdout.splitlines()]


class TestDialogue(unittest.TestCase):
    """Verify one-step, planned and displaced outputs against tiny known cases."""

    def test_writer(self) -> None:
        """Check that moving an unrelated question or a later prompt cannot steer the genuine completion."""
        question = "where is beacon now ?"
        wrong = "what changes now ?"
        opening = f"0\t0\t{question}\t\t{wrong}"
        prefix = f"0\t4\t{question}\ti can see bright\t{wrong}"
        other = f"1\t1\t{wrong}\tunseen\t{question}"
        with tempfile.TemporaryDirectory() as temp:
            folder = Path(temp)
            engine = folder / "writer"
            subprocess.run(
                ["c++", "-std=c++20", str(SOURCE), "-o", str(engine)], check=True
            )
            prompts = [opening, prefix, other]
            data = run_engine(engine, folder, prompts)
            reordered = run_engine(engine, folder, prompts[::-1])
            self.assertEqual(data, reordered[::-1])
            alternative = run_engine(
                engine, folder, [opening.replace(wrong, question)]
            )[0]
            rotated = run_engine(engine, folder, prompts, rotate=True)
        self.assertEqual([r[2] for r in data], [r[2] for r in rotated])
        blocked = {10, 11, 2 + SHORT.index("wrong-corroborated"), FIRST + 2, FIRST + 9}
        for i, value in enumerate(data[0]):
            if i not in blocked:
                self.assertEqual(value, alternative[i])
        self.assertEqual(len(data[1]), FIRST)
        next_words = dict(zip(SHORT, data[1][2 : 2 + len(SHORT)], strict=True))
        self.assertEqual(next_words["local"].split()[0], "weather")
        self.assertEqual(next_words["add"].split()[0], "lights")
        self.assertEqual(next_words["wrong-add"].split()[0], "weather")
        long = unpack(data[0])
        self.assertEqual(long["target"].split()[1], "lights")
        self.assertNotEqual(long["checked-source"], "-")
        self.assertEqual(long["checked"], "i can find bright lights over sea . <end>")
        self.assertNotEqual(long["checked"], long["old"])

    def test_displacement(self) -> None:
        """Do not give the writer the next turn when it too ends in a question."""
        entries = [
            Entry("d", "a", "b", str(i), str(i + 1), i, "", "") for i in range(8)
        ]
        assigned = derange(entries, list(reversed(range(8))))
        self.assertEqual(sorted(assigned.values()), list(range(8)))
        for i, j in assigned.items():
            self.assertNotIn(j, {i, i + 1})

    def test_positions(self) -> None:
        """Count an early stop as an error and keep the later reference denominators."""
        score = PathCounts()
        score.record(("a", END), ("a", "b", "c", END), (False, True, True, False), 6)
        score.record(
            ("a", "m", "c", END), ("a", "b", "c", END), (False, True, True, False), 6
        )
        self.assertEqual(score.n, [2, 2, 2, 2, 0, 0])
        self.assertEqual(score.exact, [2, 0, 0, 0, 0, 0])
        self.assertEqual(score.at, [2, 0, 1, 1, 0, 0])
        self.assertEqual(score.at_rare, [0, 0, 1, 0, 0, 0])
        self.assertTrue(close("teachers", "teaching"))
        self.assertFalse(close("airports", "aviation"))


if __name__ == "__main__":
    unittest.main()
