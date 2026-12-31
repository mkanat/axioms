"""Use an intermediate edition only on training rows. Keep held-out words separate."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from typing import TYPE_CHECKING

from ai.training.corpus.prepare import number
from ai.training.editions.discover.common import OUT, PRIMARY, lines, pair
from ai.training.editions.discover.multiple import KINDS, distant, support

if TYPE_CHECKING:
    from collections.abc import Iterable
    from fractions import Fraction
    from pathlib import Path

    from ai.training.editions.discover.common import Pair

type Pairs = set[tuple[str, str]]
VIA = ("bsb", "asv", "dby")
HELPERS = ("bsb-ylt", "bbe-asv", "asv-ylt", "dby-ylt")


def read(path: Path) -> Pairs:
    """Read a proposed mapping without looking at any aligned references."""
    with path.open(encoding="utf-8") as f:
        return {(x, y) for x, y in (line.split() for line in f)}


def save(path: Path, items: Pairs) -> None:
    """Save a list of ordered pairs supported by other positions."""
    with path.open("w", encoding="utf-8") as f:
        for x, y in sorted(items):
            print(x, y, sep="\t", file=f)


def rotate(items: Pairs, freq: Counter[str], base: Pairs) -> Pairs:
    """Exchange partners in frequency bands, leaving any unswappable links."""
    by_band: dict[int, list[Pair]] = defaultdict(list)
    for x, y in sorted(items):
        by_band[freq[y].bit_length()].append((x, y))
    result: Pairs = set()
    blocked = items | base
    for block in by_band.values():
        block.sort(key=lambda t: number(f"discover-position-0 {t[0]} {t[1]}"))
        while block:
            x, y = block.pop()
            for i, (w, z) in enumerate(block):
                if len({x, y, w, z}) < 4:
                    continue
                if (x, z) in blocked or (w, y) in blocked:
                    continue
                result.update(((x, z), (w, y)))
                blocked.update(((x, z), (w, y)))
                block.pop(i)
                break
            else:
                result.add((x, y))
    for side in (0, 1):
        if Counter(e[side] for e in result) != Counter(e[side] for e in items):
            raise ValueError("Endpoint population changed")
    return result


def controls(src: Path, edition: str) -> None:
    """Rotate links learned directly and filter out common letter patterns."""
    freq = Counter(
        w for row in lines(src / f"{edition}.txt", "full", 0) for w in set(row)
    )
    for kind in ("gap", "edge"):
        items = read(src / f"{kind}_either.words")
        save(src / f"{kind}_swap.words", rotate(items, freq, set()))
        save(
            src / f"{kind}_distinct.words", {(x, y) for x, y in items if distant(x, y)}
        )


def through(a: Pairs, b: Pairs) -> Pairs:
    """Require both edges to change the Mass. Count each endpoint pair once."""
    following: dict[str, set[str]] = defaultdict(set)
    for z, y in b:
        if z != y:
            following[z].add(y)
    return {(x, y) for x, z in a if x != z for y in following[z] if x != y}


def intermediate(kind: str) -> Counter[Pair]:
    """Count the number of editions giving each proposed change of origin."""
    paths: Counter[Pair] = Counter()
    for edition in VIA:
        key = f"bbe-{edition}" if edition != "dby" else "dby-bbe"
        x = read(OUT / key / "train" / (kind + ".words"))
        if edition == "dby":
            x = {(w, u) for u, w in x}
        y = read(OUT / (edition + "-ylt") / "train" / (kind + ".words"))
        paths.update(through(x, y))
    return paths


def select(items: Iterable[Pair]) -> dict[str, list[str]]:
    """Sort possible new partners of each originating Mass."""
    result: dict[str, list[str]] = defaultdict(list)
    for x, y in sorted(items):
        result[x].append(y)
    return result


def alternatives(
    base: Pairs, extra: Pairs, scores: dict[Pair, Fraction], via: Counter[Pair]
) -> tuple[Pairs, Pairs]:
    """Spend equal numbers of additional links per first word where possible."""
    offered = select(extra)
    direct = select(scores.keys() - base)
    a: Pairs = set()
    b: Pairs = set()
    for x, ys in offered.items():
        if x not in direct:
            continue
        n = min(len(direct[x]), len(ys))
        ys.sort(key=lambda y: -via[(x, y)])
        direct[x].sort(key=lambda y: -scores[(x, y)])
        a.update((x, y) for y in ys[:n])
        b.update((x, y) for y in direct[x][:n])
    return a, b


def witnessed(src: Path, tests: Pairs) -> Pairs:
    """Check for both endpoints in any initially associated pair of rows."""
    a, b = (lines(src / (e + ".txt"), "full", 0) for e in pair(PRIMARY))
    possible = select(tests)
    result: Pairs = set()
    with (src / "first.rows").open(encoding="ascii") as f:
        for row in f:
            i, j, *_ = row.split()
            right = set(b[int(j)])
            for x in set(a[int(i)]) & possible.keys():
                result.update((x, y) for y in possible[x] if y in right)
    return result


def connect(kind: str, src: Path) -> None:
    """Separate the new links by number of witnesses and direct exposure."""
    rule = kind + "_either"
    base = read(src / (rule + ".words"))
    via = intermediate(rule)
    extra = set(via) - base
    shared = witnessed(src, extra)
    freq = Counter(w for row in lines(src / "ylt.txt", "full", 0) for w in set(row))
    offered, direct = alternatives(
        base, extra, support(src / "first.counts", KINDS[kind]), via
    )
    moved = rotate(extra, freq, base)
    alternatives_by_name = {
        "via": extra,
        "twice": {xy for xy in extra if via[xy] >= 2},
        "novel": extra - shared,
        "other": moved,
        "same_n": offered,
        "direct": direct,
    }
    for label, edges in alternatives_by_name.items():
        save(src / f"{kind}_{label}.words", base | edges)
    print(
        kind,
        "base",
        len(base),
        "via",
        len(extra),
        "common",
        len(shared),
        "unchanged",
        len(moved & extra),
        "capped",
        len(offered),
        flush=True,
    )


def run() -> None:
    """Use only word and position tables learned in the training books."""
    for k in ("edge", "gap", "topic"):
        connect(k, OUT / PRIMARY / "train")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.parse_args()
    run()
