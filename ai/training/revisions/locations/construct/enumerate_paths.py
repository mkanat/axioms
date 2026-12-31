"""Exhaustively check construction from equal Masses in two short paragraphs."""

from __future__ import annotations

from itertools import combinations, pairwise, product
from typing import NamedTuple

type Spelling = tuple[int, ...]
type Chain = tuple[tuple[int, int], ...]


class Result(NamedTuple):
    """Summarize all longest chains and the insertions they support."""

    first: Chain
    last: Chain
    mandatory: set[int]
    optional: set[int]
    options: tuple[set[Spelling], ...]


def _longest(x: Spelling, y: Spelling) -> list[Chain]:
    """Try every pair of position subsets, starting with the largest."""
    for size in range(min(len(x), len(y)), 0, -1):
        chains: list[Chain] = []
        for xs, ys in product(
            combinations(range(len(x)), size), combinations(range(len(y)), size)
        ):
            chain = tuple(zip(xs, ys, strict=True))
            if all(x[i] == y[j] for i, j in chain):
                chains.append(chain)
        if chains:
            return chains
    return [()]


def oracle(x: Spelling, y: Spelling) -> Result:
    """Collect spellings by gap and feasible insertion totals by whole chain.

    Gap j precedes y[j], with gap len(y) after the final symbol. An empty
    spelling is supported only if some chain leaves the gap empty even when
    every proposed insertion is required.
    """
    chains = _longest(x, y)
    options: tuple[set[Spelling], ...] = tuple(set() for _ in range(len(y) + 1))
    mandatory: set[int] = set()
    optional: set[int] = set()
    for chain in chains:
        spans: list[Spelling] = [()] * len(options)
        bounds = ((-1, -1), *chain, (len(x), len(y)))
        for (a, b), (i, j) in pairwise(bounds):
            if j == b + 1:
                spans[j] = x[a + 1 : i]
        for support, span in zip(options, spans, strict=True):
            support.add(span)

        sizes = [len(span) for span in spans if span]
        mandatory.add(sum(sizes))
        optional.update(sum(choice) for choice in product(*((0, n) for n in sizes)))

    # The earliest pairs in the reversed paragraphs have the largest
    # original coordinates, reading each chain from its end.
    last = max(chain[::-1] for chain in chains)[::-1]
    return Result(min(chains), last, mandatory, optional, options)
