"""Check the signed position readers using tiny, independently encoded shards."""

# ruff: file-ignore[pytest-unittest-assertion]  # Standard library tests.

from __future__ import annotations

import tempfile
import unittest
from array import array
from itertools import chain
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.completion.index import build
from ai.training.parallel.articles import placements, positions
from ai.training.parallel.articles.gaps import Probe
from ai.training.parallel.articles.origins import END, OUT

if TYPE_CHECKING:
    from ai.training.parallel.align import Row

SHARDS = (
    ("ban this triple Altes Straße .", "Altes Straße .", "Altes Straße .", ""),
    (
        "Here Altes Straße .",
        "Here Altes Gasse .",
        "Here Altes Straße .",
        "Here Altes Straße .",
    ),
)
STARTS = (0, 1, 5, 6, 8)
BLOCK = ("ban", "this", "triple")


def articles(folder: Path) -> list[Path]:
    """Include a page boundary inside each shard and a page crossing shards."""
    paths = []
    for i, shard in enumerate(SHARDS):
        source = folder / f"text{i}"
        source.write_text("\n".join(shard) + "\n", encoding="utf-8")
        destination = folder / str(i)
        build(source, destination)
        paths.append(destination)
    with (folder / "pages").open("wb") as f:
        array("I", STARTS).tofile(f)
    return paths


def expected(words: Row, omit: Row) -> int:
    """Count pages directly, never sharing duplicate occurrences on one page."""
    pages = set()
    for r, line in enumerate(chain.from_iterable(SHARDS)):
        tokens = (END, *line.casefold().split(), END)
        if omit and any(tokens[i : i + len(omit)] == omit for i in range(len(tokens))):
            continue
        if any(tokens[i : i + len(words)] == words for i in range(len(tokens))):
            pages.add(sum(r >= a for a in STARTS) - 1)
    return min(len(pages), 2)


def keys() -> set[positions.Key]:
    """Try all nonempty contiguous spans with or without a boundary."""
    result = set()
    for line in chain.from_iterable(SHARDS):
        source = (END, *line.split(), END)
        for i in range(len(source)):
            for j in range(i + 1, len(source) + 1):
                if any(w != END for w in source[i:j]):
                    result.update(
                        positions.query(block, source[i:j]) for block in ((), BLOCK)
                    )
    result.add(positions.query(BLOCK, ("unknown",)))
    result.add(positions.query((), (".", "Here")))
    return result


class Positions(unittest.TestCase):
    """Verify distinct-page counts, signed extra positions and exclusions."""

    def test_observed(self) -> None:
        """Compare every short span against a direct Python scan."""
        OUT.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=OUT) as d:
            folder = Path(d)
            paths = articles(folder)
            spans = keys()
            positions.write(folder, spans)
            positions.run(folder, paths, folder / "pages")
            table = positions.read(folder)
            self.assertEqual(set(table), spans)
            for (omit, words), count in table.items():
                self.assertEqual(
                    count, expected(tuple(words.split()), tuple(omit.split())), words
                )

    def test_inferred(self) -> None:
        """Recover both signs and validate censoring separately."""
        OUT.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=OUT) as d:
            folder = Path(d)
            paths = articles(folder)
            right = Probe(BLOCK, 1, ("Here",), ("Altes",), (".", END))
            left = Probe(BLOCK, -1, (".",), ("Straße",), (END, "Here"))
            (folder / "keys").write_text(
                right.line() + "\n" + left.line() + "\n", encoding="utf-8"
            )
            placements.search(folder, paths, folder / "pages")
            placements.collect(folder, len(paths))
            values = placements.read(folder)
            after = values[right.line()]
            before = values[left.line()]
            if not after or not before:
                self.fail("Missing signed evidence")
            self.assertEqual(after["strasse"][:4], [2, 2, 2, 2])
            self.assertEqual(after["strasse"][4:7], [1, 1, 1])
            self.assertEqual(after["strasse"][7:10], [1, 4, 2])
            self.assertEqual(after["gasse"][:4], [1, 1, 1, 1])
            self.assertEqual(before["altes"][:4], [2, 2, 2, 2])
            self.assertIsNone(placements.summarize([(0, "*")]))


if __name__ == "__main__":
    unittest.main()
