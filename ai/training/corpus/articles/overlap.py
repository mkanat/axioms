"""Find repeated paragraphs and exact spans across the full article splits."""

from __future__ import annotations

import argparse
import heapq
from array import array
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from itertools import groupby
from multiprocessing import get_context
from operator import itemgetter
from typing import TYPE_CHECKING, NamedTuple

from ai.training.completion.index import Index
from ai.training.corpus.articles.index import shards
from ai.training.corpus.articles.lookup import Articles
from ai.training.corpus.articles.prepare import DEST

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.corpus.articles.index import Shard

BLOCK = 16
LIMIT = 2 * BLOCK
UNKNOWN = (1 << 32) - 1
OUT = DEST / "overlap"


class Match(NamedTuple):
    """Keep a witness for a whole repeated row or one longest repeated span."""

    width: int
    whole: bool
    start: int
    train_row: int
    train_start: int

    def label(self) -> str:
        """Write local paragraph positions and the global row in training."""
        return f"{self.width}\t{int(self.whole)}\t{self.start}\t{self.train_row}\t{self.train_start}"


def positions(t: Index, block: array[int]) -> Iterator[int]:
    """Find every occurrence of one block using its rarest final origin."""
    if UNKNOWN in block:
        return
    size = len(block)
    if size < 3:
        for pos in t.witnesses(block, size):
            if t.text[pos - size]:
                break
            yield pos - size + 1
        return
    i = min(range(2, size), key=lambda j: t.frequency(block[j]))
    posts = t.witnesses(block[i - 2 : i + 1], 3)
    if len(posts) > 64:
        for j in range(2, size):
            if j == i:
                continue
            other = t.witnesses(block[j - 2 : j + 1], 3)
            if len(other) < len(posts):
                posts, i = other, j
                if len(posts) < 8:
                    break
    for pos in posts:
        left = pos - i
        if left >= 2 and t.text[left : left + size] == block:
            yield left


def locate(t: Index, words: array[int], offset: int = 0) -> Match | None:
    """Use disjoint 16-token anchors to cover every shared run of length 32+."""
    n = len(words)
    if n == 0:
        return None
    if n < LIMIT:
        for at in positions(t, words):
            if not t.text[at - 1] and not t.text[at + n]:
                return Match(
                    n, whole=True, start=0, train_row=offset + t.row(at), train_start=0
                )
        return None
    best = None
    for i in range(0, n - BLOCK + 1, BLOCK):
        for at in positions(t, words[i : i + BLOCK]):
            if i >= BLOCK and t.text[at - BLOCK : at] == words[i - BLOCK : i]:
                continue
            a, b = i, i + BLOCK
            d = at - i
            while a and t.text[d + a - 1] == words[a - 1]:
                a -= 1
            while b < n and t.text[d + b] == words[b]:
                b += 1
            if b - a < LIMIT:
                continue
            row = t.row(at)
            whole = b - a == n and not t.text[d - 1] and not t.text[d + n]
            hit = Match(b - a, whole, a, offset + row, d + a - t.starts[row])
            if whole:
                return hit
            if best is None or hit.width > best.width:
                best = hit
    return best


def search(t: Index, offset: int, line: str) -> Match | None:
    """Keep an unseen spelling distinct from zero at the row boundary."""
    return locate(
        t, array("I", (t.ids.get(w, UNKNOWN) for w in line.casefold().split())), offset
    )


def scan(t: Index, offset: int, split: str, output: Path) -> None:
    """Check one training part, reusing matches for repeated short headings."""

    @lru_cache(maxsize=50_000)
    def cached(line: str) -> Match | None:
        return search(t, offset, line)

    with (
        (DEST / f"{split}.txt").open(encoding="utf-8") as rows,
        output.open("w", encoding="utf-8") as report,
    ):
        for i, line in enumerate(rows):
            hit = cached(line) if len(line) < 128 else search(t, offset, line)
            if hit is not None:
                report.write(f"{i}\t{hit.label()}\n")
            if i % 250_000 == 249_999:
                print(output.name, i + 1, flush=True)


def find(item: tuple[Shard, str]) -> None:
    """Read the same training index in both holdout scans."""
    part, split = item
    scan(Index(part.directory), part.first, split, OUT / f"{split}.{part.name}.tsv")


def read(path: Path) -> Iterator[tuple[int, Match]]:
    """Load the sparse witness file in paragraph order."""
    with path.open(encoding="utf-8") as stream:
        for line in stream:
            r, n, full, start, train, off = map(int, line.split())
            yield r, Match(n, bool(full), start, train, off)


def merge(sources: list[Path], dest: Path) -> None:
    """Keep one maximum per query across all training parts."""
    rows = heapq.merge(*(read(path) for path in sources), key=itemgetter(0))
    with dest.open("w", encoding="utf-8") as stream:
        for i, cases in groupby(rows, key=itemgetter(0)):
            hit = max((m for _, m in cases), key=lambda m: (m.width, m.whole))
            stream.write(f"{i}\t{hit.label()}\n")


def totals(split: str) -> None:
    """Separate short headings and long prose by observed lengths alone."""
    locations = Articles(split)
    found = read(OUT / f"{split}.tsv")
    next_row = next(found, None)
    results: dict[str, Counter[str]] = defaultdict(Counter)
    touched: set[int] = set()
    page = 0
    with (DEST / f"{split}.txt").open("rb") as stream:
        for i, line in enumerate(stream):
            if i == locations.rows[page + 1]:
                page += 1
            lead = i == locations.rows[page]
            n = line.count(b" ") + int(len(line) > 1)
            hit = next_row[1] if next_row and next_row[0] == i else None
            if hit:
                if hit.width >= LIMIT:
                    touched.add(page)
                next_row = next(found, None)
            size = "short" if n < 8 else "middle" if n < LIMIT else "long"
            for k in (
                "all",
                "lead" if lead else "body",
                ("lead." if lead else "body.") + size,
            ):
                row = results[k]
                row["rows"] += 1
                row["tokens"] += n
                if hit:
                    row["whole"] += hit.whole
                    row["whole_tokens"] += n * hit.whole
                    row["any"] += 1
                    row["span"] += hit.width >= LIMIT
                    row["covered"] += hit.width
    if next_row is not None:
        raise ValueError("Unknown query location")
    print(split, len(touched), "pages with long matches")
    for name, counts in sorted(results.items()):
        print(name, dict(counts))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--part", action="append")
    parser.add_argument("--report", action="store_true")
    parser.add_argument("--workers", type=int, default=1, choices=(1, 2))
    args = parser.parse_args()
    parts = shards()
    OUT.mkdir(exist_ok=True)
    holdouts = ("dev", "test")
    if not args.report:
        for part in parts:
            if args.part and part.name not in args.part:
                continue
            if args.workers == 1:
                table = Index(part.directory)
                for split in holdouts:
                    scan(table, part.first, split, OUT / f"{split}.{part.name}.tsv")
                del table
            else:
                with ProcessPoolExecutor(
                    max_workers=2, mp_context=get_context("spawn")
                ) as pool:
                    list(pool.map(find, [(part, split) for split in holdouts]))
    if not args.part:
        for split in holdouts:
            merge([OUT / f"{split}.{s.name}.tsv" for s in parts], OUT / f"{split}.tsv")
            totals(split)
