"""Check the additional copy-priority contrast and the marked input parser."""

# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]  # Run with the standard library.

from __future__ import annotations

import unittest

from ai.training.demonstrated.compose import parse
from ai.training.demonstrated.motion import Move
from ai.training.demonstrated.rotation import BUCKETS, available, usable, whole_rows
from ai.training.demonstrated.sensitivity import predict
from ai.training.demonstrated.transfer import Inventory


class Followup(unittest.TestCase):
    """Test both additions separately from the fixed evaluation."""

    def test_rotation(self) -> None:
        """Both row orders must remain visible when a component is held out."""
        left = ("we", "now", "read", "novels")
        right = ("we", "read", "novels", "now")
        rows: dict[tuple[str, ...], int] = {
            left: usable(2, ck=True),
            right: usable(5, ck=False),
        }
        found = whole_rows(rows)
        move = Move("we", "now", ("read", "novels"), "")
        for k in BUCKETS:
            expected = {move} if k not in {2, 5} else set()
            self.assertEqual(available(found, k), expected)
            self.assertFalse(available(found, k, exclude=True))
        rows[left] |= usable(2, ck=False)
        self.assertEqual(available(whole_rows(rows), 8, exclude=True), {move})

    def test_no_copy(self) -> None:
        """An exact alternative can displace a better fit to the outside positions."""
        entries = Inventory(
            [
                Move("other", "once", ("she",), "there"),
                Move("we", "now", ("write", "fewer", "lines"), "."),
            ]
        )
        options = predict(
            entries, ("she", "once", "said", "we", "now", "write", "more", "lines", ".")
        )
        self.assertEqual(options["fixed"].move.mass, "once")
        self.assertEqual(options["origins"].move.mass, "now")
        self.assertEqual(options["origins"].move.over, ("write", "more", "lines"))
        self.assertEqual(options["frame"].move, options["origins"].move)

    def test_parse(self) -> None:
        """Mark whole words and preserve training punctuation and case folding."""
        result = parse("We don\u2019t [read it].")
        self.assertEqual(result, (("we", "don't", "read", "it", "."), 2, 2))
        self.assertEqual(parse("We read."), (("we", "read", "."), 0, 0))
        for text in ("part[way]", "one []", "one [two", "two]", "[m] [n]", "[a b c d]"):
            with self.assertRaises(ValueError):
                parse(text)
