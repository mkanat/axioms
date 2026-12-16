"""The two direct decision procedures and witnesses from Theorem 13."""

from __future__ import annotations

from itertools import combinations_with_replacement, product
from typing import TYPE_CHECKING

from .depth import PAIR, Decision, Record

if TYPE_CHECKING:
    from collections.abc import Iterator, Sequence

type Wire = bool | tuple[str, int, int]
type Network = tuple[Wire, ...]


def reach(r: Record, scores: Sequence[int]) -> Iterator[tuple[bool, list[int]]]:
    """Return necessity and a completion for each query in a valid depth-one record."""
    if not r.holds(scores, ()):
        raise ValueError("A supplied completion must be valid")
    graph: list[list[int]] = [[] for _ in range(2 * r.count)]
    for d in r.decisions:
        if len(d.names) > PAIR:
            raise ValueError("The signed graph only works for depth one")
        a, b = d.names[0], d.names[-1]
        u, v = 2 * a + int(d.positive), 2 * b + int(d.positive)
        graph[u ^ 1].append(v)
        graph[v ^ 1].append(u)
    for i in r.ports:
        seen: set[int] = set()
        stack = [2 * i]
        while stack:
            j = stack.pop()
            if j not in seen:
                seen.add(j)
                stack.extend(graph[j])
        bonus = abs(scores[i]) + 1
        yield (
            2 * i + 1 in seen,
            [
                x + bonus * (int(2 * v + 1 in seen) - int(2 * v in seen))
                for v, x in enumerate(scores)
            ],
        )


def orders() -> Iterator[tuple[Record, tuple[int, ...]]]:
    """Every consistent signed system on three individuals, up to reordering."""
    # Compress the distinct nonzero magnitudes to 1,2,3. This preserves every test.
    n = 3
    found: set[tuple[Decision, ...]] = set()
    for scores in product(range(-n, n + 1), repeat=n):
        full = tuple(
            Decision((i,) if i == j else (i, j), positive=scores[i] + scores[j] > 0)
            for i, j in combinations_with_replacement(range(n), 2)
            if scores[i] + scores[j]
        )
        for mask in range(1 << len(full)):
            decisions = tuple(d for j, d in enumerate(full) if mask >> j & 1)
            if decisions not in found:
                found.add(decisions)
                yield Record(n, decisions, tuple(range(n))), scores


def gates(net: Network) -> Record:
    """Print one extra individual for each wire. The gate values aren't used."""
    g = len(net)
    decisions: list[Decision] = []
    for i, wire in enumerate(net):
        if isinstance(wire, bool):
            if wire:
                decisions.append(Decision((i,), positive=True))
            continue
        op, a, b = wire
        if not (op in {"&", "|"} and 0 <= a < i and 0 <= b < i):
            raise ValueError("Expected an ordered monotone circuit")
        h = g + i
        decisions.append(Decision((i, h), positive=True))
        if a == b or op == "|":
            decisions.append(Decision((a, h), positive=False))
            if a != b:
                decisions.append(Decision((b, h), positive=False))
        else:
            decisions.append(Decision((a, b, h), positive=False))
    return Record(2 * g, tuple(decisions), tuple(range(g)))


def completion(values: Sequence[bool]) -> list[int]:
    """All true gives the supplied completion. The evaluated circuit gives the signs."""
    g = len(values)
    z = [2 * i + 2 - (0 if v else (g + 1) * 4 ** (g - i)) for i, v in enumerate(values)]
    return [*z, *(1 - a for a in z)]


def evaluate(net: Network) -> list[bool]:
    """Read the circuit in its given order."""
    values: list[bool] = []
    for wire in net:
        if isinstance(wire, bool):
            values.append(wire)
        else:
            op, a, b = wire
            values.append(
                values[a] and values[b] if op == "&" else values[a] or values[b]
            )
    return values


def networks() -> Iterator[Network]:
    """Two constants and two gates with arbitrary sharing, then long chains."""

    def options(i: int) -> list[Wire]:
        return [
            (op, a, b)
            for op in ("&", "|")
            for a, b in combinations_with_replacement(range(i), 2)
        ]

    for a, b in product((False, True), repeat=2):
        for c, d in product(options(2), options(3)):
            yield a, b, c, d
    for op in ("&", "|"):
        yield (op == "&", False, *((op, 0, i) for i in range(1, 100)))
