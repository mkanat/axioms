# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]
"""Verify the postregistration export using invented pairs and reader judgments."""

from __future__ import annotations

import io
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.descriptions.meaning.checks import (
    context,
    inventory,
    ratings,
    readers,
    sample,
    uses,
    variants,
)
from ai.training.descriptions.meaning.checks.comparisons import FIELDS
from ai.training.descriptions.meaning.checks.test_checks import P, Q


def answers(
    folder: Path, a: str, b: str, allowed: frozenset[str] = ratings.ALPHABET
) -> Path:
    """Fill both streams with explicit response codes."""
    (folder / "answers").mkdir()
    for name, tags in ratings.displays(folder).items():
        code = a if name[0] == "a" else b
        lines = "".join(f"{tag} {code}\n" for tag in tags)
        (folder / "answers" / (name + ".txt")).write_text(lines, encoding="utf-8")
    result = folder / "ratings.tsv"
    ratings.merge(folder, result, allowed)
    return result


class ReadingJoin(unittest.TestCase):
    """Keep an answer independent of what happens in a different panel."""

    def test_join(self) -> None:
        """Test one overlapping passage, its two alternatives and the separate draw."""
        with TemporaryDirectory() as directory, redirect_stdout(io.StringIO()):
            base = Path(directory)
            source = base / "ledger.tsv"
            sample.table(source, " ".join(FIELDS), [P.fields(), Q.fields()])
            (base / "words").write_text("\norchard\ngrove\nschool\n", encoding="utf-8")
            for name in variants.NAMES:
                y = 3 if name.endswith("anywhere") else 2
                (base / name).write_bytes(
                    variants.ELECTED.pack(1, 0, 0, y, 0, 0, 4, 3, 2, 1)
                )
            root = base / "answers"
            sample.generate(source, root, base)
            inventory.generate(root)
            fresh = base / "new.txt"
            fresh.write_text(
                "\n\n\n\nThe Orchard here is in a sunny valley .\n", encoding="utf-8"
            )
            context.generate(root, fresh)
            bare = answers(root, "N", "S")
            draw = answers(root / "inventory", "S", "S")
            other = answers(root / "context", "SA", "DU", uses.ALLOWED)
            readers.export(root, bare, draw, other)
            table = (root / "readers.tsv").read_text(encoding="utf-8").splitlines()
            self.assertEqual(len(table), 8)
            self.assertEqual(table[0].split(), readers.HEADER.split())
            self.assertIn("orchard\tgrove\tinventory\tP\tS\tS\t1\t1", table)
            self.assertIn("orchard\tschool\trival\tR\tN\tS\t1\t0", table)
            self.assertIn("orchard\tgrove\tpassage_disputed\tP\tSA\tDU\t0\t0", table)
            self.assertIn("orchard\tgrove\tpassage_repeated\tP\tSA\tDU\t0\t0", table)
            with self.assertRaises(ValueError):
                readers.export(root, draw, bare, other)
