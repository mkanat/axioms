"""Verify novelty independently and test sensitivity to changes of case."""

from __future__ import annotations

import argparse
import subprocess
from array import array
from typing import TYPE_CHECKING

from ai.training.alternates.common import ARTICLES, DATA, compile_scan
from ai.training.alternates.placement.outcomes import read

if TYPE_CHECKING:
    from collections.abc import Iterable
    from pathlib import Path

    from ai.training.alternates.contrast import Pair
    from ai.training.alternates.placement.outcomes import Sequence, Written


def proposed(records: dict[Pair, Written]) -> list[Sequence]:
    """Test the new word after X, or the whole addition after a known bridge."""
    keys = set()
    for (x, _), r in records.items():
        if r.fresh.word:
            keys.add(r.fresh.sequence(x, 1))
        if r.bridge.word:
            keys.add(r.bridge.sequence(x, 2))
    return sorted(keys)


def units(folder: Path) -> list[list[int]]:
    """Read the training IDs for each word or Collection."""
    forms = []
    with (folder / "inventory").open(encoding="ascii") as f:
        for line in f:
            forms.append([i for i in map(int, line.split()[:3]) if i])
    return forms


def scan(
    articles: Path, folder: Path, destination: Path, sequences: Iterable[list[int]]
) -> None:
    """Match by any letter case across the unmodified training sequence."""
    destination.mkdir(parents=True, exist_ok=True)
    selected = set()
    with (destination / "sequences").open("w", encoding="ascii") as out:
        for ids in sequences:
            selected.update(ids)
            print(len(ids), *ids, file=out)
    table: dict[str, int] = {}
    with (folder / "words").open(encoding="utf-8") as f:
        for i, s in enumerate(f):
            if i in selected:
                table.setdefault(s.rstrip("\n").casefold(), len(table) + 1)
    with (
        (folder / "words").open(encoding="utf-8") as f,
        (destination / "folds").open("wb") as out,
    ):
        ids_by_case = array("I", (table.get(s.rstrip("\n").casefold(), 0) for s in f))
        ids_by_case.tofile(out)
    subprocess.run(
        [compile_scan("placement/novel", folder), articles, folder, destination],
        check=True,
    )


def audit(articles: Path, folder: Path) -> None:
    """Use exact letters first, then recheck with case folded."""
    queries = proposed(read(folder))
    forms = units(folder)
    scan(
        articles,
        folder,
        folder,
        ([*forms[x], w, z] if z > 0 else [*forms[x], w] for x, w, z in queries),
    )
    found = variants(queries, folder)
    print(
        len(queries), "verified exact absences", len(found), "seen with different case"
    )


def variants(queries: list[Sequence], folder: Path = DATA) -> dict[Sequence, int]:
    """Retain the first evidence for every spelling seen with different case."""
    with (folder / "variants").open(encoding="ascii") as f:
        return {
            q: r for q, r in zip(queries, map(int, f), strict=True) if r < 2**32 - 1
        }


if __name__ == "__main__":
    argparse.ArgumentParser(description=__doc__).parse_args()
    audit(ARTICLES, DATA)
