"""Transfer the order of two endpoint Masses to a second observed midpoint."""

from __future__ import annotations

from collections import Counter, defaultdict
from itertools import combinations
from typing import TYPE_CHECKING

from ai.training.opposition.partners import study
from ai.training.opposition.run import distinct_rows_option, probes, rows
from ai.training.opposition.swaps import check_swaps

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.opposition.run import Pair, Triple


def triples(row: list[str]) -> Iterator[Triple]:
    """Extract ordered triples of three distinct alphabetic Masses."""
    for x, m, y in zip(row, row[1:], row[2:], strict=False):
        if x != m != y and x != y and x.isalpha() and m.isalpha() and y.isalpha():
            yield x, m, y


def discover(seen: set[Triple]) -> tuple[Counter[Pair], Counter[str]]:
    """Count endpoint pairs reversible around each midpoint and each pair of them."""
    middles: dict[Pair, list[str]] = defaultdict(list)
    for x, m, y in seen:
        if x < y and (y, m, x) in seen:
            middles[(x, y)].append(m)
    shared: Counter[Pair] = Counter()
    individual: Counter[str] = Counter()
    for group in middles.values():
        individual.update(group)
        shared.update(combinations(sorted(group), 2))
    return shared, individual


def observations(
    middles: set[str], excluded: set[str], *, distinct: bool = False
) -> tuple[Counter[Triple], set[Triple]]:
    """Split Wiki training articles by ID and leave exploratory endpoints out."""
    seen: Counter[Triple] = Counter()
    held: set[Triple] = set()
    for doc, row in rows(["wiki"], distinct=distinct, by_parity=True):
        if middles.isdisjoint(row):
            continue
        training = int(doc.removeprefix("train")) % 2 == 0
        for x, m, y in triples(row):
            if m not in middles or x in excluded or y in excluded:
                continue
            if training:
                seen[(x, m, y)] += 1
            else:
                held.add((x, m, y))
    return seen, held


def proposals(pair: Pair, seen: Counter[Triple]) -> Iterator[tuple[Triple, str, bool]]:
    """Construct an unobserved order and record the evidence for it."""
    for (x, m, y), count in seen.items():
        candidate = (y, m, x)
        if m not in pair or x in pair or y in pair or candidate in seen:
            continue
        k = pair[1] if m == pair[0] else pair[0]
        same = seen[(x, k, y)]
        reverse = seen[(y, k, x)]
        status = ("neither", "same", "reverse", "both")[bool(same) + 2 * bool(reverse)]
        yield candidate, status, count == 1 and same + reverse == 2


def report(pair: Pair, seen: Counter[Triple], held: set[Triple]) -> None:
    """Count distinct constructions with later confirmation in other articles."""
    totals: Counter[tuple[str, str, str]] = Counter()
    hits: Counter[tuple[str, str, str]] = Counter()
    examples: dict[tuple[str, bool], list[str]] = defaultdict(list)
    for candidate, status, matched in proposals(pair, seen):
        _, m, _ = candidate
        found = candidate in held
        for group in (m, "pooled"):
            for subset in ["all", "matched"] if matched else ["all"]:
                key = subset, group, status
                totals[key] += 1
                hits[key] += found
        if status == "both" and len(examples[(m, found)]) < 5:
            examples[(m, found)].append(" ".join(candidate))
    print("Midpoints", *pair)
    for key, count in sorted(totals.items()):
        print(*key, hits[key], "/", count, f"{100 * hits[key] / count:.2f}%")
    for (m, found), sample in sorted(examples.items()):
        print(m, "confirmed" if found else "unconfirmed", " | ".join(sample))


def run(*, distinct: bool = False) -> None:
    """Compare shared reversibility with the two individually broadest midpoints."""
    sample = {
        triple
        for doc, row in rows(["wiki"])
        if int(doc.removeprefix("train")) % 10 == 0
        for triple in triples(row)
    }
    shared, individual = discover(sample)
    del sample
    ranked = sorted(shared, key=lambda p: (-shared[p], p))
    broad = sorted(individual, key=lambda m: (-individual[m], m))
    print("Shared endpoints", [(p, shared[p]) for p in ranked[:3]])
    print("Individual counts", [(m, individual[m]) for m in broad[:4]])
    pairs = [ranked[0], (broad[0], broad[1])]
    groups = probes()
    excluded = {w for k in ("opposite", "replication") for q in groups[k] for w in q}
    seen, held = observations(
        {m for p in pairs for m in p}, excluded, distinct=distinct
    )
    for pair in pairs:
        report(pair, seen, held)
    if not distinct:
        check_swaps(
            {
                (x, m, y): status
                for (y, m, x), status, matched in proposals(pairs[0], seen)
                if matched and status in {"same", "both"} and (y, m, x) not in held
            }
        )
    study(pairs[0], seen, held)


if __name__ == "__main__":
    run(distinct=distinct_rows_option())
