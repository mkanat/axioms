"""Compare every proposed correspondence without the editorial reference keys."""

from __future__ import annotations

import argparse
import subprocess
from collections import defaultdict
from typing import TYPE_CHECKING

from ai.training.corpus.editions.lookup import DEST
from ai.training.editions.discover.common import (
    OUT,
    PRIMARY,
    compile_study,
    independent,
    pair,
    panels,
    rules,
)
from ai.training.editions.discover.endings import generate

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator
    from pathlib import Path


def like(x: str, y: str) -> bool:
    """Check matching initial and final letters without counting overlap twice."""
    end = min(len(x), len(y))
    left = 0
    while left < end and x[left] == y[left]:
        left += 1
    right = 0
    while left + right < end and x[-right - 1] == y[-right - 1]:
        right += 1
    return left + right >= 3 and 3 * (left + right) >= 2 * max(len(x), len(y))


def spellings(left: Iterable[str], right: Iterable[str]) -> Iterator[tuple[str, str]]:
    """All spelling matches must share either the first or last two letters."""
    starts: dict[str, set[str]] = defaultdict(set)
    ends: dict[str, set[str]] = defaultdict(set)
    for w in right:
        if len(w) >= 3:
            starts[w[:2]].add(w)
            ends[w[-2:]].add(w)
    for x in sorted(set(left)):
        if len(x) < 3:
            continue
        for y in sorted(starts[x[:2]] | ends[x[-2:]]):
            if x != y and like(x, y):
                yield x, y


def run(program: Path, key: str, split: str, panel: str) -> None:
    """Emit complete comparison tables and their denominators."""
    src = OUT / key / "train"
    dest = src.parent / split / panel
    dest.mkdir(parents=True, exist_ok=True)
    train = []
    tests = []
    for side, name in enumerate(pair(key)):
        train.append(src / f"{name}.txt")
        passage = dest / f"{name}.txt"
        independent(DEST / f"{split}.{name}.txt", passage, panel, side)
        tests.append(passage)
    left, right = (set(p.read_text(encoding="utf-8").split()) for p in tests)
    with (dest / "letters.words").open("w", encoding="utf-8") as f:
        for x, y in spellings(left, right):
            print(x, y, sep="\t", file=f)
    if key == PRIMARY:
        generate(src, dest, left, right)
    if panel != "full" and left & right:
        raise ValueError("Spellings cross the partition")
    print(key, split, panel, flush=True)
    subprocess.run([program, *train, *tests, src, dest, *rules(key, panel)], check=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=["dev", "test"])
    parser.add_argument("pair", nargs="*", default=[PRIMARY])
    parser.add_argument("--panel", choices=["full", "even", "odd"])
    args = parser.parse_args()
    command = compile_study("write")
    for k in args.pair:
        for p in (args.panel,) if args.panel else panels(k):
            run(command, k, args.split, p)
