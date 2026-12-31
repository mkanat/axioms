"""Give the same folded training Mass the same ID across the four article indices."""

from __future__ import annotations

from array import array
from typing import TYPE_CHECKING

from ai.training.completion.index import ROOT
from ai.training.corpus.articles.index import shards

if TYPE_CHECKING:
    from pathlib import Path

OUT = ROOT / "readings"
LINKS = ROOT / "links"
RADIUS = 6


def merge(path: Path, ids: dict[str, int], totals: array[int]) -> array[int]:
    """Map one complete index, including its boundary ID at zero."""
    counts = memoryview((path / "counts").read_bytes()).cast("I")
    mapping: array[int] = array("I")
    with (path / "words").open(encoding="utf-8") as f:
        for i, row in enumerate(f):
            word = row.removesuffix("\n")
            number = ids.setdefault(word, len(ids))
            if number == len(totals):
                totals.append(0)
            totals[number] += counts[i + 1] - counts[i]
            mapping.append(number)
    if len(mapping) + 1 != len(counts) or mapping[0] != 0 or ids[""] != 0:
        raise ValueError("Training vocabulary and counts disagree")
    return mapping


def unify() -> None:
    """Store full frequencies, spelling IDs and per-shard ID translations."""
    OUT.mkdir(exist_ok=True, parents=True)
    ids: dict[str, int] = {}
    totals: array[int] = array("I")
    parts = shards()
    for part in parts:
        local = merge(part.directory, ids, totals)
        with (OUT / f"{part.name}.ids").open("wb") as f:
            local.tofile(f)
        print(part.name, len(local) - 1, len(ids) - 1, flush=True)
    n = sum(totals)
    if n != sum(p.tokens for p in parts):
        raise ValueError("Frequency mismatch")
    with (OUT / "words").open("w", encoding="utf-8") as words:
        words.writelines(w + "\n" for w in ids)
    with (OUT / "counts").open("wb") as counts:
        totals.tofile(counts)
    print(len(ids) - 1, "distinct Masses in", n, "training tokens")


if __name__ == "__main__":
    unify()
