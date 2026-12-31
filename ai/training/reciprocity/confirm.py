"""Check whether later text supplies the literal frame replaced by an alignment."""

from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import combinations
from math import fsum
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .align import Matrix, Pair, Proofs, Shared


def witnessed(
    train: Matrix, extra: Matrix, pool: Shared, direct: Proofs
) -> tuple[set[Pair], set[Pair]]:
    """Count one old and one newly shared narrow frame, with disjoint endpoints."""

    def combined(frame: Pair) -> set[str]:
        return set(train.frames.get(frame, ())).union(extra.frames.get(frame, ()))

    confirmed: set[Pair] = set()
    fresh: set[Pair] = set()
    for frame, row in extra.frames.items():
        occupants = combined(frame)
        if frame[0] == frame[1] or len(occupants) > 5:
            continue
        for pair in combinations(sorted(occupants), 2):
            if pair not in pool or pair in direct:
                continue
            if any(
                set(old).isdisjoint(frame) and len(combined(old)) <= 5
                for old in pool[pair]
            ):
                confirmed.add(pair)
                if set(pair) <= row.keys():
                    fresh.add(pair)
    return confirmed, fresh


def group(matrix: Matrix, pool: Shared, pair: Pair) -> tuple[int, int, int]:
    """Match on both occurrence counts in bands and the exact shared frame count."""
    x, y = (matrix.uses[word].bit_length() for word in pair)
    return min(x, y), max(x, y), len(pool[pair])


def report(train: Matrix, extra: Matrix, pool: Shared, layers: list[Proofs]) -> None:
    """Compare later corroborations with matched draws from still eligible pairs."""
    confirmed, fresh = witnessed(train, extra, pool, layers[0])
    remaining = pool.keys() - layers[0].keys()
    base = {p: group(train, pool, p) for p in remaining}
    signed = {
        p: (*base[p], *(n.bit_length() for n in train.common(*p))) for p in remaining
    }
    for label, chosen in (
        ("pass 2", set(layers[1])),
        ("later", set().union(*layers[2:])),
    ):
        for kind, hits in (("combined", confirmed), ("fresh", fresh)):
            print(label, kind, f"{len(hits & chosen)}/{len(chosen)}", end="")
            for key in (base, signed):
                total = Counter(key[p] for p in remaining)
                positive = Counter(key[p] for p in remaining & hits)
                expected = fsum(positive[key[p]] / total[key[p]] for p in chosen)
                print(f" vs {expected:.2f}", end="")
            print()
        remaining -= chosen


@dataclass
class Exposure:
    """Occurrence counts and optional further restrictions on matched draws."""

    uses: Counter[str]
    books: Counter[str] | None = None
    extra: dict[Pair, tuple[int, ...]] | None = None
    rank: Counter[Pair] | None = None


def matched(
    train: Matrix,
    pool: Shared,
    eligible: set[Pair],
    selected: set[Pair],
    counts: Exposure,
) -> tuple[set[Pair], dict[Pair, float]]:
    """Return comparable choices and each pair's chance in the matched draw."""
    uses, books = counts.uses, counts.books

    def key(p: Pair) -> tuple[int, ...]:
        exposure = sorted(
            (
                train.uses[x].bit_length(),
                uses[x].bit_length(),
                books[x].bit_length() if books is not None else 0,
            )
            for x in p
        )
        return (
            len(pool[p]),
            *exposure[0],
            *exposure[1],
            *(n.bit_length() for n in train.common(*p)),
            *(counts.extra[p] if counts.extra is not None else ()),
        )

    groups = {p: key(p) for p in eligible}
    total = Counter(groups.values())
    chosen = Counter(groups[p] for p in selected)
    # If the rule took the entire group, matched draws must pick exactly those links.
    weights = {
        p: chosen[g] / total[g] for p, g in groups.items() if 0 < chosen[g] < total[g]
    }
    sample = selected & weights.keys()
    if counts.rank is not None:
        # Keep each quota. Share the remaining places equally at the cutoff.
        ranks: defaultdict[tuple[int, ...], dict[int, list[Pair]]] = defaultdict(dict)
        for p in weights:
            ranks[groups[p]].setdefault(counts.rank[p], []).append(p)
        for g, levels in ranks.items():
            remaining = chosen[g]
            for n in sorted(levels, reverse=True):
                ties = levels[n]
                take = min(remaining, len(ties))
                weights.update(dict.fromkeys(ties, take / len(ties)))
                remaining -= take
    return sample, weights


def cross(train: Matrix, other: Matrix, pool: Shared, layers: list[Proofs]) -> None:
    """Require a disjoint frame with both occupants first witnessed in the other corpus."""
    eligible = {
        p for p in pool.keys() - layers[0].keys() if all(x in other.uses for x in p)
    }
    confirmed: set[Pair] = set()
    for frame, row in other.frames.items():
        if frame[0] == frame[1] or len(row) > 5:
            continue
        new = sorted(row.keys() - train.frames.get(frame, Counter()).keys())
        for p in combinations(new, 2):
            if p in eligible and any(set(old).isdisjoint(frame) for old in pool[p]):
                confirmed.add(p)

    selected = eligible & layers[1].keys()
    comparable, weights = matched(train, pool, eligible, selected, Exposure(other.uses))
    expected = fsum(weights.get(p, 0) for p in confirmed)
    print(
        "cross",
        len(eligible),
        "candidates",
        len(selected),
        "pass 2",
        f"{len(comparable & confirmed)}/{len(comparable)} vs {expected:.2f}",
    )
