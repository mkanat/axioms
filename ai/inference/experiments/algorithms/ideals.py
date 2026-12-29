"""Exact balanced queries by cuts in the order of Entity distances.

A set of distances is upward closed if containing a distance obliges it
to contain every distance known to be at least as long. A positive total
coefficient on such a set allows a positive answer. Conversely, any list of
distances splits into a constant plus positive jumps on upward closed sets.
See §3 of ai/slop/collection_inference.md for the drawing construction.
"""

from __future__ import annotations

from collections import deque
from typing import TYPE_CHECKING

from ai.inference.experiments.algorithms.chains import Closure
from ai.inference.experiments.algorithms.matching import expand

if TYPE_CHECKING:
    from ai.inference.experiments.algorithms.matching import (
        Order,
        Pair,
        Participant,
        Terms,
    )

_ALL = frozenset({-1, 0, 1})
_TIE = frozenset({0})
_FIRST = frozenset({-1})
_SECOND = frozenset({1})


def _positive_cut(graph: Order, rewards: Terms, costs: Terms) -> bool:
    """Check whether an upward closed set earns more than it costs.

    Taking a reward obliges us to pay each reachable cost once. Taking
    further rewards in the closure can only help. Use a maximum closure
    cut with these implications, implemented by FIFO push-relabel.
    """
    offset = len(rewards)
    n = offset + len(costs)
    total = sum(rewards.values())
    excess = [*rewards.values(), *(-c for c in costs.values())]
    edges: list[dict[int, int]] = [{} for _ in range(n)]
    for i, pair in enumerate(rewards):
        for j, other in enumerate(costs, offset):
            if graph.reachable(pair, other):
                edges[i][j] = total
        if not edges[i]:
            return True

    # Start with every reward supplied and each cost able to absorb its
    # weight. Use reverse edges to move previously assigned flow.
    height = [1] * offset + [0] * len(costs)
    active = deque(range(offset))
    while active:
        u = active.popleft()
        while excess[u] > 0:
            for v, capacity in edges[u].items():
                if capacity and height[u] == height[v] + 1:
                    amount = min(excess[u], capacity)
                    edges[u][v] -= amount
                    edges[v][u] = edges[v].get(u, 0) + amount
                    excess[u] -= amount
                    excess[v] += amount
                    if 0 < excess[v] <= amount:
                        active.append(v)
                    if excess[u] == 0:
                        break
            else:
                # Unsatisfied costs have height zero. If u's height reaches
                # n, no residual path from u can reach any unsatisfied cost.
                height[u] = 1 + min(
                    (height[v] for v, cap in edges[u].items() if cap), default=n
                )
                if height[u] >= n:
                    return True
    return False


def _check_remaining(graph: Closure, rewards: Terms, costs: Terms) -> bool:
    """Try a rank-by-rank certificate before building a cut network.

    Both lists follow the same longest-first ordering. If the i-th unit
    of reward always implies the i-th unit of cost, no set can profit.
    Compare consecutive runs of identical units in a single step.
    """
    charges = iter(costs.items())
    other, remaining = next(charges)
    for pair, reward in rewards.items():
        weight = reward
        while weight:
            if not remaining:
                other, remaining = next(charges)
            if not graph.reachable(pair, other):
                return _positive_cut(graph, rewards, costs)
            amount = min(weight, remaining)
            weight -= amount
            remaining -= amount
    return False


def _prefixes(graph: Closure, left: Terms, right: Terms) -> frozenset[int]:
    """Find signs from longest-first prefixes, then check any missing sign."""
    representatives: dict[int, Pair] = {}
    weights: dict[int, int] = {}
    for terms, sign in ((left, 1), (right, -1)):
        for pair, weight in terms.items():
            rank = graph.class_id(pair)
            if rank is None:
                # A nonzero isolated term and its complement are both
                # upward closed, with opposite weights by balance.
                return _ALL
            representatives[rank] = pair
            weights[rank] = weights.get(rank, 0) + sign * weight

    positive: Terms = {}
    negative: Terms = {}
    prefix = 0
    direction = 0
    for rank in sorted(weights):
        weight = weights[rank]
        if not weight:
            continue
        if weight > 0:
            positive[representatives[rank]] = weight
        else:
            negative[representatives[rank]] = -weight
        if not direction:
            direction = weight
        prefix += weight
        if direction * prefix < 0:
            return _ALL

    # Every prefix is upward closed. Unless all the coefficients vanished
    # on contracting ties, the first nonzero prefix proves one sign already.
    if direction > 0:
        return _ALL if _check_remaining(graph, negative, positive) else _SECOND
    if direction < 0:
        return _ALL if _check_remaining(graph, positive, negative) else _FIRST
    return _TIE


class Ideals:
    """Determine all answers given consistent comparisons of individual Entities."""

    def __init__(self, graph: Order) -> None:
        """Use the same distance order for every question."""
        self._graph = graph

    def answer(
        self, subject: Participant, first: Participant, second: Participant
    ) -> frozenset[int]:
        """Return the possible signs of the balanced squared-distance difference."""
        left, right = expand(subject, first, second)
        if isinstance(self._graph, Closure):
            return _prefixes(self._graph, left, right)
        first_possible = _positive_cut(self._graph, right, left)
        second_possible = _positive_cut(self._graph, left, right)
        if first_possible:
            return _ALL if second_possible else _FIRST
        return _SECOND if second_possible else _TIE
