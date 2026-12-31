"""Check word-sequence novelty against direct enumeration on tiny paragraphs."""

from __future__ import annotations

# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]  # Standard library only.
from itertools import chain, product
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import override
from unittest import TestCase

from ai.training.completion.build_large import prepare
from ai.training.corpus.articles.index import Shard
from ai.training.parallel.articles.words.run import WORK, alphabetic, keys, scan


def part(root: Path, name: str, first: int, lines: list[str]) -> Shard:
    """Give each part its own vocabulary and a global row interval."""
    folder = root / name
    folder.mkdir()
    source = folder / "source"
    source.write_text("".join(line + "\n" for line in lines), encoding="utf-8")
    prepare(source, folder)
    size = sum(len(line.split()) for line in lines)
    return Shard(name, folder, first, first + len(lines), size, 1, 0, 0)


class TestScan(TestCase):
    """Use only small fixtures with no article corpus dependency."""

    @classmethod
    @override
    def setUpClass(cls) -> None:
        """Keep temporary text in the same area as the large scan."""
        WORK.mkdir(parents=True, exist_ok=True)

    def test_normalization(self) -> None:
        """Apply casefold before the full-token alphabetic test."""
        self.assertEqual(
            alphabetic("Straße , 7 Île . № abc123 İstanbul"), "strasse île"
        )
        self.assertEqual(alphabetic("O'Brien b-c a2 17 Æ"), "æ")

    def test_invalid_keys(self) -> None:
        """Reject punctuation, capitalization, duplicates and ambiguous spacing."""
        with TemporaryDirectory(dir=WORK) as tmp:
            path = Path(tmp) / "keys"
            for bad in ("", "ß", "a  b", "A", "a b ", "a ,", "a\na", "b\na"):
                with self.subTest(bad=bad), self.assertRaises(ValueError):
                    path.write_text(bad + "\n", encoding="utf-8")
                    keys(path)
            path.write_text("a\na b\nx\n", encoding="utf-8")
            self.assertEqual(keys(path), ["a", "a b", "x"])

    def test_earliest(self) -> None:
        """Compare first hits, empty rows, unqueried words and shard boundaries."""
        blocks = [
            ["a , 42 A z b a c", "", "b a", "c , c", "word hidden tail"],
            ["b c Straße . B", "A b a c", "a a b c", "a b c"],
            ["a b c", "a . b a", "a", "b", "c word tail", "a b c " * 4],
        ]
        requests = [
            " ".join(seq)
            for length in range(1, 5)
            for seq in product("abc", repeat=length)
        ] + ["word tail", "strasse b", "b c strasse", "missing", " ".join("abc" * 4)]
        lines = [f" {alphabetic(row)} " for row in chain.from_iterable(blocks)]
        expected = [
            next((i for i, line in enumerate(lines) if f" {q} " in line), -1)
            for q in requests
        ]
        with TemporaryDirectory(dir=WORK) as tmp:
            root = Path(tmp)
            parts: list[Shard] = []
            for i, rows in enumerate(blocks):
                offset = parts[-1].stop if parts else 0
                parts.append(part(root, str(i), offset, rows))
            hits = scan(requests, parts, root)
            self.assertEqual([int(s) for s in hits.read_text().split()], expected)
