"""Check Brown's proposed alignments against new literal positions in other texts."""

from __future__ import annotations

import argparse
import subprocess
from collections import Counter, defaultdict
from dataclasses import dataclass, field, replace
from itertools import accumulate, chain, pairwise, product
from math import fsum
from pathlib import Path
from struct import Struct
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from .align import Matrix, derive, narrow
from .confirm import Exposure, matched

if TYPE_CHECKING:
    from .align import Index, Pair, Proofs, Shared

ROOT = Path("tmp/symbols")
PG = ROOT / "pg19"
HIT = Struct("=III4B")


@dataclass
class Prefix:
    """Evaluation exposure and distinct novel frames per pair."""

    tokens: int
    count: int
    uses: Counter[str] = field(default_factory=Counter)
    books: Counter[str] = field(default_factory=Counter)
    hits: Counter[Pair] = field(default_factory=Counter)
    separate: Counter[Pair] = field(default_factory=Counter)


def boundaries(source: Path) -> list[int]:
    """Use book or article ends. Tatoeba only has sentence boundaries."""
    if source == PG:
        with (source / "books.tsv").open(encoding="utf-8") as ledger:
            return list(
                accumulate(
                    int(r.split("\t")[3]) for r in ledger if r.startswith("train\t")
                )
            )
    # The stream begins with two sentinels and adds one after every row.
    starts = memoryview((source / "index/starts").read_bytes()).cast("I")
    ends = []
    if source.name == "wiki":
        with (source / "train.ids").open(encoding="utf-8") as articles:
            for i, (prev, doc) in enumerate(pairwise(articles), start=1):
                if prev != doc:
                    ends.append(starts[i] - i - 2)
    return [*ends, starts[-1] - len(starts) - 1]


def prepare(
    train: Matrix, pairs: list[Pair], directory: Path, source: Path = PG
) -> dict[int, str]:
    """Assign integer Masses to the Brown vocabulary and prepare the scan."""
    with (source / "index/words").open(encoding="utf-8") as words:
        codes = {
            w: i
            for i, line in enumerate(words)
            if (w := line.rstrip("\n")) in train.uses
        }
    ends = boundaries(source)
    limits = (10**6, 10**7, 10**8, 10**9, ends[-1]) if source == PG else (ends[-1],)
    with (directory / "input").open("w", encoding="ascii") as manifest:
        print(len(limits), len(ends), file=manifest)
        print(*limits, file=manifest)
        print(*ends, file=manifest)
        for i, (x, y) in enumerate(pairs):
            if x in codes and y in codes:
                print(i, codes[x], codes[y], file=manifest)
    return {i: w for w, i in codes.items()}


def scan(directory: Path, text: Path = PG / "index/text") -> None:
    """Use a transient, bounded-memory table of exact frame occupants."""
    tool = directory / "slots"
    subprocess.run(
        ["g++", "-std=c++20", "-O3", Path(__file__).with_name("slots.cpp"), "-o", tool],
        check=True,
    )
    with (directory / "input").open("rb") as manifest:
        subprocess.run([tool, text, directory], stdin=manifest, check=True)


def evidence(
    train: Matrix,
    pool: Shared,
    pairs: list[Pair],
    codes: dict[int, str],
    directory: Path,
) -> list[Prefix]:
    """Exclude old fills and require disjointness from a shared Brown frame."""
    prefixes: list[Prefix] = []
    with (directory / "counts").open(encoding="ascii") as data:
        for line in data:
            tokens, books, n = map(int, line.split())
            prefix = Prefix(tokens, books)
            for _ in range(n):
                code, count, docs = map(int, next(data).split())
                prefix.uses[codes[code]] = count
                prefix.books[codes[code]] = docs
            prefixes.append(prefix)
    empty: Counter[str] = Counter()
    with (directory / "hits").open("rb") as source:
        while chunk := source.read(HIT.size * 65536):
            for index, lhs, rhs, start, distinct, end, _ in HIT.iter_unpack(chunk):
                pair = pairs[int(index)]
                # An origin outside Brown cannot match a Brown endpoint.
                frame = codes.get(lhs, ""), codes.get(rhs, "")
                known = train.frames.get(frame, empty)
                if pair[0] in known or pair[1] in known:
                    continue
                if not any(set(old).isdisjoint(frame) for old in pool[pair]):
                    continue
                for i in range(start, min(len(prefixes), end)):
                    prefixes[i].hits[pair] += 1
                    if distinct <= i:
                        prefixes[i].separate[pair] += 1
    return prefixes


def opportunities(
    pool: Shared, indexes: tuple[Index, Index], direct: Proofs
) -> tuple[Counter[Pair], dict[Pair, tuple[int, ...]]]:
    """Count fixed origins first for any change, then for two active endpoints."""
    degree = Counter(chain.from_iterable(direct))
    active = set(degree)
    unrestricted: Counter[Pair] = Counter()
    anchors: Counter[Pair] = Counter()
    choices: Counter[Pair] = Counter()
    partners: Counter[Pair] = Counter()
    for index in indexes:
        # For each word and fixed origin, find the possible other endpoints.
        places: defaultdict[str, dict[str, set[str]]] = defaultdict(dict)
        for anchor, frames in index.items():
            for endpoint, row in frames.items():
                for word in row:
                    places[word].setdefault(anchor, set()).add(endpoint)
        for pair in pool.keys() - direct.keys():
            a, b = places[pair[0]], places[pair[1]]
            for origin in a.keys() & b.keys():
                swaps: set[Pair] = set()
                possible = False
                for first in pool[pair]:
                    if origin in first:
                        continue
                    x = a[origin].difference(first)
                    y = b[origin].difference(first)
                    if x and y:
                        possible = True
                        swaps.update(product(x & active, y & active))
                if possible:
                    unrestricted[pair] += 1
                if swaps:
                    # Equal changed endpoints would already give a direct link.
                    anchors[pair] += 1
                    choices[pair] += len(swaps)
                    partners[pair] += sum(degree[x] * degree[y] for x, y in swaps)
    return unrestricted, {
        p: tuple(n[p].bit_length() for n in (anchors, choices, partners))
        for p in anchors
    }


def outcomes(
    prefix: Prefix, sample: set[Pair], weights: dict[Pair, float], *, documents: bool
) -> list[str]:
    """Report the different-document check only when there are multiple documents."""
    results = []
    checks = [prefix.hits]
    if documents:
        checks.append(prefix.separate)
    for hits in checks:
        expected = fsum(weights.get(p, 0) for p in hits)
        results.append(f"{len(sample & hits.keys())} vs {expected:.2f}")
    return results


def compare(
    train: Matrix,
    pool: Shared,
    indexes: tuple[Index, Index],
    layers: list[Proofs],
    prefixes: list[Prefix],
) -> None:
    """Compare rolling and fixed groups, then isolate the choice of aligned origin."""
    remaining = pool.keys() - layers[0].keys()
    full = prefixes[-1]
    fixed, controls = opportunities(pool, indexes, layers[0])
    literal = Counter({p: sum(train.common(*p)) for p in remaining})
    books = full.books if full.count > 1 else None
    for label, added in (
        ("second", set(layers[1])),
        ("later", set().union(*layers[2:])),
    ):
        print(label, len(added), "links", flush=True)
        comparisons = [
            ("fixed-books" if books else "fixed", Exposure(full.uses, books), prefixes)
        ]
        if label == "second":
            if not added <= controls.keys():
                raise ValueError("A pass-2 link has no alignment")
            counts = {p: v[:1] for p, v in controls.items()}
            comparisons.extend(
                [
                    ("partial", Exposure(full.uses, books, counts), prefixes),
                    ("strict", Exposure(full.uses, books, controls), prefixes),
                ]
            )
        comparisons += [
            (f"{mode}-{name}", replace(exposure, rank=rank), rows)
            for mode, exposure, rows in comparisons
            for name, rank in (("literal", literal), ("anchor", fixed))
        ]
        if len(prefixes) > 1:
            comparisons = [
                *(("current", Exposure(p.uses), [p]) for p in prefixes),
                ("fixed", Exposure(full.uses), prefixes),
                *comparisons,
            ]
        for mode, exposure, rows in comparisons:
            available = remaining if exposure.extra is None else exposure.extra.keys()
            eligible = {p for p in available if all(exposure.uses[w] for w in p)}
            selected = eligible & added
            sample, weights = matched(train, pool, eligible, selected, exposure)
            if exposure.rank is not None and exposure.extra is None:
                changed = fsum(1 - weights[p] for p in sample)
                print(mode, "replaces", f"{changed:.2f}", "of", len(sample))
            for prefix in rows:
                print(
                    mode,
                    prefix.tokens,
                    prefix.count,
                    len(selected),
                    len(sample),
                    *outcomes(prefix, sample, weights, documents=books is not None),
                    flush=True,
                )
        remaining -= added


def main(source: Path = PG) -> None:
    """Derive proposals on Brown only. Other corpora never enter the rule."""
    with (ROOT / "brown/train.txt").open(encoding="utf-8") as lines:
        train = Matrix(lines)
    pool, left, right = narrow(train, guarded=False)
    layers = list(derive(pool, left, right))
    pairs = sorted(pool.keys() - layers[0].keys())
    target = ROOT / "reciprocity"
    target.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=target) as name:
        work = Path(name)
        codes = prepare(train, pairs, work, source)
        scan(work, source / "index/text")
        prefixes = evidence(train, pool, pairs, codes, work)
    heading = "mode tokens documents selected comparable any-frame"
    print(heading if source.name == "tatoeba" else heading + " different-documents")
    print("Unrestricted")
    compare(train, pool, (left, right), layers, prefixes)
    print("Overlap required")
    guarded, a, b = narrow(train, guarded=True)
    compare(train, guarded, (a, b), list(derive(guarded, a, b)), prefixes)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "source", nargs="?", choices=("pg19", "wiki", "tatoeba"), default="pg19"
    )
    main(ROOT / parser.parse_args().source)
