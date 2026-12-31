"""Measure occurrence joins and explicit directed witnesses on prepared corpora."""

from __future__ import annotations

import argparse
import json
from array import array
from bisect import bisect_left
from collections import Counter
from itertools import groupby, pairwise, product
from pathlib import Path
from resource import RUSAGE_SELF, getrusage
from tempfile import TemporaryDirectory
from time import process_time
from typing import TYPE_CHECKING

from ai.training.completion.index import ROOT, Index, build

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

type Query = tuple[int, int]


def size(folder: Path) -> int:
    """Count logical bytes of ordinary files."""
    return sum(p.stat().st_size for p in folder.iterdir() if p.is_file())


def inventory(starts: Iterable[int]) -> dict[str, int]:
    """Count directed pair and third-position cells without expanding them."""
    lengths = Counter(b - a - 1 for a, b in pairwise(starts))
    longest = max(lengths)
    return {
        "rows": sum(lengths.values()),
        "longest": longest,
        "tokens": sum(n * c for n, c in lengths.items()),
        "pairs": sum(n * n * c for n, c in lengths.items()),
        "thirds": sum(n**3 * c for n, c in lengths.items()),
        "distinct_triples": sum(n * (n - 1) * (n - 2) * c for n, c in lengths.items()),
        "longest_thirds": longest**3,
    }


def equal(actual: object, expected: object) -> None:
    """Fail closed even under python -O."""
    if actual != expected:
        raise ValueError("Witness discrepancy")


def materialize(t: Index, folder: Path) -> dict[str, int]:
    """Write a sparse pair directory and a list of position pairs per cell."""
    offsets = array("I", [0])
    targets = array("I")
    ends = array("I", [0])
    thirds = gaps = 0
    with (folder / "pairs").open("wb") as output:
        for a in range(1, len(t.words)):
            cells: dict[int, array[int]] = {}
            for i in sorted(t.witnesses([a], 1)):
                r = t.row(i)
                start, stop = t.starts[r : r + 2]
                for j in range(start, stop - 1):
                    b = t.text[j]
                    if b not in cells:
                        cells[b] = array("Q")
                    cells[b].append((i << 32) | j)
            for b, cell in sorted(cells.items()):
                seen: set[int] = set()
                for pair in cell:
                    i = pair >> 32
                    r = t.row(i)
                    thirds += t.starts[r + 1] - t.starts[r] - 1
                    seen.add((pair & 0xFFFFFFFF) - i)
                gaps += len(seen)
                targets.append(b)
                ends.append(ends[-1] + len(cell))
                output.write(cell)
            offsets.append(len(targets))
    for name, data in [("offsets", offsets), ("targets", targets), ("ends", ends)]:
        (folder / name).write_bytes(data.tobytes())
    return {
        "cells": len(targets),
        "gaps": gaps,
        "pairs": ends[-1],
        "thirds": thirds,
        "pair_index_bytes": size(folder),
    }


class Explicit:
    """Packed row pointers, sorted target IDs, list boundaries and witnesses."""

    def __init__(self, folder: Path):
        """Load the directory and pair payload into RAM."""
        self.offsets: array[int] = array("I", (folder / "offsets").read_bytes())
        self.targets: array[int] = array("I", (folder / "targets").read_bytes())
        self.ends: array[int] = array("I", (folder / "ends").read_bytes())
        self.pairs: array[int] = array("Q", (folder / "pairs").read_bytes())

    def query(self, a: int, b: int) -> array[int]:
        """Copy the requested cell to a packed output."""
        lo, hi = self.offsets[a - 1 : a + 1]
        k = bisect_left(self.targets, b, lo, hi)
        if k == hi or self.targets[k] != b:
            return array("Q")
        return self.pairs[self.ends[k] : self.ends[k + 1]]


def factors(t: Index, a: int, b: int) -> Iterator[tuple[int, list[int], list[int]]]:
    """Return each contributing row once, with both position lists."""
    swap = t.frequency(a) > t.frequency(b)
    anchor, other = (b, a) if swap else (a, b)
    for r, positions in groupby(sorted(t.witnesses([anchor], 1)), t.row):
        left = list(positions)
        if a == b:
            yield r, left, left
            continue
        start, stop = t.starts[r : r + 2]
        right = [j for j in range(start, stop - 1) if t.text[j] == other]
        if right:
            yield (r, right, left) if swap else (r, left, right)


def join(t: Index, a: int, b: int) -> array[int]:
    """Expand only the requested witnesses, in row and position order."""
    return array(
        "Q",
        (
            (i << 32) | j
            for _, left, right in factors(t, a, b)
            for i in left
            for j in right
        ),
    )


def reference(t: Index, keys: list[Query]) -> dict[Query, array[int]]:
    """Collect selected pairs directly from the token stream without postings."""
    result = {key: array("Q") for key in keys}
    targets: dict[int, set[int]] = {}
    for a, b in keys:
        targets.setdefault(a, set()).add(b)
    for start, stop in pairwise(t.starts):
        row = t.text[start : stop - 1].tolist()
        for i, a in enumerate(row, start):
            if a in targets:
                allowed = targets[a]
                for j, b in enumerate(row, start):
                    if b in allowed:
                        result[(a, b)].append((i << 32) | j)
    return result


def compare(
    t: Index, keys: list[Query], explicit: Explicit | None
) -> dict[str, int | float]:
    """Time full result construction separately from equality checks."""
    counts = 0
    direct = implicit = stored = 0.0
    # Keep the largest comparison batch below the scratch RAM budget.
    for k in range(0, len(keys), 128):
        batch = keys[k : k + 128]
        start = process_time()
        wanted = reference(t, batch)
        direct += process_time() - start
        for a, b in batch:
            start = process_time()
            result = join(t, a, b)
            implicit += process_time() - start
            counts += len(result)
            equal(result, wanted[(a, b)])
            del result
            if explicit is not None:
                start = process_time()
                result = explicit.query(a, b)
                stored += process_time() - start
                equal(result, wanted[(a, b)])
        del wanted
    report: dict[str, int | float] = {
        "queries": len(keys),
        "pairs": counts,
        "scan_s": direct,
        "join_s": implicit,
    }
    if explicit is not None:
        report["explicit_s"] = stored
    return report


def histogram(t: Index, a: int, b: int, *, expanded: bool) -> Counter[int]:
    """Count third Masses across complete pair-aligned rows, endpoints included."""
    counts: Counter[int] = Counter()
    for r, left, right in factors(t, a, b):
        start, stop = t.starts[r : r + 2]
        row = t.text[start : stop - 1].tolist()
        if expanded:
            for _ in product(left, right):
                counts.update(row)
        else:
            weight = len(left) * len(right)
            for word in row:
                counts[word] += weight
    return counts


def benchmark(t: Index, explicit: Explicit | None) -> None:
    """Exercise frequent, long and mixed queries."""
    common = sorted(range(1, len(t.words)), key=t.frequency, reverse=True)[:4]
    lo, hi = max(pairwise(t.starts), key=lambda p: p[1] - p[0])
    long = [t.text[i] for i in (lo, lo + (hi - lo - 1) // 2, hi - 2)]
    top = common[0]
    print(
        json.dumps(
            {"common": [t.words[i] for i in common], "top_frequency": t.frequency(top)}
        )
    )
    for name, keys in [
        ("common", list(product(common, common))),
        ("long", list(product(long, long))),
        ("mixed", [(a, top) for a in range(1, 1001)]),
    ]:
        print(json.dumps({name: compare(t, keys, explicit)}), flush=True)
    start = process_time()
    weighted = histogram(t, top, top, expanded=False)
    grouped = process_time() - start
    start = process_time()
    actual = histogram(t, top, top, expanded=True)
    elapsed = process_time() - start
    equal(actual, weighted)
    print(
        json.dumps(
            {
                "thirds": actual.total(),
                "types": len(actual),
                "grouped_s": grouped,
                "expanded_s": elapsed,
            }
        )
    )


def prepare(source: str, path: Path) -> None:
    """Pool Brown for accounting or take whole PG-19 rows up to the cutoff."""
    names = ["train", "dev", "test"] if source == "brown" else ["train"]
    n = 0
    with path.open("w", encoding="utf-8") as dest:
        for name in names:
            with (ROOT / source / f"{name}.txt").open(encoding="utf-8") as src:
                for line in src:
                    dest.write(line)
                    n += len(line.split())
                    if source == "pg19" and n >= 10_000_000:
                        return


def main() -> None:
    """Run a single process per experiment."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", choices=["brown", "pg19", "full"])
    case = parser.parse_args().case
    if case == "full":
        path = ROOT / "pg19/index"
        starts: array[int] = array("I", (path / "starts").read_bytes())
        print(json.dumps({"bytes": size(path), **inventory(starts)}))
        return
    scratch = ROOT / "allpairs/storage"
    scratch.mkdir(exist_ok=True, parents=True)
    with TemporaryDirectory(dir=scratch) as name:
        folder = Path(name)
        prepare(case, folder / "input")
        start = process_time()
        build(folder / "input", folder / "index")
        t = Index(folder / "index")
        elapsed = process_time() - start
        totals = inventory(t.starts)
        print(
            json.dumps({"bytes": size(folder / "index"), "build_s": elapsed, **totals}),
            flush=True,
        )
        explicit = None
        if case == "brown":
            pairs = folder / "explicit"
            pairs.mkdir()
            start = process_time()
            stats = materialize(t, pairs)
            explicit = Explicit(pairs)
            print(
                json.dumps({"materialize_s": process_time() - start, **stats}),
                flush=True,
            )
            for key in ("pairs", "thirds"):
                equal(stats[key], totals[key])
        benchmark(t, explicit)
        print(json.dumps({"peak_kib": getrusage(RUSAGE_SELF).ru_maxrss}))


if __name__ == "__main__":
    main()
