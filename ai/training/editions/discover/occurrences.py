"""Check interval counts and distinguish repeated uses of the same Mass in one row."""

from __future__ import annotations

from collections import Counter
from fractions import Fraction
from typing import TYPE_CHECKING

from ai.training.editions.discover.bridges import save
from ai.training.editions.discover.common import source
from ai.training.editions.discover.multiple import options, support

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.editions.discover.common import Pair, Positions, Words


def associations(path: Path) -> Iterator[tuple[int, int, Positions]]:
    """Recover every distinct proposal. Each row participates at most once."""
    seen: set[int] = set()
    other: set[int] = set()
    with path.open(encoding="ascii") as f:
        for raw in f:
            i, j, *parts = map(int, raw.split())
            if i in seen or j in other:
                raise ValueError("Nonreciprocal association")
            seen.add(i)
            other.add(j)
            yield i, j, tuple(zip(parts[::2], parts[1::2], strict=True))


def intervals(x: Words, y: Words, path: Positions) -> set[Pair]:
    """Find all word pairs in a common gap after masking matched occurrences."""
    u = v = 0
    result = set()
    for i, j in (*path, (len(x), len(y))):
        result.update((a, b) for a in x[u:i] for b in y[v:j])
        u, v = i + 1, j + 1
    return result


def counts(
    src: Path, a: list[Words], b: list[Words]
) -> tuple[Counter[Pair], Counter[Pair], Counter[Pair]]:
    """Count row witnesses, once per pairing and pair of spellings."""
    all_uses: Counter[Pair] = Counter()
    absent: Counter[Pair] = Counter()
    direct: Counter[Pair] = Counter()
    for i, j, p in associations(src / "first.rows"):
        x, y = a[i], b[j]
        same = set(x) & set(y)
        hits = intervals(x, y, p)
        all_uses.update(hits)
        absent.update((w, v) for w, v in hits if w not in same and v not in same)
        direct.update({(x[k], y[pos]) for k, pos in p})
    return all_uses, absent, direct


def compare(src: Path, key: str) -> None:
    """Recompute the original links and vary which positions can compete."""
    a, b = source(src, key)
    left, right = (Counter(w for r in seq for w in set(r)) for seq in (a, b))
    expanded, masked, literal = counts(src, a, b)
    for label, data in (("gap", masked), ("single", expanded)):
        for compete in (False, True):
            tally = data | literal if compete else data
            values = {
                (x, y): Fraction(n, left[x] + right[y])
                for (x, y), n in tally.items()
                if n >= 2
            }
            if not compete and label == "gap":
                if values != support(src / "first.counts", 6):
                    raise ValueError("Inconsistent gap witnesses")
                continue
            links = {(x, y) for x, y in options(values)["either"] if x != y}
            name = label + "_compete" if compete else label
            save(src / (name + ".words"), links)
