"""Check Brown's proposed alignments against successively larger PG-19 prefixes."""

from __future__ import annotations

import subprocess
from collections import Counter, defaultdict
from dataclasses import dataclass, field, replace
from itertools import accumulate, chain, product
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


def prepare(train: Matrix, pairs: list[Pair], directory: Path) -> dict[int, str]:
    """Assign PG's integer Masses to the Brown vocabulary and prepare the scan."""
    with (PG / "index/words").open(encoding="utf-8") as words:
        codes = {
            w: i
            for i, line in enumerate(words)
            if (w := line.rstrip("\n")) in train.uses
        }
    with (PG / "books.tsv").open(encoding="utf-8") as ledger:
        ends = list(
            accumulate(int(r.split("\t")[3]) for r in ledger if r.startswith("train\t"))
        )
    limits = (10**6, 10**7, 10**8, 10**9, ends[-1])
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
) -> dict[Pair, tuple[int, ...]]:
    """Count partial alignments allowing any two active origins to align."""
    degree = Counter(chain.from_iterable(direct))
    anchors: Counter[Pair] = Counter()
    choices: Counter[Pair] = Counter()
    partners: Counter[Pair] = Counter()
    for index in indexes:
        # For each word and fixed origin, find the possible other endpoints.
        places: defaultdict[str, dict[str, set[str]]] = defaultdict(dict)
        for anchor, frames in index.items():
            for endpoint, row in frames.items():
                if endpoint in degree:
                    for word in row:
                        places[word].setdefault(anchor, set()).add(endpoint)
        for pair in pool.keys() - direct.keys():
            a, b = places[pair[0]], places[pair[1]]
            for origin in a.keys() & b.keys():
                swaps: set[Pair] = set()
                for first in pool[pair]:
                    if origin not in first:
                        swaps.update(
                            product(
                                a[origin].difference(first), b[origin].difference(first)
                            )
                        )
                if swaps:
                    # Equal changed endpoints would already give a direct link.
                    anchors[pair] += 1
                    choices[pair] += len(swaps)
                    partners[pair] += sum(degree[x] * degree[y] for x, y in swaps)
    return {
        p: tuple(n[p].bit_length() for n in (anchors, choices, partners))
        for p in anchors
    }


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
    for label, added in (
        ("second", set(layers[1])),
        ("later", set().union(*layers[2:])),
    ):
        print(label, len(added), "links", flush=True)
        comparisons = [("current", Exposure(p.uses), [p]) for p in prefixes]
        comparisons.extend(
            [
                ("fixed", Exposure(full.uses), prefixes),
                ("fixed-books", Exposure(full.uses, full.books), prefixes),
            ]
        )
        if label == "second":
            controls = opportunities(pool, indexes, layers[0])
            if not added <= controls.keys():
                raise ValueError("A pass-2 link has no alignment")
            counts = {p: v[:1] for p, v in controls.items()}
            comparisons.extend(
                [
                    ("partial", Exposure(full.uses, full.books, counts), prefixes),
                    ("strict", Exposure(full.uses, full.books, controls), prefixes),
                ]
            )
        comparisons += [
            (f"{mode}-literal", replace(exposure, literal=True), rows)
            for mode, exposure, rows in comparisons
            if exposure.books is not None
        ]
        for mode, exposure, rows in comparisons:
            available = remaining if exposure.extra is None else exposure.extra.keys()
            eligible = {p for p in available if all(exposure.uses[w] for w in p)}
            selected = eligible & added
            sample, weights = matched(train, pool, eligible, selected, exposure)
            for prefix in rows:
                outcomes = []
                for hits in (prefix.hits, prefix.separate):
                    expected = fsum(weights.get(p, 0) for p in hits)
                    outcomes.append(f"{len(sample & hits.keys())} vs {expected:.2f}")
                print(
                    mode,
                    prefix.tokens,
                    prefix.count,
                    len(selected),
                    len(sample),
                    *outcomes,
                    flush=True,
                )
        remaining -= added


def main() -> None:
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
        codes = prepare(train, pairs, work)
        scan(work)
        prefixes = evidence(train, pool, pairs, codes, work)
    print("mode tokens books selected comparable any-frame different-books")
    print("Unrestricted")
    compare(train, pool, (left, right), layers, prefixes)
    print("Overlap required")
    guarded, a, b = narrow(train, guarded=True)
    compare(train, guarded, (a, b), list(derive(guarded, a, b)), prefixes)


if __name__ == "__main__":
    main()
