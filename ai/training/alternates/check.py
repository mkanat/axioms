"""Audit page boundaries, first-use sampling and the two windows against raw text."""

from __future__ import annotations

import argparse
import random
from struct import Struct
from typing import TYPE_CHECKING, NamedTuple

from ai.training.alternates.common import ARTICLES, DATA
from ai.training.alternates.terms import registry
from ai.training.corpus.articles.lookup import Articles

if TYPE_CHECKING:
    from pathlib import Path


RECORD = Struct("=11I")


class Location(NamedTuple):
    """An occurrence in a training page and the eight surrounding symbols."""

    page: int
    row: int
    offset: int
    symbols: tuple[int, ...]


def observe(words: list[str], position: int, width: int) -> tuple[str, ...]:
    """Check windows directly in the independent source."""
    return tuple(
        words[q] if 0 <= q < len(words) else ""
        for d in (-2, -1, 1, 2, -8, -7, 7, 8)
        for q in (position + d + (width - 1 if d > 0 else 0),)
    )


def read(folder: Path, size: int, total: int) -> dict[int, Location]:
    """Inspect all pages for uniqueness and draw occurrences for full checking."""
    path = folder / "sample"
    if path.stat().st_size != RECORD.size * total:
        raise ValueError("Invalid sample size")
    rng = random.Random(1234)  # ruff: ignore[suspicious-non-cryptographic-random-usage] - Audit sample.
    requested = set(rng.sample(range(total), 10_000))
    retained: dict[int, Location] = {}
    index = 0
    prev = -1
    with path.open("rb") as f:
        while block := f.read(RECORD.size * 65536):
            for page, row, offset, *ids in RECORD.iter_unpack(block):
                if index % size and page <= prev:
                    raise ValueError("Duplicated or unordered page in sample")
                if index in requested:
                    retained[index] = Location(page, row, offset, tuple(ids))
                prev = page
                index += 1
    return retained


def check() -> None:
    """Recover raw positions without relying on the encoded corpus."""
    forms = registry()
    retained = read(DATA, 64, 64 * len(forms))
    needed = {i for loc in retained.values() for i in loc.symbols}
    with (DATA / "words").open(encoding="utf-8") as f:
        names = {i: s.rstrip("\n") for i, s in enumerate(f) if i in needed}
    table = Articles("train")
    with (ARTICLES / "train.txt").open("rb") as raw:
        for index, loc in sorted(retained.items(), key=lambda p: p[1].page):
            p = loc.page
            raw.seek(table.offsets[p])
            data = (
                raw.read(table.offsets[p + 1] - table.offsets[p]).decode().splitlines()
            )
            start = table.rows[p]
            expected = forms[index // 64].text
            count = len(expected.split())
            for r, text in enumerate(data, start):
                if " " + expected + " " in " " + text + " ":
                    words = text.split()
                    at = next(
                        i
                        for i in range(len(words))
                        if words[i : i + count] == expected.split()
                    )
                    if (r, at) != (loc.row, loc.offset):
                        raise ValueError("Position disagrees with source")
                    if observe(words, at, count) != tuple(
                        names[i] for i in loc.symbols
                    ):
                        raise ValueError("Window crosses an edge or has wrong sign")
                    break
            else:
                raise ValueError("Missing training occurrence")
    print(len(forms), "sorted samples", len(retained), "raw position checks")


if __name__ == "__main__":
    argparse.ArgumentParser(description=__doc__).parse_args()
    check()
