"""Count direct joint exposure to each pair in the complete training corpus."""

from __future__ import annotations

import argparse
import subprocess
from itertools import combinations
from typing import TYPE_CHECKING, NamedTuple

from ai.training.alternates.common import ARTICLES, DATA, compile_scan
from ai.training.alternates.nominate import forecasts

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.alternates.contrast import Pair


class Shared(NamedTuple):
    """Training page counts, first joint witnesses and both sampled page masks."""

    pages: int
    rows: int
    page: int
    row: int
    lower: int
    higher: int


def masks(group: tuple[int, ...], joint: dict[Pair, Shared]) -> dict[int, int]:
    """Exclude every page containing a second offered spelling, in either role."""
    block = dict.fromkeys(group, 0)
    for u, v in combinations(group, 2):
        info = joint[(u, v)]
        block[u] |= info.lower
        block[v] |= info.higher
    return block


def pair(x: int, y: int) -> Pair:
    """Remove any information about direction, choice and rank."""
    return min(x, y), max(x, y)


def requests(folder: Path) -> Iterator[Pair]:
    """Inspect direct exposure for local nominations and donor assignments."""
    for r in forecasts("near", folder):
        for rule in ("aligned", "loose"):
            partner = r.choices[rule].partner
            if partner >= 0:
                yield pair(r.unit, partner)
    with (folder / "donors").open(encoding="ascii") as donors:
        for line in donors:
            x, y = map(int, line.split())
            yield pair(x, y)


def collect(source: Path, folder: Path, task: str) -> None:
    """Accept only sorted pairs of spelling IDs, including contrast questions."""
    if task == "open":
        with (folder / "open.pairs").open("w", encoding="ascii") as out:
            for x, y in sorted(set(requests(folder))):
                print(x, y, file=out)
    subprocess.run(
        [
            compile_scan("shared", folder),
            source,
            folder,
            folder / f"{task}.pairs",
            folder / f"{task}.shared",
        ],
        check=True,
    )


def direct(task: str, folder: Path = DATA) -> dict[Pair, Shared]:
    """Recover unordered training counts and provenance for any manual recheck."""
    with (
        (folder / f"{task}.pairs").open(encoding="ascii") as pairs,
        (folder / f"{task}.shared").open(encoding="ascii") as counts,
    ):
        observed: dict[Pair, Shared] = {}
        for line, numbers in zip(pairs, counts, strict=True):
            x, y = map(int, line.split())
            item = Shared(*map(int, numbers.split()))
            if x >= y or (x, y) in observed or item.rows > item.pages:
                raise ValueError("Bad direct exposure record")
            observed[(x, y)] = item
        return observed


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("task", choices=["open", "dev", "test"])
    collect(ARTICLES, DATA, parser.parse_args().task)
