# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]
"""Check separation, random order and complete agreement accounting without real text."""

from __future__ import annotations

import json
import tempfile
import unittest
from itertools import starmap
from pathlib import Path

from ai.training.revisions.movement.panel import (
    PAIRS,
    READERS,
    SINGLES,
    Case,
    Key,
    write,
)
from ai.training.revisions.movement.readings import ballots, matched, records, saved
from ai.training.revisions.movement.readings import write as publish


class Reading(unittest.TestCase):
    """Independent responses must align by proposal after masking."""

    def test_mask(self) -> None:
        """A reader sees one proposal with no revealing condition labels."""
        items = [
            Case(
                g,
                1000 * j + i,
                100 * i,
                i,
                "SOURCE",
                "FIRST",
                "SECOND" if g in PAIRS else "",
            )
            for j, g in enumerate((*SINGLES, *PAIRS))
            for i in range(1, 9)
        ]
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            write(items, d)
            for reader in READERS:
                raw = (d / reader).read_text(encoding="utf-8")
                self.assertEqual(raw.count("FIRST"), 20)
                self.assertEqual(raw.count("SECOND"), 8)
                self.assertNotIn("blocks", raw)
                keys = list(
                    starmap(
                        Key,
                        json.loads((d / f"{reader}.json").read_text(encoding="ascii")),
                    )
                )
                self.assertEqual(len({k.page for k in keys}), len(keys))
                with (d / f"{reader}.txt").open("w", encoding="ascii") as f:
                    for i, key in enumerate(keys, start=1):
                        print(
                            i,
                            "Y" if key.primary else "N",
                            "Y" if reader.endswith("1") else "?",
                            file=f,
                        )
            seen = list(records(d))
            self.assertEqual(len(seen), 56)
            publish(seen, d / "result")
            matched(seen, d / "result")
            self.assertEqual(sorted(seen), sorted(saved(d / "result.readers.tsv", d)))
            result = (d / "result.paired.tsv").read_text(encoding="ascii")
            self.assertIn("blocks\tflow\t8\t8\t0\t0\t0", result)
            self.assertIn("reach\tjoint\t8\t0\t0\t0\t8", result)
            bad = d / "p1.txt"
            bad.write_text("1 Y N\n1 Y N\n", encoding="ascii")
            with self.assertRaises(ValueError):
                ballots(d, "p1")
            bad.write_text("0 Y N\n", encoding="ascii")
            with self.assertRaises(ValueError):
                ballots(d, "p1")
