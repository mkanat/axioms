"""Verify discovery outputs against both anonymous inventories without addresses."""

from __future__ import annotations

from typing import TYPE_CHECKING

from ai.training.editions.discover.common import project
from ai.training.editions.discover.occurrences import associations
from ai.training.editions.unpaired.controls import load

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.editions.unpaired.controls import Inventories, Slots


def projected(data: Inventories, root: Path) -> None:
    """Verify even the projected rows that did not obtain a pairing."""
    for side, name in enumerate(("left", "right")):
        with (root / f"{name}.txt").open(encoding="utf-8") as words:
            for text, line in zip(data[side], words, strict=True):
                if project(text, "full", side) != tuple(line.split()):
                    raise ValueError(f"Unexpected projection for {name}")


def verify(data: Inventories, root: Path, name: str) -> Slots:
    """Check indices, recorded paths and complete renderings before restoring keys."""
    pairs = load(root / f"{name}.ids")
    paths = associations(root / f"{name}.rows")
    with (root / f"{name}.tsv").open(encoding="utf-8") as texts:
        for (i, j), (x, y, _), text in zip(pairs, paths, texts, strict=True):
            if i < 0 or j < 0 or (i, j) != (x, y):
                raise ValueError("Unknown independent index")
            if text != " ".join(data.left[i]) + "\t" + " ".join(data.right[j]) + "\n":
                raise ValueError("Indices do not recover the offered texts")
    return pairs
