"""Reconstruct overlap and literal reuse directly from every earlier edition."""

from __future__ import annotations

import argparse
import sys
from dataclasses import dataclass
from itertools import chain
from typing import TYPE_CHECKING

from ai.training.corpus.editions.lookup import DEST, EDITIONS

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator
    from pathlib import Path

ROOT = DEST / "unpaired"
OUT = ROOT / "checks"
FRESH = ("one", "two")
type Words = tuple[str, ...]


def texts(path: Path) -> Iterator[Words]:
    """Keep every token including punctuation. Store identical strings just once."""
    with path.open(encoding="utf-8") as f:
        for line in f:
            words = tuple(map(sys.intern, line.casefold().split()))
            if not words:
                raise ValueError(f"Missing text in {path}")
            yield words


@dataclass(frozen=True)
class Inventory:
    """Match retained addresses across editions for checking answers only."""

    split: str
    original: tuple[int, ...]
    references: tuple[str, ...]

    @property
    def editions(self) -> tuple[str, ...]:
        """Include all earlier editions in both screens."""
        return EDITIONS if self.split == "dev" else EDITIONS + FRESH

    @classmethod
    def read(cls, split: str) -> Inventory:
        """Require the entire retained index to refer to the original books."""
        if split not in {"dev", "test"}:
            raise ValueError("Use dev or test")
        old = (DEST / f"{split}.ids").read_text(encoding="ascii").splitlines()
        if split == "dev":
            return cls(split, tuple(range(len(old))), tuple(old))
        fresh = ROOT / "fresh"
        numbers = (fresh / f"{split}.original.tsv").read_text(encoding="ascii")
        original = tuple(map(int, numbers.splitlines()))
        refs = (fresh / f"{split}.ids").read_text(encoding="ascii").splitlines()
        if (
            not original
            or min(original) < 0
            or sorted(set(original)) != list(original)
            or [old[i] for i in original] != refs
        ):
            raise ValueError("Mismatched retained addresses")
        return cls(split, original, tuple(refs))

    def file(self, split: str, edition: str) -> Path:
        """Read entire original files, including training rows absent in fresh."""
        if edition not in self.editions:
            raise ValueError(f"Unknown edition {edition}")
        folder = DEST if edition in EDITIONS else ROOT / "fresh"
        return folder / f"{split}.{edition}.txt"

    def target(self, edition: str) -> Iterator[Words]:
        """Select only the held-out rows in this cohort."""
        rows = texts(self.file(self.split, edition))
        if edition in EDITIONS:
            keep = set(self.original)
            rows = (row for i, row in enumerate(rows) if i in keep)
        for _, row in zip(self.references, rows, strict=True):
            yield row

    def earlier(self, split: str) -> Iterator[Words]:
        """Stream one complete split without using alignments or keys."""
        return chain.from_iterable(texts(self.file(split, e)) for e in self.editions)


def windows(words: Words, n: int) -> Iterator[Words]:
    """Take only complete runs within the text."""
    for i in range(len(words) - n + 1):
        yield words[i : i + n]


def earlier_hits(targets: set[Words], source: Iterable[Words]) -> set[Words]:
    """Find exact runs. Keep only earlier strings requested by the evaluator."""
    sizes = {len(s) for s in targets}
    found: set[Words] = set()
    for row in source:
        for n in sizes:
            found.update(targets.intersection(windows(row, n)))
    return found


def project(rows: Iterable[Words], *, letters: bool) -> Iterator[Words]:
    """Optionally remove every token containing a nonletter."""
    for row in rows:
        yield tuple(filter(str.isalpha, row)) if letters else row


def blocked(data: Inventory, *, letters: bool) -> set[int]:
    """Mark rows sharing eight tokens, or all when shorter, in any rendering."""

    def targets() -> Iterator[tuple[int, Words]]:
        for edition in data.editions:
            for i, row in enumerate(project(data.target(edition), letters=letters)):
                if row:
                    for run in windows(row, min(len(row), 8)):
                        yield i, run

    earlier = data.earlier("train")
    if data.split == "test":
        earlier = chain(earlier, data.earlier("dev"))
    hits = earlier_hits({s for _, s in targets()}, project(earlier, letters=letters))
    return {i for i, s in targets() if s in hits}


@dataclass(frozen=True)
class Screens:
    """Separate projected overlap, literal overlap and literal six-position runs."""

    projected: set[int]
    literal: set[int]
    train: set[Words]
    dev: set[Words]

    @classmethod
    def build(cls, data: Inventory) -> Screens:
        """Construct the screens from case-folded source files alone."""
        folded = blocked(data, letters=True)
        raw = blocked(data, letters=False)
        requested = {
            s for e in data.editions for y in data.target(e) for s in windows(y, 6)
        }
        train = earlier_hits(requested, data.earlier("train"))
        dev = (
            earlier_hits(requested, data.earlier("dev"))
            if data.split == "test"
            else set()
        )
        return cls(folded, raw, train, dev)


def novel(x: Words, y: Words, training: set[Words]) -> tuple[bool, ...]:
    """Test each reference six against training and the two separately visible texts."""
    seen = set(windows(x, 6))
    flags = []
    for k, run in enumerate(windows(y, 6)):
        if k >= 6:
            seen.add(y[k - 6 : k])
        flags.append(run not in seen and run not in training)
    flags.extend([False] * (len(y) + 1 - len(flags)))
    return tuple(flags)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("splits", choices=("dev", "test"), nargs="+")
    print("split\trows\tprojected\tliteral\tboth\tclear_both\ttrain_sixes\tdev_sixes")
    for part in parser.parse_args().splits:
        corpus = Inventory.read(part)
        masks = Screens.build(corpus)
        n = len(corpus.references)
        print(
            part,
            n,
            len(masks.projected),
            len(masks.literal),
            len(masks.projected & masks.literal),
            n - len(masks.projected | masks.literal),
            len(masks.train),
            len(masks.dev),
            sep="\t",
            flush=True,
        )
