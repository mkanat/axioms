"""Reopen every aligned column candidate, with and without fresh evidence."""

from __future__ import annotations

import json
from collections import Counter, defaultdict
from itertools import batched, combinations, combinations_with_replacement, pairwise
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Iterator

type Pair = tuple[str, str]
type Rows = tuple[tuple[str, ...], ...]
type Groups = dict[int, list[set[Pair]]]

BROWN = Path("tmp/symbols/brown")


def pair(x: str, y: str) -> Pair:
    """Canonicalize a symmetric candidate. The original rows retain orientation."""
    return (x, y) if x <= y else (y, x)


def groups(rows: Rows, *, same_row: bool = False) -> Groups:
    """Index cliques of aligned columns by the sentence IDs they consume."""
    result: Groups = defaultdict(list)
    indices = range(len(rows))
    choices = combinations_with_replacement if same_row else combinations
    for i, j in choices(indices, 2):
        left, right = rows[i], rows[j]
        for delta in range(1 - len(left), len(right)):
            columns = {
                pair(left[k], right[k + delta])
                for k in range(max(0, -delta), min(len(left), len(right) - delta))
            }
            if len(columns) > 1:
                result[(1 << i) | (1 << j)].append(columns)
    return result


def layers(seeds: set[Pair], index: Groups) -> Iterator[set[Pair]]:
    """Breadth first expansion, retiring each alignment after its first use."""
    seen = seeds.copy()
    pending = [columns for bundle in index.values() for columns in bundle]
    while pending:
        new: set[Pair] = set()
        waiting: list[set[Pair]] = []
        for columns in pending:
            if columns.isdisjoint(seen):
                waiting.append(columns)
            else:
                new.update(columns)
        new.difference_update(seen)
        if not new:
            return
        seen.update(new)
        yield new
        pending = waiting


def fresh(seeds: set[Pair], index: Groups, size: int) -> list[set[Pair]]:
    """Pairs reachable using at most the sentences in each allowed bitmask."""
    table: list[set[Pair]] = []
    for mask in range(1 << size):
        reached = seeds.copy()
        for used, bundle in index.items():
            if (used & mask) != used:
                continue
            previous = table[mask ^ used]
            for columns in bundle:
                if not columns.isdisjoint(previous):
                    reached.update(columns)
        table.append(reached)
    return table


def units() -> Iterator[Rows]:
    """Give each document one opening line."""
    first: dict[str, tuple[str, ...]] = {}
    with (BROWN / "train.txt").open() as lines, (BROWN / "train.ids").open() as ids:
        for doc, line in zip(ids, lines, strict=True):
            if doc not in first:
                first[doc] = tuple(line.casefold().split())
    for rows in batched(first.values(), 8):
        if len(rows) == 8:
            yield rows


def validation() -> tuple[Counter[str], dict[str, dict[Pair, set[int]]]]:
    """Keep test row IDs for exact left/right positions around each Mass."""
    counts: Counter[str] = Counter()
    contexts: dict[str, dict[Pair, set[int]]] = defaultdict(
        lambda: defaultdict[(Pair, set[int])](set)
    )
    with (BROWN / "test.txt").open() as lines:
        for i, line in enumerate(lines):
            words = line.casefold().split()
            counts.update(words)
            for (left, center), right in zip(pairwise(words), words[2:], strict=False):
                contexts[center][(left, right)].add(i)
    return counts, contexts


def confirmed(p: Pair, contexts: dict[str, dict[Pair, set[int]]]) -> bool:
    """Check the two central Masses have witnesses in distinct sentences."""
    left, right = contexts[p[0]], contexts[p[1]]
    return any(len(left[k] | right[k]) > 1 for k in left.keys() & right.keys())


def compare(
    strata: dict[tuple[int, int], set[Pair]],
    selected: set[Pair],
    positives: set[Pair],
    stats: Counter[str],
) -> None:
    """Count all matched comparisons within a single unit."""
    stats["pairs"] += len(selected)
    stats["confirmed"] += len(selected & positives)
    for pool in strata.values():
        chosen = pool & selected
        if not chosen:
            continue
        stats["both_seen"] += len(chosen)
        other = pool - chosen
        if not other:
            continue
        stats["matched"] += len(chosen)
        hits, rivals = len(chosen & positives), len(other & positives)
        stats["wins"] += hits * (len(other) - rivals)
        stats["losses"] += rivals * (len(chosen) - hits)
        stats["ties"] += hits * rivals + (len(chosen) - hits) * (len(other) - rivals)


def opportunities(
    universe: set[Pair], counts: Counter[str]
) -> dict[tuple[int, int], set[Pair]]:
    """Group observable pairs by both endpoint frequencies."""
    strata: dict[tuple[int, int], set[Pair]] = defaultdict(set)
    for p in universe:
        a, b = sorted(counts[x] for x in p)
        if a:
            strata[(a, b)].add(p)
    return strata


def main() -> None:
    """Score the frozen protocol."""
    counts, contexts = validation()
    scores: dict[str, Counter[str]] = defaultdict(Counter)
    for rows in units():
        vocab = sorted({word for row in rows for word in row})
        seeds = {(x, x) for x in vocab}
        universe = set(combinations(vocab, 2))
        positives = {p for p in universe if confirmed(p, contexts)}
        strata = opportunities(universe, counts)
        scores["units"]["count"] += 1
        index = groups(rows)
        passes = list(layers(seeds, index))
        direct = passes[0] if passes else set()
        unrestricted = set[Pair]().union(*passes)
        independent = fresh(seeds, index, len(rows))[-1] - seeds
        inclusive = set[Pair]().union(*layers(seeds, groups(rows, same_row=True)))
        for i, layer in enumerate(passes, 1):
            stats = scores[f"first_{i}"]
            stats["pairs"] += len(layer)
            stats["confirmed"] += len(layer & positives)
            stats["fresh"] += len(layer & independent)
        for label, selected in (
            ("all", universe),
            ("direct", direct),
            ("fresh", independent),
            ("unrestricted", unrestricted),
            ("same_allowed", inclusive),
        ):
            compare(strata, selected, positives, scores[label])
            scores[label]["saturated"] += int(selected == universe)
    print(json.dumps(scores, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
