"""Distinguish failing to select the right words from never having seen them."""

from __future__ import annotations

from collections import Counter, defaultdict

from ai.training.discover_movements.free.measure import (
    Library,
    openings,
    partitions,
    success,
)


def limits() -> None:
    """Check which previous intervening phrases could ever match the next words."""
    lib = Library.prepare(pilot=False)
    index, spots = openings(lib, pilot=False)
    potential = {k: lib.subjects(k) for k in set(spots.values())}
    per_group: dict[str, Counter[str]] = defaultdict(Counter)
    inserted: dict[str, Counter[str]] = defaultdict(Counter)
    for cut, k in spots.items():
        x = lib.evidence.origins[k[0]]
        prior = potential[k]
        if not prior:
            continue
        hit = index.words[index.text[cut + 1]] == x
        one = hit and any(success(index, cut, (x, *b), len(b) + 1) for b in prior)
        early = hit and any(success(index, cut, (x, b[0]), 2) for b in prior)
        any_b = hit and any(
            success(index, cut, (x, *b), len(b) + 1) for b in lib.evidence.first
        )
        for group in partitions(lib, k):
            if group not in {"earlier", "both"}:
                continue
            v = per_group[group]
            v["cuts"] += 1
            v["one prior"] += len(prior) == 1
            v["x"] += hit
            v["x plus start"] += early
            v["x plus any prior"] += one
            v["x plus any B"] += any_b
            if group == "both":
                inserted[x]["cuts"] += 1
                inserted[x]["x"] += hit
                inserted[x]["to"] += index.words[index.text[cut + 1]] == "to"
    print({k: dict(v) for k, v in per_group.items()})
    print({k: dict(v) for k, v in sorted(inserted.items())})


if __name__ == "__main__":
    limits()
