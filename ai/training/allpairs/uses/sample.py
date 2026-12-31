"""Prepare sparse lookups for the held-out panels."""

from __future__ import annotations

import argparse
import subprocess
from collections import Counter
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.allpairs.uses.global_pairs import COUNT, WIDTH, chunks, distances
from ai.training.completion.index import Index
from ai.training.homographs.evidence import COMMON
from ai.training.homographs.panel import CAP, ROOT, occurrences

if TYPE_CHECKING:
    from ai.training.homographs.panel import Use

TEMP = Path("tmp/symbols/allpairs/uses")


def cues(index: Index, name: int, use: Use) -> set[int]:
    """Visible context."""
    return {
        x
        for x in index.encode(use.left + use.right)
        if x > 0
        and x != name
        and index.frequency(x) <= COMMON
        and index.words[x].isalpha()
    }


def pages(index: Index, split: str) -> dict[int, list[Use]]:
    """Use exactly the old random panel before label filtering."""
    return {
        index.ids[p.mass.casefold()]: us[:CAP] for p, us in occurrences(split).items()
    }


def option() -> str:
    """Select a panel."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    return str(parser.parse_args().split)


def accelerated(groups: list[set[int]], text: Path) -> dict[int, Counter[int]]:
    """Use the compiled helper on a little-endian or native-endian local index."""
    group_lines = "".join(" ".join(map(str, sorted(group))) + "\n" for group in groups)
    result = subprocess.run(
        [TEMP / "scan", text],
        text=True,
        input=group_lines,
        stdout=subprocess.PIPE,
        check=True,
    )
    rows = {x: Counter[int]() for group in groups for x in group}
    for line in result.stdout.splitlines():
        x, y, n, bits = map(int, line.split())
        rows[x][y] = n * COUNT + bits
        rows[y][x] = n * COUNT + (bits >> WIDTH) + ((bits << WIDTH) % COUNT)
    return rows


if __name__ == "__main__":
    split = option()
    index = Index(ROOT / "index")
    groups = [
        set().union(*(cues(index, w, u) for u in uses))
        for w, uses in pages(index, split).items()
    ]
    # Avoid retaining the vocabulary during counting.
    del index
    rows = (
        accelerated(groups, ROOT / "index" / "text")
        if (TEMP / "scan").exists()
        else distances(groups, chunks())
    )
    TEMP.mkdir(parents=True, exist_ok=True)
    with (TEMP / f"{split}.tsv").open("w", encoding="utf-8") as out:
        for x, row in rows.items():
            for y, n in row.items():
                print(x, y, n, file=out)
