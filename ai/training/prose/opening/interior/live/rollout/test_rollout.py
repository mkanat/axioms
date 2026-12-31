"""Test exact trajectory bookkeeping and live reconsideration."""

# ruff: file-ignore[pytest-unittest-assertion,pytest-unittest-raises-assertion]  # Standard library only.

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from ai.training.prose.opening.interior.live.reader import Interior
from ai.training.prose.opening.interior.live.rollout.batch import Answer, Choice
from ai.training.prose.opening.interior.live.rollout.follow import Route
from ai.training.prose.opening.interior.live.rollout.step import generate, take
from ai.training.prose.opening.interior.live.test_live import EXAMPLE, PROMPT
from ai.training.prose.opening.interior.live.view import custom


class Test(unittest.TestCase):
    """Follow the writer's actual choices, stopping after the first error."""

    def test_modes(self) -> None:
        """Check every possible agreement length."""
        for mode, expected in (
            ("shared", (1, 1, 2, 3, 4, 5, 6)),
            ("past", (1, 2, 3, 4, 5, 6, 6)),
            ("near", (1, 1, 1, 2, 3, 4, 5)),
            ("block", (6, 1, 2, 3, 4, 5, 6)),
        ):
            self.assertEqual(tuple(take(mode, k) for k in range(7)), expected)
        with self.assertRaises(ValueError):
            take("word", 3)

    def test_match(self) -> None:
        """An earlier wrong word cannot be replaced by the author's word."""
        replies = {
            100: Answer(
                4,
                7,
                double=True,
                options={"pair": Choice((1, 2, 5, 4, 5, 6), 2, (1, 2, 8, 9, 0))},
            ),
            101: Answer(5, 4, double=False, options={"pair": Choice((7, 8, 0))}),
            102: Answer(6, 1, double=True, options={"pair": Choice((3, 0), 6)}),
        }
        route = Route(replies.__getitem__, 100, (1, 2, 3, 0))
        self.assertEqual(route.follow("pair", "past"), (2, 1, 0))
        self.assertEqual(set(route.saved), {0})
        self.assertEqual(route.follow("pair", "shared"), (4, 2, 1))
        self.assertEqual(route.reach("pair"), 2)
        self.assertEqual(route.follow("pair", "near"), (1, 2, 0))
        self.assertEqual(route.follow("pair", "1"), (1, 2, 0))
        self.assertEqual(route.follow("pair", "6"), (2, 1, 0))

    def test_none(self) -> None:
        """Distinguish an immediate End from abstention."""
        ans = Answer(
            0, 0, double=False, options={"one": Choice(()), "pair": Choice((0,), 6)}
        )
        route = Route(lambda _: ans, 0, (0,))
        self.assertEqual(route.follow("one", "1"), (0, 1, 0))
        self.assertEqual(route.follow("pair", "shared"), (1, 1, 0))
        self.assertEqual(route.reach("pair"), 0)

    def test_live(self) -> None:
        """Create an outside witness that departs from the alignment after three words."""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            outside = root / "different"
            outside.write_text(
                "Another account mentions came to shore Jade saw the yellow bell rise.\n",
                encoding="utf-8",
            )
            files = [EXAMPLE / name for name in ("aster.txt", "birch.txt", "cedar.txt")]
            area = root / "prepared"
            area.mkdir()
            custom([*files, outside], area)
            with Interior(area) as reader:
                prompt = reader.names.encode(PROMPT)
                for rule in ("pair", "prefix"):
                    for mode in ("shared", "near", "past", "block", "2", "3"):
                        draft = generate(reader, prompt, rule, mode, 9)
                        first, second = draft.steps[:2]
                        self.assertEqual(len(first.taken), take(mode, 3))
                        self.assertEqual(second.evidence.prompt, prompt + first.taken)
                        self.assertEqual(
                            first.taken, first.decision.reply[: len(first.taken)]
                        )
                        self.assertIn("shared through +3", first.decision.details)
                unknown = reader.names.encode("WhollyUnknown")
                self.assertEqual(
                    generate(reader, unknown, "pair", "shared", 4).stop, "abstain"
                )
                with self.assertRaises(ValueError):
                    generate(reader, prompt, "one", "shared", 3)


if __name__ == "__main__":
    unittest.main()
