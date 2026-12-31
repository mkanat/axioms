"""Regenerate existing position-based hypotheses without consulting their evaluations."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from itertools import combinations
from typing import TYPE_CHECKING

from ai.training.bridges.compare import best
from ai.training.bridges.sets import EDGES, cover, inventory, possible
from ai.training.completion.index import ROOT
from ai.training.linked.measure import END, START, fraction, frame
from ai.training.linked.reciprocal import subset, suggest
from ai.training.meaning.open_transfer import K, Matched, nearest, read
from ai.training.meaning.run import generator, probes, sentences
from ai.training.reciprocity.align import Matrix, derive, narrow
from ai.training.reciprocity.scale import opportunities

if TYPE_CHECKING:
    from collections.abc import Iterable
    from fractions import Fraction
    from typing import TextIO

    from ai.training.reciprocity.align import Pair

OUT = ROOT / "lexicon/observations"
CORPORA = ("brown", "books")
METHODS = ("Adjacent", "Adjacent-k", "Frame", "Frame-k")


def ranked() -> None:
    """Keep all top-three ties, the exact five earlier controls and reverse choices."""
    data = read()
    pools = (
        *nearest(data.adjacent, data.counts, K),
        *nearest(data.frames, data.counts, K),
    )
    forbidden = {
        w
        for file in ("probes.txt", "replication.txt")
        for _, group in probes(file)
        for w in group
    }
    matched = Matched(data.counts)
    trials = [generator(seed) for seed in range(1, 6)]
    counts: Counter[str] = Counter()
    with (OUT / "ranked.tsv").open("w", encoding="utf-8") as f:
        for i, x in enumerate(data.words):
            if x in forbidden:
                continue
            for method, pool in zip(METHODS, pools, strict=True):
                ids = pool[i]
                others = [matched.replace(i, ids, rng) for rng in trials]
                counts[method] += len(ids)
                for n, j in enumerate(ids):
                    controls = [data.words[alternative[n]] for alternative in others]
                    print(
                        method,
                        x,
                        data.words[j],
                        int(i in pool[j]),
                        *controls,
                        sep="\t",
                        file=f,
                    )
    print("ranked", len(data.words), "words", counts)


def record_layers(train: Matrix, f: TextIO, *, guarded: bool) -> None:
    """Log every narrow pair, including all pairs never selected by any pass."""
    pool, left, right = narrow(train, guarded=guarded)
    layers = list(derive(pool, left, right))
    fixed, counts = opportunities(pool, (left, right), layers[0])
    stage = {pair: step for step, layer in enumerate(layers, 1) for pair in layer}
    print("guarded", guarded, len(pool), "candidates", list(map(len, layers)))
    for pair in sorted(pool):
        x, y = pair
        print(
            int(guarded),
            x,
            y,
            stage.get(pair, 0),
            len(pool[pair]),
            train.uses[x],
            train.uses[y],
            *train.common(x, y),
            fixed[pair],
            *counts.get(pair, (0, 0, 0)),
            sep="\t",
            file=f,
        )


def recursive(corpus: str) -> None:
    """Preserve both exposure screens of the earlier recursive search."""
    matrix = Matrix(sentences([corpus], "train"))
    with (OUT / f"{corpus}.tsv").open("w", encoding="utf-8") as f:
        for choice in (False, True):
            record_layers(matrix, f, guarded=choice)


def quartets() -> None:
    """Retain all sets before the earlier disjointness and strength selections."""
    evidence = inventory()
    groups = possible(evidence.eligible)
    decisive = 0
    with (OUT / "quartets.tsv").open("w", encoding="utf-8") as f:
        for words in sorted(groups):
            raw = {
                (i, j): fraction(evidence.narrow[(words[i], words[j])], 1)
                for i, j in EDGES
            }
            normalized = {
                (i, j): cover(
                    value.numerator, evidence.freq[words[i]] + evidence.freq[words[j]]
                )
                for (i, j), value in raw.items()
            }
            winners = best(normalized)
            decisive += len(winners) == 1
            print(
                *words,
                "".join(map(str, winners)),
                "".join(map(str, best(raw))),
                sep="\t",
                file=f,
            )
    print("quartets", len(groups), decisive)


def shared(source: Iterable[str]) -> tuple[Counter[str], Counter[str], Counter[Pair]]:
    """Repeat the two-through-eight occupant discovery, retaining the competitors."""
    words: dict[str, int] = {}
    uses: Counter[str] = Counter()
    seen: defaultdict[int, set[int]] = defaultdict(set)
    for line in source:
        tokens = line.casefold().split()
        uses.update(tokens)
        ids = [START, *(words.setdefault(w, len(words) + 3) for w in tokens), END]
        for i, x in enumerate(ids[1:-1], 1):
            seen[frame(ids[i - 1], ids[i + 1])].add(x)
    sizes: Counter[str] = Counter()
    pairs: Counter[Pair] = Counter()
    names = {i: w for w, i in words.items()}
    for occupants in seen.values():
        types = [names[x] for x in occupants]
        sizes.update(types)
        if 2 <= len(types) <= 8:
            pairs.update(combinations(sorted(types), 2))
    return uses, sizes, pairs


def rivals(
    sizes: Counter[str], pairs: Counter[Pair]
) -> dict[str, list[tuple[Fraction, str]]]:
    """Keep the direct competition for each Mass before testing reciprocity."""
    ranked: defaultdict[str, list[tuple[Fraction, str]]] = defaultdict(list)
    for (x, y), n in pairs.items():
        if n >= 2:
            value = fraction(n, sizes[x] + sizes[y] - n)
            ranked[x].append((value, y))
            ranked[y].append((value, x))
    for values in ranked.values():
        values.sort(reverse=True)
    return dict(ranked)


def linked(half: int) -> None:
    """Cross-check all mutual first choices and retain each side's best alternatives."""
    choices, frequencies = suggest(subset(half))
    uses, sizes, pairs = shared(subset(half))
    if uses != frequencies:
        raise ValueError("Different training text")
    options = rivals(sizes, pairs)
    top = {x: v[0][1] for x, v in options.items() if len(v) == 1 or v[0][0] != v[1][0]}
    check = {frozenset((x, y)) for x, y in top.items() if top.get(y) == x}
    if check != {frozenset(pair) for pair in choices}:
        raise ValueError("Inconsistent mutual first choices")
    with (OUT / f"half{half}.tsv").open("w", encoding="utf-8") as f:
        for x, y in sorted(top.items()):
            if top.get(y) != x:
                continue
            others = options[x][1:]
            second = sorted(w for score, w in others if score == others[0][0])
            print(x, y, uses[x], uses[y], *second, sep="\t", file=f)
    print("half", half, len(top), "first choices", len(check), "mutual")


def main() -> None:
    """Derive the projections separately to bound peak memory."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "mode", choices=(*CORPORA, "quartets", "ranked", "half0", "half1")
    )
    mode = parser.parse_args().mode
    OUT.mkdir(exist_ok=True, parents=True)
    if mode == "ranked":
        ranked()
    elif mode == "quartets":
        quartets()
    elif mode in CORPORA:
        recursive(mode)
    else:
        linked(int(mode[-1]))


if __name__ == "__main__":
    main()
