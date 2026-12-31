"""Build ordinary signed-position indices on whole articles in bounded parts."""

from __future__ import annotations

import argparse
import subprocess
import tempfile
from bisect import bisect_left
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_context
from pathlib import Path
from typing import NamedTuple

from ai.training.completion import build_large
from ai.training.completion.index import Index
from ai.training.corpus.articles.lookup import Articles
from ai.training.corpus.articles.prepare import DEST

LIMIT = 1_000_000_000


class Shard(NamedTuple):
    """Rows and pages in the split use global offsets, while Index uses local rows."""

    name: str
    directory: Path
    first: int
    stop: int
    tokens: int
    pages: int
    begin: int
    end: int

    def global_row(self, local: int) -> int:
        """Map an Index row number to the shared paragraph number."""
        if not 0 <= local < self.stop - self.first:
            raise IndexError(local)
        return self.first + local


def shards(dest: Path = DEST, limit: int = LIMIT) -> list[Shard]:
    """Cut after the first complete page reaching the target number of tokens."""
    if limit <= 0:
        raise ValueError("Each index requires at least one token")
    a = Articles("train", dest)
    result: list[Shard] = []
    i = 0
    while i < len(a):
        j = min(len(a), bisect_left(a.amount, a.amount[i] + limit, i + 1))
        name = f"{len(result):02d}"
        size = a.amount[j] - a.amount[i]
        if size + a.rows[j] - a.rows[i] + 2 >= 1 << 32:
            raise ValueError("Too many positions for a single part")
        result.append(
            Shard(
                name,
                dest / "index" / name,
                a.rows[i],
                a.rows[j],
                size,
                j - i,
                a.offsets[i],
                a.offsets[j],
            )
        )
        i = j
    return result


def copy_rows(source: Path, start: int, end: int, dest: Path) -> None:
    """Take exactly the lines that fall in the shard, without retokenizing."""
    if not 0 <= start < end:
        raise ValueError("Invalid input extent")
    with source.open("rb") as rows, dest.open("wb") as out:
        rows.seek(start)
        left = end - start
        while left:
            block = rows.read(min(1 << 23, left))
            if not block:
                raise ValueError("Truncated article text")
            out.write(block)
            left -= len(block)


def encode(item: Shard) -> None:
    """Reuse the original on-disk format and release the temporary row copy."""
    base = item.directory.parent
    item.directory.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=base) as tmp:
        fragment = Path(tmp) / "paragraphs"
        copy_rows(base.parent / "train.txt", item.begin, item.end, fragment)
        build_large.prepare(fragment, item.directory)
    print("Encoded", item.name, item.tokens, "tokens", flush=True)


def audit(item: Shard) -> None:
    """Verify row boundaries at every article, plus sampled position lookups."""
    t = Index(item.directory)
    if len(t.positions) != item.tokens or len(t.starts) != item.stop - item.first + 1:
        raise ValueError("Inconsistent token or row totals")
    a = Articles("train", item.directory.parent.parent)
    n = a.by_row(item.first).number
    if a.rows[n] != item.first or a.rows[n + item.pages] != item.stop:
        raise ValueError("A part cuts through an article")
    for i in range(n, n + item.pages + 1):
        row = a.rows[i] - item.first
        if t.starts[row] != 2 + row + a.amount[i] - a.amount[n]:
            raise ValueError(f"Inconsistent page boundary at {i}")
    build_large.audit(t)


def build(parts: list[Shard], workers: int, *, sort_only: bool) -> None:
    """Encode several parts in parallel, then sort positions one part at a time."""
    if not sort_only:
        with ProcessPoolExecutor(
            max_workers=workers, mp_context=get_context("spawn")
        ) as pool:
            list(pool.map(encode, parts))
    with tempfile.TemporaryDirectory(dir=parts[0].directory.parent) as tmp:
        exe = Path(tmp) / "order"
        subprocess.run(
            [
                "g++",
                "-O3",
                "-std=c++20",
                Path(build_large.__file__).with_name("order.cpp"),
                "-o",
                exe,
            ],
            check=True,
        )
        for item in parts:
            subprocess.run([exe, item.directory], check=True)
            audit(item)
            print("Ready", item.name, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workers", type=int, default=2)
    parser.add_argument("--part", action="append", help="Build just this part, e.g. 00")
    parser.add_argument("--sort-only", action="store_true")
    parser.add_argument("--list", action="store_true")
    args = parser.parse_args()
    selected = [s for s in shards() if not args.part or s.name in args.part]
    if not selected or (args.part and len(selected) != len(args.part)):
        parser.error("Unknown or duplicated part")
    for item in selected:
        print(item, flush=True)
    if not args.list:
        build(selected, args.workers, sort_only=args.sort_only)
