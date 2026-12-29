"""Exact balanced Collection queries over a consistent record of Entity answers.

See ai/slop/collection_inference.md, especially Theorem 1. This uses the
reachability graph for weighted bipartite matching. Each augmentation moves
an entire batch, even when deep nesting gives an exponentially large weight.
"""

from __future__ import annotations

from collections import deque
from itertools import combinations
from typing import Protocol

type Participant = int | tuple[Participant, Participant]
type Pair = tuple[int, int]
type Terms = dict[Pair, int]


class Order(Protocol):
    """The graph stores comparisons of unordered pairs of distinct Entities."""

    def reachable(self, pair: Pair, other: Pair, /) -> bool:
        """Return whether the given answers imply pair <= other."""
        ...


def _leaves(participant: Participant) -> list[tuple[int, int]]:
    """List occurrences and depths for the weights 1 / 2**h."""
    pending = [(participant, 0)]
    leaves: list[tuple[int, int]] = []
    while pending:
        node, depth = pending.pop()
        if isinstance(node, int):
            leaves.append((node, depth))
        else:
            pending.extend(((node[0], depth + 1), (node[1], depth + 1)))
    return leaves


def expand(
    subject: Participant, first: Participant, second: Participant
) -> tuple[Terms, Terms]:
    """Expand the difference of squared distances with a common denominator."""
    people = [_leaves(p) for p in (subject, first, second)]
    height = max(depth for leaves in people for _, depth in leaves)
    shares: list[dict[int, int]] = []
    for leaves in people:
        weights: dict[int, int] = {}
        for entity, depth in leaves:
            weights[entity] = weights.get(entity, 0) + (1 << (height - depth))
        shares.append(weights)
    p, x, y = shares
    deltas = [
        (i, p.get(i, 0) - x.get(i, 0), p.get(i, 0) - y.get(i, 0))
        for i in sorted(p.keys() | x.keys() | y.keys())
    ]
    left: Terms = {}
    right: Terms = {}
    for (i, u, v), (j, w, z) in combinations(deltas, 2):
        # ||sum_i u_i p_i||² = -sum_{i<j} u_i u_j d_ij² for zero-sum u.
        coefficient = v * z - u * w
        if coefficient > 0:
            left[(i, j)] = coefficient
        elif coefficient < 0:
            right[(i, j)] = -coefficient
    if sum(left.values()) != sum(right.values()):
        raise ValueError("This Collection question is unbalanced")
    return left, right


def _deliver(graph: Order, supply: Terms, demand: Terms) -> bool:
    """Send every unit of supply to a reachable demand, rerouting as needed."""
    # Positive incoming amounts are the capacities of the reverse edges.
    incoming: dict[Pair, Terms] = {sink: {} for sink in demand}
    remaining = demand.copy()
    targets: dict[Pair, list[Pair]] = {}

    def find_path(source: Pair) -> tuple[Pair, dict[Pair, Pair]] | None:
        queue = deque([source])
        via: dict[Pair, Pair] = {source: source}
        while queue:
            start = queue.popleft()
            if start not in targets:
                targets[start] = [s for s in demand if graph.reachable(start, s)]
            for sink in targets[start]:
                if sink in via:
                    continue
                via[sink] = start
                if remaining[sink]:
                    return sink, via
                for sender in incoming[sink]:
                    if sender not in via:
                        via[sender] = sink
                        queue.append(sender)
        return None

    for source, weight in supply.items():
        amount = weight
        while amount:
            path = find_path(source)
            if path is None:
                return False
            sink, via = path
            # A path alternates unrestricted forward edges and reverse edges
            # bounded by what we have already sent to the corresponding sink.
            batch = min(amount, remaining[sink])
            sender = via[sink]
            while sender != source:
                batch = min(batch, incoming[via[sender]][sender])
                sender = via[via[sender]]

            amount -= batch
            remaining[sink] -= batch
            while True:
                sender = via[sink]
                incoming[sink][sender] = incoming[sink].get(sender, 0) + batch
                if sender == source:
                    break
                sink = via[sender]
                incoming[sink][sender] -= batch
                if not incoming[sink][sender]:
                    del incoming[sink][sender]
    return True


class Matching:
    """Compare the two sides of a balanced question using the given graph."""

    def __init__(self, graph: Order) -> None:
        """Use a graph built from Entity comparisons alone."""
        self._graph = graph

    def answer(
        self, subject: Participant, first: Participant, second: Participant
    ) -> frozenset[int]:
        """Return all possible answers (-1 first, 0 tie, 1 second)."""
        left, right = expand(subject, first, second)
        forward = _deliver(self._graph, left, right)
        backward = _deliver(self._graph, right, left)
        if forward and backward:
            return frozenset({0})
        if forward:
            return frozenset({-1})
        if backward:
            return frozenset({1})
        return frozenset({-1, 0, 1})
