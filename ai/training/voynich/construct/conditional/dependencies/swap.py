"""Follow-up with two held witnesses and exact distance-two count matching."""

from __future__ import annotations

from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from dataclasses import astuple
from hashlib import sha256
from itertools import combinations
from multiprocessing import get_context
from typing import TYPE_CHECKING

from ai.training.voynich.construct.columns import sign
from ai.training.voynich.construct.conditional import corpus
from ai.training.voynich.construct.score import save

from .cross import RESULTS, Scores, edges, groups, triples

if TYPE_CHECKING:
    from ai.training.voynich.construct.data import Edge
    from ai.training.voynich.construct.score import Values

    from .cross import Counts, Groups


def contrast(counts: Counts, m: str, left: Edge, right: Edge) -> int:
    """Compare support for a pair of observations against swapped endpoints."""
    a, b = left
    r, s = right
    return sign(
        counts[(a, m, r)] + counts[(b, m, s)] - counts[(a, m, s)] - counts[(b, m, r)]
    )


def compare(train: Counts, held: Groups, *, cap: bool) -> dict[str, Scores]:
    """Match the distance-two counts under the two assignments."""
    adjacent: set[Edge] = set()
    distance: Counter[Edge] = Counter()
    control: Counts = Counter()
    for (a, m, r), n in train.items():
        adjacent.update(((a, m), (m, r)))
        distance[(a, r)] += n
        control[(a, edges(m), r)] += n
    by_center: dict[str, list[Edge]] = defaultdict(list)
    for a, m, r in held:
        if (a, m) in adjacent and (m, r) in adjacent:
            by_center[m].append((a, r))
    scores = {"all": Scores(), "positive": Scores()}
    for m, options in by_center.items():
        pairs = options
        if cap and len(pairs) > 500:
            pairs = sorted(pairs, key=lambda p: sha256(" ".join(p).encode()).digest())[
                :500
            ]
        for (a, r), (b, s) in combinations(pairs, 2):
            if a == b or r == s:
                continue
            u, v = distance[(a, r)], distance[(b, s)]
            w, z = distance[(a, s)], distance[(b, r)]
            if not ((u == w and v == z) or (u == z and v == w)):
                continue
            first, second = held[(a, m, r)], held[(b, m, s)]
            n = sum(first) * sum(second) - sum(
                i * j for i, j in zip(first, second, strict=True)
            )
            if not n:
                continue
            vote = contrast(train, m, (a, b), (r, s))
            other = contrast(control, edges(m), (a, b), (r, s))
            scores["all"].add(n, 0, vote, other)
            if u and v:
                scores["positive"].add(n, 0, vote, other)
    return scores


def panel(key: tuple[str, str]) -> list[Values]:
    """Use the same held groups as for the quartets."""
    train, held = corpus.load(*key)
    counts = Counter(triples(corpus.rows(train), facing=False))
    scores = compare(counts, groups(held, facing=False), cap=key[0] == "large")
    print(*key, flush=True)
    return [(*key, k, *astuple(s)) for k, s in scores.items()]


if __name__ == "__main__":
    with ProcessPoolExecutor(max_workers=4, mp_context=get_context("spawn")) as pool:
        tables = list(pool.map(panel, corpus.keys()))
    save(
        RESULTS / "swaps.tsv",
        "sample panel slice pairs decided wins losses ties control2 gain2 loss2 largest",
        (row for scores in tables for row in scores),
    )
