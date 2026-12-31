"""Rebuild a disjoint source and target collection inside the training articles."""

from __future__ import annotations

import hashlib
import subprocess
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.corpus.articles.lookup import Articles
from ai.training.corpus.articles.prepare import DEST
from ai.training.initials.expand.align import Groups
from ai.training.initials.expand.context import INITIALS, examples
from ai.training.initials.expand.observe import ROOT

if TYPE_CHECKING:
    from ai.training.initials.expand.context import Example

FOLDER = ROOT / "internal"
EXPANDED = FOLDER / "expanded"
LIST = FOLDER / "source"
CATALOG = FOLDER / "names.tsv"


def origin(page_id: int) -> bool:
    """Choose the source half by page ID, independently of article order."""
    return hashlib.sha256(f"expand-replay/{page_id}".encode()).digest()[0] < 128


def partition(mask: bytes, first: str) -> tuple[Groups, dict[str, list[Example]]]:
    """Recover only previously determined observations internal to each article."""
    source: list[Example] = []
    held: list[Example] = []
    for row in examples("train", first):
        if mask[row.page]:
            source.append(row)
        elif row.kind == "later" and not row.seen:
            held.append(row)
    training = Groups(source)
    queries: dict[str, list[Example]] = {}
    for r in held:
        if r.prompt.short in training.earlier:
            queries.setdefault(r.prompt.short, []).append(r)
    return training, queries


def prepare() -> None:
    """Index every exact case variant observed in the source's first paired names."""
    EXPANDED.mkdir(exist_ok=True, parents=True)
    mask = bytes(origin(i) for i in Articles("train").ids)
    LIST.write_bytes(mask)
    print("pages", len(mask), sum(mask), len(mask) - sum(mask), flush=True)
    n = types = linked = held = 0
    with CATALOG.open("w", encoding="utf-8") as out:
        for j in INITIALS:
            training, queries = partition(mask, j)
            types += len(training.earlier)
            held += sum(map(len, queries.values()))
            for short, cases in sorted(training.earlier.items()):
                labels: dict[str, set[str]] = {}
                linked += len(cases)
                for r in cases:
                    labels.setdefault(r.spelling.casefold(), set()).add(r.spelling)
                for _, options in sorted(labels.items()):
                    for name in sorted(options):
                        out.write(f"{n}\t{short}\t{name}\n")
                    n += 1
            del training, queries
    print("shorts", types, "names", n, "paired", linked, "later", held, flush=True)
    exe = FOLDER / "long"
    subprocess.run(
        ["g++", "-std=c++20", "-O3", Path(__file__).parents[1] / "long.cpp", "-o", exe],
        check=True,
    )
    subprocess.run(
        [exe, CATALOG, DEST / "train.pages", DEST / "train.txt", EXPANDED],
        check=True,
    )


if __name__ == "__main__":
    prepare()
