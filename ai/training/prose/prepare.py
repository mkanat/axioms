"""Keep the same Mass IDs throughout the larger English prose experiment."""

from __future__ import annotations

import argparse
from array import array
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

from ai.training.completion.index import ROOT

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

SOURCE = ROOT / "links"
TRAIN = SOURCE / "index"
DATA = ROOT / "prose"
HERE = Path(__file__).parent
BATCH = 4_000_000


class Stats(NamedTuple):
    """Numbers of articles, nonempty paragraphs and ordinary writing positions."""

    articles: int
    paragraphs: int
    tokens: int


def page_rows(lines: Iterable[str]) -> Iterator[tuple[int, int, int]]:
    """Use only the page ID and its interval of paragraphs."""
    end = 0
    for i, s in enumerate(lines):
        k, _, _, _, a, b, _ = s.split("\t", 6)
        first, stop = int(a), int(b)
        if first != end or stop < first:
            raise ValueError("Page intervals do not partition the paragraphs")
        yield i, int(k), stop - first
        end = stop


def pages(source: Path, dest: Path, split: str) -> tuple[int, int]:
    """Map each paragraph to its article. Empty articles have no occurrences."""
    keys: array[int] = array("I")
    if keys.itemsize != 4:
        raise ValueError("Use four-byte unsigned integers")
    count = 0
    with (
        (source / f"{split}.pages").open(encoding="utf-8") as f,
        (source / f"{split}.ids").open(encoding="ascii") as check,
    ):
        for i, k, n in page_rows(f):
            count += 1
            for _ in range(n):
                if int(next(check)) != k:
                    raise ValueError("Unexpected page ID")
                keys.append(i)
        if next(check, ""):
            raise ValueError("Unassigned paragraph")
    dest.mkdir(parents=True, exist_ok=True)
    with (dest / "pages").open("wb") as stream:
        keys.tofile(stream)
    return count, len(keys)


def vocabulary(index: Path) -> dict[str, int]:
    """Recover the original case-folded order, with End at ID zero."""
    with (index / "words").open(encoding="utf-8") as f:
        ids = {s.rstrip("\n"): i for i, s in enumerate(f)}
    if ids.get("") != 0 or (index / "counts").stat().st_size != 4 * (len(ids) + 1):
        raise ValueError("Mismatched spellings and counts")
    return ids


def letters(words: Iterable[str], out: Path) -> None:
    """Mark Masses composed entirely of letters, without reading any page labels."""
    out.write_bytes(bytes(w.isalpha() for w in words))


def encoded(rows: Iterable[str], ids: dict[str, int], dest: Path) -> int:
    """Append unseen spellings only. Zero is a boundary, never a new Mass."""
    starts: array[int] = array("I")
    chunk: array[int] = array("I", [0, 0])
    total = 0
    with (dest / "text").open("wb") as stream:
        for row in rows:
            start = total + len(chunk)
            starts.append(start)
            for w in row.casefold().split():
                chunk.append(ids.setdefault(w, len(ids)))
            if total + len(chunk) == start:
                raise ValueError("Unexpected empty paragraph")
            chunk.append(0)
            if len(chunk) >= BATCH:
                chunk.tofile(stream)
                total += len(chunk)
                chunk = array("I")
        if chunk:
            chunk.tofile(stream)
            total += len(chunk)
        starts.append(total)
    with (dest / "starts").open("wb") as stream:
        starts.tofile(stream)
    return total - 2 - (len(starts) - 1)


def build(split: str, source: Path = SOURCE, base: Path = DATA) -> Stats:
    """Check every position index against the same stream of article boundaries."""
    dest = base / split
    n, length = pages(source, dest, split)
    index = source / "index"
    if split == "train":
        with (index / "words").open(encoding="utf-8") as f:
            letters((s.rstrip("\n") for s in f), dest / "letters")
        target = index
        size = (target / "text").stat().st_size // 4 - 2 - length
    else:
        ids = vocabulary(index)
        old = len(ids)
        target = dest
        with (source / f"{split}.txt").open(encoding="utf-8") as f:
            size = encoded(f, ids, target)
        with (dest / "new").open("w", encoding="utf-8") as stream:
            for term, i in ids.items():
                if i >= old:
                    print(term, file=stream)
        letters(ids, dest / "letters")
    if (target / "starts").stat().st_size != 4 * (length + 1):
        raise ValueError("Wrong number of paragraphs")
    return Stats(n, length, size)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=["train", "dev", "test"])
    parser.add_argument("--pages-only", action="store_true")
    args = parser.parse_args()
    if args.pages_only:
        print(args.split, pages(SOURCE, DATA / args.split, args.split))
    else:
        print(args.split, build(args.split))
