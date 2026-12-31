"""Look for the actual longer Mass in separate pages without the short one."""

from __future__ import annotations

import subprocess
from collections import Counter, defaultdict
from functools import cache
from itertools import groupby
from pathlib import Path

from ai.training.corpus.articles.prepare import DEST
from ai.training.initials.expand.observe import ROOT, observed

CATALOG = ROOT / "names.tsv"
COLLECTIONS = ROOT / "expanded"


def collect() -> None:
    """Require the exact spelling previously witnessed beside the initials."""
    counts: dict[str, Counter[str]] = defaultdict(Counter)
    options: dict[tuple[str, str], set[str]] = defaultdict(set)
    for _, records in groupby(observed("train"), key=lambda r: r.page):
        paired: dict[str, set[str]] = defaultdict(set)
        for r in records:
            paired[r.short].add(r.spelling)
        for x, forms in paired.items():
            names = {s.casefold() for s in forms}
            if len(names) != 1:
                continue
            form = next(iter(names))
            counts[x][form] += 1
            options[(x, form)].update(forms)
    i = 0
    with CATALOG.open("w", encoding="utf-8") as out:
        for x, labels in sorted(counts.items()):
            if sum(n >= 2 for n in labels.values()) < 2:
                continue
            for label in sorted(labels):
                for spelling in sorted(options[(x, label)]):
                    out.write(f"{i}\t{x}\t{spelling}\n")
                i += 1
    print(i, "distinct full forms", flush=True)


@cache
def names() -> dict[int, tuple[str, str]]:
    """Identify case variants by their shared number."""
    result: dict[int, tuple[str, str]] = {}
    with CATALOG.open(encoding="utf-8") as f:
        for line in f:
            number, short, form = line.rstrip("\n").split("\t")
            pair = short, form.casefold()
            if result.setdefault(int(number), pair) != pair:
                raise ValueError("Two different expansions share a key")
    return result


def build() -> None:
    """Write the signed columns of the first long-form use per article."""
    COLLECTIONS.mkdir(exist_ok=True, parents=True)
    exe = ROOT / "long"
    subprocess.run(
        [
            "g++",
            "-std=c++20",
            "-Wall",
            "-Wextra",
            "-Werror",
            "-O3",
            Path(__file__).with_name("long.cpp"),
            "-o",
            exe,
        ],
        check=True,
    )
    subprocess.run(
        [exe, CATALOG, DEST / "train.pages", DEST / "train.txt", COLLECTIONS],
        check=True,
    )


if __name__ == "__main__":
    collect()
    build()
