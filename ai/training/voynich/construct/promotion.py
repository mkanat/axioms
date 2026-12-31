"""Audit the one second-round Voynich promotion under alternative seeds of similar frequency."""

from __future__ import annotations

from itertools import combinations
from typing import TYPE_CHECKING

from . import data
from .reciprocity import Run, borrow, choices, edges, encode, observed
from .reciprocity_score import donations, donor_rate, parts
from .score import RESULTS, save
from .similarity import merge

if TYPE_CHECKING:
    from .data import Edge
    from .score import Values

SEED = ("chedy", "shedy")
PAIR = ("ain", "air")


def eligible_seeds(run: Run) -> list[Edge]:
    """Match both counts within a factor of two and require a shared candidate slot."""
    a, b = sorted(run.counts[w] for w in SEED)
    result = []
    for x, y in combinations(sorted(run.pool), 2):
        u, v = sorted((run.counts[x], run.counts[y]))
        if y in run.pool[x] and a <= 2 * u and u <= 2 * a and b <= 2 * v and v <= 2 * b:
            result.append((x, y))
    return result


def trace(run: Run, seeds: list[Edge]) -> list[Values]:
    """Replay each seed in isolation with the outer and four reduced rows."""
    pool = {w: run.pool[w] for w in PAIR}
    words = set().union(*pool.values())
    evidence = [(run.model.rows[0], run.model.mates), *run.checks]
    votes: list[list[int]] = [[] for _ in seeds]
    for raw, mates in evidence:
        base = {w: raw.get(w, set()) for w in words}
        index: dict[str, int] = {}
        masks = encode(merge(base, mates), base, index)
        for i, seed in enumerate(seeds):
            extra = borrow(
                base, {seed} if seed != ("-", "-") else set(), run.model.blocked
            )
            delta = encode(merge(extra, mates), extra, index)
            updated = {w: m | delta.get(w, 0) for w, m in masks.items()}
            votes[i].append(int(PAIR in choices(updated, pool, unique=True)))
    return [(*seed, *v, sum(v[1:])) for seed, v in zip(seeds, votes, strict=True)]


def main() -> None:
    """Run the exploratory checks only on the fold in which the change occurred."""
    train, held = data.divide(data.SOURCE, "s0")
    run = Run.learn(data.lines(train), parts("eva", "s0"))
    target = observed(data.lines(held)) - observed(data.lines(train))
    rounds = list(run.cycle("chain", "replay"))
    first = rounds[0][3]
    second = edges(borrow(run.model.rows[0], {PAIR}, run.model.blocked)) - first
    if rounds[0][1] != {SEED} or rounds[1][1] != {SEED, PAIR} or rounds[1][3] != second:
        raise ValueError("Promotion changed")
    seeds = eligible_seeds(run)
    if SEED not in seeds:
        raise ValueError("Missing actual seed")
    save(
        RESULTS / "promotion.tsv",
        "a b outer omit1 omit2 omit3 omit4 votes",
        trace(run, [("-", "-"), *seeds]),
    )
    sources = donations(run)
    rows = []
    for a, b in (PAIR, PAIR[::-1]):
        for w in sorted(run.pool[a]):
            if (
                run.counts[b] <= 2 * run.counts[w]
                and run.counts[w] <= 2 * run.counts[b]
            ):
                m, h = donor_rate(a, w, sources, run.model.blocked, target - first)
                _, duplicate = donor_rate(a, w, sources, run.model.blocked, first)
                rows.append((a, w, int(w == b), m - duplicate, h))
    save(RESULTS / "promotion-donors.tsv", "recipient donor selected fresh hits", rows)


if __name__ == "__main__":
    main()
