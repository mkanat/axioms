# ruff: file-ignore[pytest-unittest-assertion,pytest-unittest-raises-assertion]
"""Exercise a metadata-only first paragraph release on synthetic pages."""

from __future__ import annotations

import io
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.corpus.descriptions.build import first_prose, pair
from ai.training.corpus.descriptions.lookup import Introductions
from ai.training.corpus.descriptions.prose import emit, origins, publish
from ai.training.corpus.descriptions.test_descriptions import ROWS, SEAL, TEXT

IDS = tuple(
    f"{r.location.page}\t{r.location.revision}\t{r.entity or '-'}\n" for r in ROWS
)
LEDGER = tuple(r.location for r in ROWS)


class SeparateRelease(unittest.TestCase):
    """Withhold the entire other side until first questions have been answered."""

    def test_equivalent(self) -> None:
        """Protect the same entities without knowing whether any label exists."""
        with TemporaryDirectory() as name, redirect_stdout(io.StringIO()):
            root = Path(name)
            stage = root / "stage"
            stage.mkdir()
            stats = emit(
                stage / "dev.first",
                io.BytesIO(TEXT),
                origins(LEDGER, IDS),
                {"Q4"},
                SEAL,
            )
            self.assertEqual(stats["pages"], 5)
            self.assertEqual(stats["held"], 1)
            self.assertEqual(stats["available"], 3)
            self.assertEqual(
                {p.name for p in stage.iterdir()}, {"dev.first.txt", "dev.first.idx"}
            )
            publish(stage, root)
            with Introductions("dev", root) as first:
                self.assertEqual(first.text(4), "")
            full = root / "full"
            full.mkdir()
            pair(full, "dev", first_prose(io.BytesIO(TEXT), ROWS, SEAL), {"Q4"})
            publish(stage, full)
            (full / "dev.first.txt").write_bytes(b"different\n")
            with self.assertRaises(ValueError):
                publish(stage, full)

    def test_shifted(self) -> None:
        """Fail closed on shifted metadata and a missing identifier line."""
        with self.assertRaises(ValueError):
            list(origins(LEDGER, IDS[1:]))
        with self.assertRaises(ValueError):
            list(origins(LEDGER, IDS[:-1]))
        self.assertTrue(all(r.description is None for r in origins(LEDGER, IDS)))
