"""Exercise the complete live reader on four short original documents."""

# ruff: file-ignore[pytest-unittest-assertion]  # Standard library tests only.

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from ai.training.prose.live.write import Length, write
from ai.training.prose.opening.interior.live.reader import Interior
from ai.training.prose.opening.interior.live.view import custom

EXAMPLE = Path(__file__).parent / "example"
PROMPT = "Jade went with west north south east came to shore"
CROSS = "jade found a warm red hut"
LOCAL = "jade saw the green glass wall"


class Tests(unittest.TestCase):
    """Require distinct training documents, exact traces and realignment."""

    def test_voices(self) -> None:
        """Check which witnesses win and when the next visible word displaces them."""
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            files = [
                EXAMPLE / name
                for name in ("aster.txt", "birch.txt", "cedar.txt", "outside.txt")
            ]
            custom(files, base)
            with Interior(base, trace=True) as reader:
                names = reader.names
                p = names.encode(PROMPT)
                expected = {
                    "one": "aster found a warm red hut",
                    "edge": CROSS,
                    "tie": LOCAL,
                    "keep": "aster found a warm red hut",
                    "both_tie": LOCAL,
                    "common": CROSS,
                    "prefix": CROSS,
                    "pair": CROSS,
                }
                for rule, words in expected.items():
                    d = write(reader, p, rule)
                    self.assertEqual(names.show(d.words), words, rule)
                    if rule == "common":
                        trace = reader.trace(d.steps[0])
                        self.assertIn("file 1,", str(trace["source"]))
                        self.assertIn("file 4,", str(trace["outside_source"]))
                        self.assertEqual(trace["outside_offer"], CROSS)
                blocked = write(reader, p, "common", length=Length(12, 6))
                rolled = write(reader, p, "common", length=Length(12, 1))
                self.assertEqual(
                    (names.show(blocked.words), blocked.stop), (CROSS + " .", "End")
                )
                self.assertEqual(
                    (names.show(rolled.words), rolled.stop), (LOCAL + " .", "End")
                )
                self.assertEqual(
                    rolled.steps[1].evidence.prompt, (*p, *names.encode("Jade"))
                )
                self.assertEqual(len(rolled.steps), 8)
                fresh = names.encode(PROMPT.replace("Jade", "Opal"))
                unseen = write(reader, fresh, "common")
                self.assertEqual(
                    names.show(unseen.words), "opal saw the green glass wall"
                )
                self.assertEqual(unseen.steps[0].decision.via, "tie")
                self.assertEqual(
                    write(reader, names.encode("WhollyUnknown"), "pair").stop, "abstain"
                )
                self.assertFalse((base / "prose" / "dev").exists())
                self.assertFalse((base / "prose" / "test").exists())


if __name__ == "__main__":
    unittest.main()
