"""Validate matched frames and every cited endpoint or Collection witness."""

from __future__ import annotations

import argparse
from array import array
from collections import defaultdict
from typing import TYPE_CHECKING

from ai.training.completion.index import ROOT
from ai.training.prose.overlap.audit import STEP, UNAVAILABLE, Records, numbers
from ai.training.prose.overlap.frames.run import QUERY, SITES, frames
from ai.training.prose.overlap.pairs.audit import read

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.prose.overlap.frames.run import Frame


def verify_frame(
    data: Records, f: Frame, pages: memoryview[int], letters: bytes
) -> None:
    """Check margins, article boundaries and identities held through exchange."""
    text = data.text
    upper = (data.train / "counts").stat().st_size // 4 - 1
    for row, p in ((f.row_a, f.a), (f.row_b, f.b)):
        a, b, _ = data.row(row)
        if not a + 16 <= p < b - 16 or any(data.rows[row * 2 : row * 2 + 2]):
            raise ValueError("Row lacks margin or is not clear")
        if not letters[text[p]]:
            raise ValueError("Non-alphabetic central Mass")
        offsets = (-16, -8, *range(-f.k - 1, f.k + 2), 8, 16)
        if any(not 0 < text[p + j] < upper for j in offsets):
            raise ValueError("Unfamiliar Mass in a required position")
    if pages[f.row_a] == pages[f.row_b]:
        raise ValueError("Same article twice")
    for j in range(-f.k - 1, f.k + 2):
        if (text[f.a + j] == text[f.b + j]) != (0 < abs(j) <= f.k):
            raise ValueError("Mismatched local context")


def verify_slot(
    f: Frame, number: int, text: memoryview[int], query: tuple[int, ...]
) -> None:
    """Identify the candidate and its intervening positions by assignment index."""
    d, side, k, x, y, *near = query
    place = f.a if number % 2 == 0 else f.b
    swap = number % 4 >= 2
    target = f.a if (place == f.a) != swap else f.b
    left = number % 8 < 4
    first, last = (
        (text[place - d], text[target]) if left else (text[target], text[place + d])
    )
    if (
        d != (f.k + 1, 8, 16)[number // 8]
        or k != f.k
        or side != left
        or (x, y) != (first, last)
    ):
        raise ValueError("Unexpected origin or assignment")
    inside = (
        list(text[place - k : place])[::-1]
        if left
        else list(text[place + 1 : place + k + 1])
    )
    if near != inside + [0] * (5 - k):
        raise ValueError("Wrong interior Collection")


def verify_queries(data: Records, work: Path) -> None:
    """Check pairings and reconstruct each training query from held-out IDs."""
    pages = numbers(data.root / "prose" / data.split / "pages")
    letters = (data.root / "prose" / data.split / "letters").read_bytes()
    text = data.text
    used = [set[int]() for _ in range(6)]
    sparse = [set[int]() for _ in range(6)]
    queries = read(QUERY, work / "queries")
    n = 0
    for f in frames(work):
        verify_frame(data, f, pages, letters)
        if used[f.k].intersection((f.a, f.b)):
            raise ValueError("Sample reused one position")
        used[f.k].update((f.a, f.b))
        p, q = pages[f.row_a], pages[f.row_b]
        if f.sparse != (p not in sparse[f.k] and q not in sparse[f.k]):
            raise ValueError("Bad disjoint subset")
        if f.sparse:
            sparse[f.k].update((p, q))
        for number in range(24):
            verify_slot(f, number, text, next(queries))
            n += 1
    if next(queries, None) is not None:
        raise ValueError("Extra queries")
    print("queries independently reconstructed", n)


def confirm(training: Path, work: Path) -> None:
    """Check every positive witness, including skipped positions and direction."""
    bins = [array("Q") for _ in range(0, training.stat().st_size // 4, STEP)]
    rows = numbers(work / "queries")
    sites = numbers(work / "sites")
    if len(rows) * 7 != len(sites) * 10:
        raise ValueError("Query and witness tables disagree")
    for i, p in enumerate(sites):
        if p:
            depth = i % 7
            k = rows[10 * (i // 7) + 2]
            if 0 < depth < 6 and (depth > k or not sites[i - 1] or p < sites[i - 1]):
                raise ValueError("A stronger condition preceded its projection")
            bins[p // STEP].append((p << 32) | i)
    with training.open("rb") as stream:
        for j, group in enumerate(bins):
            if not group:
                continue
            lo = j * STEP
            stream.seek(4 * lo)
            text = memoryview(stream.read((STEP + 16) * 4)).cast("I")
            for item in group:
                p = (item >> 32) - lo
                row, depth = divmod(item & UNAVAILABLE, 7)
                start = row * 10
                d, side, _, x, y = rows[start : start + 5]
                if depth == 6:
                    x, y, depth = y, x, 0
                if text[p] != x or text[p + d] != y or 0 in text[p + 1 : p + d]:
                    raise ValueError("Invalid endpoint occurrence")
                for m in range(1, depth + 1):
                    if text[p + d - m if side else p + m] != rows[start + 4 + m]:
                        raise ValueError("Mismatched Collection witness")
    print("verified training witnesses", sum(map(len, bins)))


def match(text: memoryview[int], p: int, q: tuple[int, ...], found: list[int]) -> None:
    """Check every prefix of one requested Collection directly."""
    d, side, k, x, y, *near = q
    if x == text[p + d] and y == text[p] and not found[6]:
        found[6] = p
    if x == text[p] and y == text[p + d]:
        for m in range(k + 1):
            if m and text[p + d - m if side else p + m] != near[m - 1]:
                break
            if not found[m]:
                found[m] = p


def replay(training: Path, work: Path) -> None:
    """Replay every pilot placement by direct endpoint and word comparisons."""
    text = numbers(training)
    queries = list(read(QUERY, work / "queries"))
    pending: dict[tuple[int, int, int], set[int]] = defaultdict(set)
    spans = set[int]()
    for i, (d, _, _, x, y, *_) in enumerate(queries):
        pending[(d, x, y)].add(i)
        pending[(d, y, x)].add(i)
        spans.add(d)
    sites = [[0] * 7 for _ in queries]
    for p, a in enumerate(text):
        if not a:
            continue
        for d in sorted(spans):
            if p + d >= len(text) or 0 in text[p + 1 : p + d + 1]:
                break
            b = text[p + d]
            for i in pending.get((d, a, b), ()):
                match(text, p, queries[i], sites[i])
    for expected, record in zip(sites, read(SITES, work / "sites"), strict=True):
        if tuple(expected) != record:
            raise ValueError("Direct replay disagrees")
    print("pilot query records replayed", len(sites))


def literal(root: Path, split: str, work: Path) -> None:
    """Compare all maximally extended contiguous facts to a second search."""
    widths = numbers(root / "prose" / "literal" / (split + ".one"))[::8]
    sites = read(SITES, work / "sites")
    n = 0
    for f in frames(work):
        for j in range(24):
            record = next(sites)
            if j in {0, 1, 4, 5}:
                request = f.a - f.row_a - 2 if j % 2 == 0 else f.b - f.row_b - 2
                if j >= 4:
                    request += f.k + 1
                if bool(record[f.k]) != (widths[request] >= f.k + 2):
                    raise ValueError("Contiguous witness disagrees")
                n += 1
    if next(sites, None) is not None:
        raise ValueError("Extra witness records")
    print("independent contiguous comparisons", n)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--literal", action="store_true")
    args = parser.parse_args()
    if args.pilot and args.split != "dev":
        parser.error("The pilot includes only development pages")
    root_dir = ROOT / "prose" / "pilot" if args.pilot else ROOT
    result = root_dir / "prose" / "overlap" / "frames" / str(args.split)
    if args.literal:
        literal(root_dir, args.split, result)
    else:
        source = root_dir / "links" / "index" / "text"
        verify_queries(Records(root_dir, args.split), result)
        confirm(source, result)
        if args.pilot:
            replay(source, result)
