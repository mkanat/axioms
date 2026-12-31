"""Control the amount of training evidence before comparing the two book halves."""

from __future__ import annotations

from collections import Counter
from fractions import Fraction
from typing import TYPE_CHECKING

from ai.training.corpus.prepare import number
from ai.training.editions.discover.bridges import read, save, select
from ai.training.editions.discover.common import PRIMARY, source
from ai.training.editions.discover.multiple import options, support
from ai.training.editions.discover.occurrences import associations, intervals

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.editions.discover.common import Pair


def useful(src: Path) -> tuple[dict[str, list[str]], dict[Pair, Fraction]]:
    """Keep direct gap links in decreasing order of support for each first word."""
    table = select(read(src / "gap_either.words"))
    evidence = support(src / "first.counts", 6)
    return table, evidence


def equal(a: Path, b: Path) -> int:
    """For the same first word permit the same number of partners on both sides."""
    ab, sa = useful(a)
    ba, sb = useful(b)
    caps = {x: min(len(ab[x]), len(ba[x])) for x in ab.keys() & ba.keys()}
    for folder, proposals, scores in ((a, ab, sa), (b, ba, sb)):
        keep = set()
        for x, n in caps.items():
            ranked = sorted(proposals[x], key=lambda y: -scores[(x, y)])
            keep.update((x, y) for y in ranked[:n])
        save(folder / "quota.words", keep)
    return sum(caps.values())


def thin(src: Path, n: int, seed: int) -> int:
    """Select a fixed number of row pairs before counting their intervals."""
    a, b = source(src, PRIMARY)
    left, right = (Counter(w for r in seq for w in set(r)) for seq in (a, b))
    pairs = list(associations(src / "first.rows"))
    if n > len(pairs):
        raise ValueError("Too few proposed pairs")
    pairs.sort(key=lambda t: number(f"discover-thin {seed} {' '.join(a[t[0]])}"))
    hits: Counter[Pair] = Counter()
    for i, j, p in pairs[:n]:
        x, y = a[i], b[j]
        common = set(x) & set(y)
        hits.update(
            (w, v) for w, v in intervals(x, y, p) if w not in common and v not in common
        )
    values = {
        (x, y): Fraction(z, left[x] + right[y]) for (x, y), z in hits.items() if z >= 2
    }
    links = set(options(values)["either"])
    save(src / f"thin{seed}.words", links)
    return len(links)


def assign(src: Path, parts: tuple[str, ...]) -> None:
    """Apply the paired controls using no test information."""
    n = min(
        sum(1 for _ in associations(src / k / "train" / "first.rows")) for k in parts
    )
    for block in ("a", "b"):
        print(
            block,
            "quota",
            equal(src / (block + "a") / "train", src / (block + "b") / "train"),
        )
    for k in parts:
        counts = [thin(src / k / "train", n, s) for s in range(3)]
        print(k, n, "rows", *counts, "links")
