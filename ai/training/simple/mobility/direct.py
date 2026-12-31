"""Recompute ordinary-query ballots by direct position comparisons."""

from __future__ import annotations

import argparse
from collections import Counter
from typing import TYPE_CHECKING

from ai.training.simple.mobility.positions import (
    FILES,
    METHODS,
    Support,
    addresses,
    claims,
    entries,
)
from ai.training.simple.mobility.train import HOME, OUT, token_rows

if TYPE_CHECKING:
    from ai.training.simple.mobility.positions import Entry
    from ai.training.simple.mobility.train import Row

type Flanks = tuple[Row, Row]


def uses(row: Row, span: Row) -> list[int]:
    """Use full contiguous Collections with positions, including overlapping uses."""
    return [
        i for i, w in enumerate(row) if w == span[0] and row[i : i + len(span)] == span
    ]


def eligible(row: Row, e: Entry) -> int | None:
    """Independently test the unique X and unavailable Y requirement."""
    sites = uses(row, e.x)
    return sites[0] if len(sites) == 1 and not uses(row, e.y) else None


def flanks(row: Row, i: int, e: Entry) -> Flanks:
    """Leave Start and End at their distinct positions."""
    return (("<start>", *row[:i])[::-1][:3], (*row[i + len(e.x) :], "<end>")[:3])


def common(a: Row, b: Row) -> int:
    """Length of exact agreement, starting adjacent to the interval."""
    return next(
        (i for i, (x, y) in enumerate(zip(a, b, strict=False)) if x != y),
        min(len(a), len(b)),
    )


def ranks(prompt: Flanks, reference: Flanks) -> tuple[int, ...]:
    """Compare each supplied row separately with one training row."""
    left, right = prompt
    a, b = reference
    i = common(left, a)
    j = common(right, b)
    g = common(left, b)
    h = common(right, a)
    both = i and j
    flipped = g and h
    distant = min(len(left), len(right), len(a), len(b)) >= 2 and (
        left[1],
        right[1],
    ) == (a[1], b[1])
    return (
        0,
        10 * min(i, j) + i + j,
        i,
        j,
        10 * min(g, h) + g + h,
        12 if both else int(bool(i or j)),
        10 * (i + j) + min(i, j),
        1 if both else -1,
        1 if flipped else -1,
        1 if both or flipped else -1,
        1 if distant else -1,
    )


def direct(context: Flanks, seen: list[tuple[Flanks, int]]) -> dict[str, Support]:
    """Count once in each distinct training row and no more."""
    total = []
    votes = [(ranks(context, reference), target) for reference, target in seen]
    for i in range(len(METHODS)):
        strength = max((right[i] for right, _ in votes), default=-1)
        result = Counter(
            answer for right, answer in votes if strength >= 0 and right[i] == strength
        )
        total.append(
            Support(max(0, strength), result[1], result[2], result[3], result[0])
        )
    return dict(zip(METHODS, total, strict=True))


def audit(split: str, *, different: bool, step: int) -> None:
    """Check every ordinary row and every ballot of a systematic selection of entries."""
    lexicon = entries(OUT / "exchanges.tsv")
    subset = {i: lexicon[i] for i in range(0, len(lexicon), step)}
    source, ledger = addresses(split, different=different)
    seen: dict[int, list[tuple[Flanks, int]]] = {k: [] for k in subset}
    active: dict[str, list[int]] = {}
    for k, e in subset.items():
        active.setdefault(e.x[0], []).append(k)
    pairs = zip(
        token_rows(HOME / "train.en.txt"),
        token_rows(HOME / "train.simple.txt"),
        strict=True,
    )
    for a, b in pairs:
        for token in set(a).intersection(active):
            for k in active[token]:
                e = subset[k]
                if (pos := eligible(a, e)) is not None:
                    flags = bool(uses(b, e.x)) + 2 * bool(uses(b, e.y))
                    seen[k].append((flanks(a, pos, e), flags))
    readings = {(c.k, c.row): c for c in claims(ledger) if c.k in subset}
    n = verified = 0
    checked: Counter[int] = Counter()
    for page, a in enumerate(token_rows(source)):
        for k, e in subset.items():
            i = eligible(a, e)
            if i is None:
                continue
            rec = readings.pop((k, page))
            if rec.i != i:
                raise ValueError(("Disagree about prompt", rec, i))
            n += 1
            if (
                checked[k] < 2
                or ((k + page) % 101 == 0 and checked[k] < 6)
                or len(seen[k]) < 100
            ):
                reference = direct(flanks(a, i, e), seen[k])
                if reference != rec.counts:
                    raise ValueError(("Disagree about support", rec, reference))
                verified += 1
                checked[k] += 1
    if readings:
        raise ValueError("Extra proposals")
    print(
        split,
        "different" if different else "same",
        len(subset),
        "entries",
        n,
        "positions",
        verified,
        "direct ballot checks",
        flush=True,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=FILES)
    parser.add_argument("--different", action="store_true")
    parser.add_argument("--step", type=int, default=113)
    args = parser.parse_args()
    if args.step <= 0:
        parser.error("Positive step required")
    audit(args.split, different=args.different, step=args.step)
