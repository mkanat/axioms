"""Check independent English IDs, label counting and split integrity on fixtures."""

# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]  # Run with the standard library.

from __future__ import annotations

import bz2
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from ai.training.corpus import tatoeba


class Tatoeba(unittest.TestCase):
    """Fabricate all source rows and links locally."""

    def test_english(self) -> None:
        """Keep original case and ownership, skip rows without tokens."""
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / tatoeba.ENGLISH
            path.write_bytes(
                bz2.compress(
                    "27\teng\tCan\u2019t wait!\tA\t*\t*\n42\teng\t_\tB\t*\t*\n".encode()
                )
            )
            self.assertEqual(tatoeba.english(path), {27: ("Can't wait !", "A")})

    def test_links(self) -> None:
        """Count each shared language once, ignore self-pairs and absent IDs."""
        rows = {1: ("One", "A"), 2: ("Two", "B"), 3: ("Three", "C")}
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder / tatoeba.DIRECT).write_bytes(
                bz2.compress(b"2\t1\n1\t2\n3\t3\n2\t4\n")
            )
            (folder / "a").write_bytes(
                bz2.compress(b"1\t10\n2\t10\n2\t10\n1\t11\n2\t11\n4\t11\n3\t12\n")
            )
            (folder / "b").write_bytes(bz2.compress(b"2\t10\n3\t10\n1\t12\n2\t12\n"))
            pairs = tatoeba.evidence(folder, rows, ["a", "b"])
            self.assertEqual(pairs, {(1, 2): 7, (2, 3): 4})
            group = tatoeba.groups(rows, pairs)
            self.assertEqual(group, {1: 1, 2: 1, 3: 1})
            tatoeba.write(folder, rows, pairs, group)
            tatoeba.audit(folder)
            self.assertEqual(
                (folder / f"{tatoeba.split(1)}.links").read_text(encoding="utf-8"),
                "1\t2\t1\t2\n2\t3\t0\t1\n",
            )

    def test_components(self) -> None:
        """Keep transitive chains across punctuation variants and direct links."""
        rows = {
            23: ("don't !", "Sam"),
            9: ("I won't", "Kay"),
            7: ("DONT", "Kim"),
            15: ("i , WON'T .", "Pat"),
            90: ("do n't", "Kim"),
        }
        self.assertEqual(
            tatoeba.groups(rows, {(15, 23): 1}),
            {7: 7, 9: 7, 15: 7, 23: 7, 90: 90},
        )

    def test_separated_spelling(self) -> None:
        """Detect normalized duplicates split by an incorrect group assignment."""
        a, b = (
            next(i for i in range(1, 100) if tatoeba.split(i) == split)
            for split in ("train", "test")
        )
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            rows = {a: ("SING ?", "A"), b: ("Sing !", "B")}
            tatoeba.write(root, rows, {}, {a: a, b: b})
            with self.assertRaisesRegex(ValueError, "Separated equal spellings"):
                tatoeba.audit(root)

    def test_separation(self) -> None:
        """Refuse to write a reference edge across different groups."""
        with (
            tempfile.TemporaryDirectory() as tmp,
            self.assertRaisesRegex(ValueError, "Separated linked"),
        ):
            tatoeba.write(
                Path(tmp),
                {1: ("Yes", "A"), 2: ("No", "B")},
                {(1, 2): 1},
                {1: 1, 2: 2},
            )

    def test_export(self) -> None:
        """Stop if a cached source changed since the recorded export."""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            directory = root / "download"
            directory.mkdir()
            path = directory / "test"
            path.write_text("old", encoding="utf-8")
            manifest = root / "fixture"
            manifest.write_text(f"{tatoeba.digest(path)}  test\n", encoding="utf-8")
            with patch.object(tatoeba, "MANIFEST", manifest):
                self.assertEqual(tatoeba.acquire(root, fresh=False), directory)
                path.write_text("new", encoding="utf-8")
                with self.assertRaisesRegex(ValueError, "changed"):
                    tatoeba.acquire(root, fresh=False)
                tatoeba.acquire(root, fresh=True)
                self.assertEqual(
                    (root / "inputs.sha256").read_text(encoding="utf-8"),
                    f"{tatoeba.digest(path)}  test\n",
                )
