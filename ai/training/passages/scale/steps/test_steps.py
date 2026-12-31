"""Check ordered tie breaks, real feedback, cycles and fractional paths."""

# ruff: file-ignore[pytest-unittest-assertion]

from __future__ import annotations

import itertools
import subprocess
import tempfile
import unittest
from collections import Counter
from pathlib import Path

from ai.training.completion.index import build
from ai.training.passages.scale.prepare import END, Row
from ai.training.passages.scale.steps.run import (
    WIDTH,
    Earlier,
    choose,
    construct,
    shares,
    training,
    visible,
)


def direct(lines: list[str], a: str, left: str) -> tuple[str, ...]:
    """Inspect following positions directly, retaining input order."""
    counts: Counter[str] = Counter()
    for line in lines:
        words = [*line.split(), END]
        for j, word in enumerate(words[:-1]):
            if word == left and (not a or (j > 0 and words[j - 1] == a)):
                counts[words[j + 1]] += 1
    return tuple(w for w, n in counts.items() if n == max(counts.values()))


class StepTest(unittest.TestCase):
    """Keep construction and scoring separate."""

    def test_training(self) -> None:
        """Check pairs and single origins against literal training rows."""
        lines = ["a b c", "b b", "a b .", "c b c", "a b", "a b .", "c b ."]
        with tempfile.TemporaryDirectory() as name:
            root = Path(name)
            binary = root / "next"
            subprocess.run(
                [
                    "g++",
                    "-std=c++20",
                    "-O2",
                    "-Wall",
                    "-Wextra",
                    "-Werror",
                    Path(__file__).with_name("next.cpp"),
                    "-o",
                    binary,
                ],
                check=True,
            )
            text = root / "train.txt"
            text.write_text("\n".join(lines) + "\n", encoding="utf-8")
            build(text, root / "index")
            local = Earlier()
            for line in lines:
                local.add([*line.split(), END])
            with training(root, binary) as train:
                for a, left in itertools.product(
                    ("", "a", "b", "c", ".", "unknown"), repeat=2
                ):
                    expected = direct(lines, a, left)
                    self.assertEqual(train.lookup((a, left)), expected)
                    self.assertEqual(local.lookup((a, left)), expected)

    def test_rolling(self) -> None:
        """The second word depends on the first generated origin."""
        pairs = {
            ("a", "b"): ("c", "d"),
            ("b", "c"): ("e",),
            ("b", "d"): ("e", "f", "g"),
            ("c", "e"): (END,),
            ("d", "f"): (END,),
        }

        def lookup(key: tuple[str, str]) -> tuple[str, ...]:
            return pairs.get(key, ())

        initial = ("a", "b")
        result = construct(initial, lookup, None)
        self.assertEqual(result.words, ["c", "e", END])
        self.assertEqual(result.stop, "end")
        self.assertEqual(shares(initial, ["d", "f", END], lookup, None), [2, 6, 6])
        self.assertEqual(shares(initial, ["d", "x", END], lookup, None), [2])

    def test_local_priority(self) -> None:
        """Equal-strength local choices win. A weaker local choice cannot."""
        static, local = Earlier(), Earlier()
        static.add(["a", "b", "c", END])
        local.add(["b", "d", END])
        self.assertEqual(choose(("a", "b"), static.lookup, local.lookup), ("c",))
        self.assertEqual(choose(("z", "b"), static.lookup, local.lookup), ("d",))
        local.add(["a", "b", "e", END])
        self.assertEqual(choose(("a", "b"), static.lookup, local.lookup), ("e",))
        self.assertEqual(
            construct(("z", "q"), static.lookup, local.lookup).stop, "empty"
        )
        local.add(["x", "y", "x", "y"])
        result = construct(("x", "y"), static.lookup, local.lookup)
        self.assertEqual(result.stop, "cycle")
        self.assertEqual(len(result.words), WIDTH)

    def test_masks(self) -> None:
        """Hide six positions including a possible end. Do not join across holes."""
        row = Row(0, "d", list("abcdefghij"), 3, 2)
        words = visible(row)
        self.assertEqual(words, ["a", "b", "", "", "", "", "", "", "i", "j", END])
        earlier = Earlier()
        earlier.add(words)
        self.assertFalse(earlier.lookup(("a", "b")))
        self.assertFalse(earlier.lookup(("b", "i")))
        self.assertEqual(earlier.lookup(("i", "j")), (END,))
        self.assertEqual(visible(Row(1, "d", list("abcdef"), 1, 5))[-2:], ["", ""])
