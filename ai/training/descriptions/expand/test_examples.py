# ruff: file-ignore[pytest-unittest-assertion]
"""Run the interactive example and separate novelty from the supplied name."""

from __future__ import annotations

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.descriptions.expand import __main__ as live
from ai.training.descriptions.expand import freshness, inputs, panel


class TestExamples(unittest.TestCase):
    """Exercise the complete writers without using any Wikipedia observations."""

    def test_small(self) -> None:
        """Check both the copied extra claim and the newly occupied position."""
        samples = [
            live.example(n, p, d, name=given)
            for n, (p, d, given) in enumerate(live.DEFAULTS)
        ]
        with TemporaryDirectory() as name:
            result = list(
                live.display(samples, Path(name), small=True, limit=24, again=True)
            )
        self.assertEqual(result.count("  reciprocal after reopening"), 4)
        self.assertTrue(any("indigo" in line and " at +1" in line for line in result))
        self.assertTrue(any(line.startswith("    +7  ") for line in result))
        self.assertEqual(
            result.count("  occupied  mira penn is an engraver from the south ."), 2
        )
        self.assertTrue(
            any(
                "  reciprocal  indigo river . the indigo river marks its northern boundary ."
                in line
                for line in result
            )
        )
        self.assertTrue(
            any("  aligned  birch river . the birch river" in line for line in result)
        )

    def test_new(self) -> None:
        """Discard the title and the closing mark before claiming a new combination."""
        name = ("amber", "pier")
        d = ("old", "ferry")
        q = inputs.Request("9", d, name)
        sample = panel.Candidate(
            q, "alternative", (*name, "is", "an", *d, "."), 0, "end"
        )
        words = freshness.wording(sample, ".")
        self.assertEqual(words.body, ("is", "an", *d))
        table = dict.fromkeys(words, False)
        table.update(((t,), True) for t in words.body)
        table[d] = True
        counts = freshness.Tally()
        counts.record(words, table, accepted=True)
        self.assertEqual(counts.passed_known_description, 1)
        direct = freshness.wording(sample._replace(text=(*name, *d, ".")), ".")
        table[direct.full] = False
        table[d] = False
        counts.record(direct, table, accepted=True)
        self.assertEqual((counts.passed_join, counts.supplied), (1, 1))


if __name__ == "__main__":
    unittest.main()
