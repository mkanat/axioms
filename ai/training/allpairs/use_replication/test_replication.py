"""Exercise label isolation, duplicate guards, comparison order and the sparse scanner."""

# ruff: file-ignore[pytest-unittest-assertion]  # Standard library tests.

from __future__ import annotations

import subprocess
import unittest
from array import array
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.allpairs.use_replication.panel import TEMP, choose, read
from ai.training.allpairs.use_replication.score import METHODS, questions
from ai.training.corpus.entries.coverage import Example

BASE = Example(1, "ab", 1, "g", "quotation", "ab x", "a", "[[0,2]]")


class Replication(unittest.TestCase):
    """Test without either corpus."""

    def test_span(self) -> None:
        """Reject substrings, multiple mentions and incorrect case."""
        self.assertIsNotNone(read(BASE))
        for text in ("abc", "ab-x", "ab AB", "Ab"):
            self.assertIsNone(read(BASE._replace(text=text)))

    def test_sources(self) -> None:
        """Require distinct windows, references and gloss lists."""
        samples = [
            BASE._replace(
                sense=i // 2, glosses=str(i // 2), source=str(i), text=f"ab {i}"
            )
            for i in range(4)
        ]
        pairs = [(e, x) for e in samples if (x := read(e))]
        self.assertIsNotNone(choose(pairs))
        e, x = pairs[-1]
        self.assertIsNone(choose([*pairs[:-1], (e, x._replace(source="0"))]))
        self.assertIsNone(choose([*pairs[:-1], (e, x._replace(text=pairs[0][1].text))]))
        self.assertIsNone(
            choose([*pairs[:2], *((e._replace(glosses="0"), x) for e, x in pairs[2:])])
        )

    def test_trials(self) -> None:
        """The four contexts produce eight distinct ordered choices."""
        contexts = [frozenset({i, 9}) for i in range(4)]
        scores = {
            (x, y): (int(x // 2 == y // 2),) * len(METHODS)
            for x in range(4)
            for y in range(4)
        }
        trials = list(questions(contexts, scores))
        self.assertEqual(len(trials), 8)
        self.assertTrue(all(q.votes == (1,) * len(METHODS) for q in trials))
        contexts[0] = frozenset()
        self.assertEqual(next(questions(contexts, scores)).votes, (0,) * len(METHODS))

    @unittest.skipUnless((TEMP / "witness").is_file(), "build witness.cpp first")
    def test_witness(self) -> None:
        """Check boundaries, repeated cues, and only first mentions."""
        with TemporaryDirectory() as folder:
            text = Path(folder) / "text"
            mask = Path(folder) / "mask"
            text.write_bytes(array("I", [0, 2, 1, 2, 3, 0, 1, 2, 1, 0, 3, 0]).tobytes())
            mask.write_bytes(bytes([0, 1, 1, 1]))
            proc = subprocess.run(
                [TEMP / "witness", text, mask],
                input="1 2 3\n0 2 3\n",
                capture_output=True,
                text=True,
                check=True,
            )
            rows = proc.stdout.splitlines()
            self.assertEqual(rows[0], "0 2")
            self.assertEqual(rows[1].split()[:3], ["2", str(1 + (1 << 16)), "2"])
            self.assertEqual(rows[2].split()[:3], ["2", "3", "1"])
            self.assertEqual(rows[3].split()[:3], ["3", str(1 << 17), "1"])
            self.assertEqual(rows[5], "1 0")


if __name__ == "__main__":
    unittest.main()
