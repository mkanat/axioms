"""Publish compact tables from the frozen runs. No decisions are made here."""

from __future__ import annotations

import argparse
import hashlib
from typing import TYPE_CHECKING

from ai.training.corpus.editions.lookup import DEST
from ai.training.editions.discover.book_halves import PARTS
from ai.training.editions.discover.bridges import HELPERS
from ai.training.editions.discover.common import (
    HERE,
    OUT,
    PAIRS,
    PRIMARY,
    panels,
)

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

FOLDERS = (*PAIRS, *(PRIMARY + "/" + k for k in PARTS))
KEEP = {"literal", "topic_either", "gap_either", "edge_either"}
TABLES = HERE / "tables"


def places(split: str) -> Iterator[tuple[str, str, Path]]:
    """Identify the held-out panels for each pair and book split."""
    for key in FOLDERS:
        for panel in panels(key):
            yield key, panel, OUT / key / split / panel


def contents(what: str) -> Iterator[Path]:
    """List only original frozen inputs and outputs, excluding later ratings."""
    if what == "training":
        for key in (*FOLDERS, *HELPERS):
            for f in (OUT / key / "train").iterdir():
                # Secondary editions used as bridges never required these controls.
                if key in HELPERS and f.name.endswith(
                    ("_distinct.words", "_swap.words")
                ):
                    continue
                yield f
    elif what == "development":
        for key, _, folder in places("dev"):
            yield folder / "results.tsv"
            if key in PAIRS:
                yield folder / "paired.tsv"
    elif what == "issued":
        for _, _, folder in places("test"):
            for f in folder.iterdir():
                if (
                    f.suffix in {".bin", ".den", ".txt", ".words"}
                    or f.name == "changes.tsv"
                ):
                    yield f


def record(what: str) -> None:
    """Hash each result in the same filename order as LC_ALL=C sort."""
    target = OUT / (what + ".sha256")
    files = sorted(contents(what), key=str)
    if what == "issued" and sum(p.suffix == ".bin" for p in files) != 333:
        raise ValueError("Expected 333 complete test matrices")
    with target.open("w", encoding="ascii") as summary:
        for path in files:
            with path.open("rb") as f:
                print(
                    hashlib.file_digest(f, "sha256").hexdigest(),
                    "  ",
                    path.relative_to(DEST.parents[2]),
                    sep="",
                    file=summary,
                )
    print(
        hashlib.sha256(target.read_bytes()).hexdigest(),
        target.relative_to(DEST.parents[2]),
        sep="  ",
    )


def include(key: str, table: str, group: str, method: str) -> bool:
    """Keep every primary comparison and every variant on the whole set."""
    if group == "all":
        return True
    if key == PRIMARY:
        if table == "paired":
            return True
        if group in {
            "none",
            "broad",
            "nonempty",
            "clear",
            "broad_clear",
            "per_chapter",
        }:
            return True
        return method in KEEP
    return (
        key in PAIRS and group in {"broad", "broad_clear", "clear"} and method in KEEP
    )


def collect(split: str, table: str) -> None:
    """Combine like records and keep the writer's original values."""
    header = ""
    with (TABLES / f"{split}-{table}.tsv").open("w", encoding="ascii") as f:
        for key, panel, folder in places(split):
            if table == "paired" and key not in PAIRS:
                continue
            data = (folder / (table + ".tsv")).read_text(encoding="ascii").splitlines()
            if not header:
                header = data[0]
                print("editions", "panel", header, sep="\t", file=f)
            elif data[0] != header:
                raise ValueError("Incompatible tables")
            for row in data[1:]:
                group, method, *_ = row.split("\t")
                if include(key, table, group, method):
                    print(key, panel, row, sep="\t", file=f)


def tables() -> None:
    """Summarize variant outcomes and numbers of original links."""
    TABLES.mkdir(exist_ok=True)
    for split in ("dev", "test"):
        for table in ("results", "paired"):
            collect(split, table)
    with (TABLES / "links.tsv").open("w", encoding="ascii") as f:
        print("editions", "rule", "links", sep="\t", file=f)
        for key in FOLDERS:
            for path in sorted((OUT / key / "train").glob("*.words")):
                n = len(path.read_text(encoding="utf-8").splitlines())
                print(key, path.stem, n, sep="\t", file=f)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("what", choices=("training", "development", "issued", "tables"))
    action = parser.parse_args().what
    if action == "tables":
        tables()
    else:
        record(action)
