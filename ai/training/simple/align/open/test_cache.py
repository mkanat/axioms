# ruff: file-ignore[pytest-unittest-assertion]
"""Test exclusions before decoding and equivalence of both alphabets."""

from __future__ import annotations

import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.simple.align import prepare
from ai.training.simple.align.open import cache


class Cache(unittest.TestCase):
    """Use only synthetic inputs for the filter, repeat and masking checks."""

    def test_exclude_first(self) -> None:
        """Invalid UTF-8 in both kinds of excluded row must be left alone."""
        pages = [str(i).encode() for i in range(1, 200)]
        withheld = next(i for i in pages if cache.held(i))
        a, b, c = [i for i in pages if not cache.held(i)][:3]
        with TemporaryDirectory() as d:
            folder = Path(d)
            (folder / "different").mkdir()
            (folder / "train.meta").write_bytes(a + b"\t\xfe\n")
            (folder / "different" / "train.meta").write_bytes(b + b"\t\xfe\n")
            (folder / "train.ids").write_bytes(b"\n".join((a, withheld, c, b)) + b"\n")
            (folder / "train.txt").write_bytes(b"\xff\n\xff\nActual lead\n\xff\n")
            cache.build(folder, folder, folder)
            out = folder / "cache"
            counts = json.loads((out / "counts.json").read_bytes())
            self.assertEqual(counts["excluded_paired"], 2)
            self.assertEqual(counts["excluded_assignment"], 1)
            self.assertEqual(counts["added"], 1)
            self.assertEqual((out / "words").read_bytes(), b"actual\nlead\n")
            self.assertEqual((out / "exposure").stat().st_size, 32)

    def test_formats(self) -> None:
        """Folded duplicate openings and omitted positions agree in both formats."""
        alphabet: dict[str, int] = {}
        encoder = cache.Codes()
        for text in (
            "First . 2019 λΔ first near λδ Straßen straßen ΟΣ ος ½ !",
            "first . ! ( near λδ first near 2019 2A Δ . ß ss",
            "",
            "A b c D " + "x " * 93 + "excluded",
        ):
            raw = text.encode()
            small = prepare.row(raw, alphabet)
            large = encoder.encode(raw)
            self.assertEqual(large[0], small[0])
            self.assertEqual(
                [i & cache.FORM | (i & ~cache.FORM) >> 7 for i in large[1:]],
                list(small[1:]),
            )
        self.assertEqual({k.encode(): v for k, v in alphabet.items()}, encoder.alphabet)
        self.assertNotIn("excluded", alphabet)
