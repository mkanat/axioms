"""Construct exact continuation circuits by explicit tables and symbolic elimination."""

from __future__ import annotations

from dataclasses import dataclass
from itertools import combinations
from typing import TYPE_CHECKING

from .circuit import Printer

if TYPE_CHECKING:
    from collections.abc import Iterator

    from .books import Formula
    from .circuit import Circuit, Work

type Order = tuple[int, ...]


def min_fill(f: Formula) -> tuple[Order, int]:
    """Greedily minimize new primal edges. Count candidate and pair inspections."""
    graph: dict[int, set[int]] = {v: set() for v in range(1, f.n + 1)}
    checks = 0
    for clause in f.clauses:
        for a, b in combinations(sorted(set(map(abs, clause))), 2):
            graph[a].add(b)
            graph[b].add(a)
            checks += 1
    order: list[int] = []
    while graph:
        candidates: list[tuple[int, int, int]] = []
        for v, neighbors in graph.items():
            degree = len(neighbors)
            checks += 1 + degree * (degree - 1) // 2
            missing = sum(b not in graph[a] for a, b in combinations(neighbors, 2))
            candidates.append((missing, degree, v))
        _, _, v = min(candidates)
        order.append(v)
        adjacent = graph.pop(v)
        for a in adjacent:
            graph[a].remove(v)
            graph[a].update(adjacent - {a})
            checks += 1 + len(adjacent)
    return tuple(order), checks


def _check(f: Formula, order: Order) -> None:
    if sorted(order) != list(range(1, f.n + 1)):
        raise ValueError("Need exactly one elimination per target")


def _support(row: tuple[int, ...]) -> int:
    mask = 0
    for x in row:
        mask |= 1 << (abs(x) - 1)
    return mask


@dataclass
class _Table:
    """Rows in increasing order of global assignment masks on the boundary."""

    scope: int
    values: dict[int, int]


def _subsets(mask: int) -> Iterator[int]:
    bits = mask
    while bits:
        yield bits
        bits = (bits - 1) & mask
    yield 0


def table(f: Formula, order: Order) -> tuple[Circuit, Work]:
    """Build the elimination bags and tabulate their messages to their parents."""
    _check(f, order)
    p = Printer(f.n)
    todo = [(_support(c), c) for c in f.clauses]
    messages: list[_Table] = []
    for v in order:
        bit = 1 << (v - 1)
        p.work.checks += len(todo) + len(messages)
        local = [(s, c) for s, c in todo if s & bit]
        todo = [(s, c) for s, c in todo if not s & bit]
        children = [t for t in messages if t.scope & bit]
        other = [t for t in messages if not t.scope & bit]
        bag = bit
        for scope, _ in local:
            bag |= scope
        for t in children:
            bag |= t.scope
        p.work.width = max(p.work.width, bag.bit_count())
        out: dict[int, int] = {}
        for partial in _subsets(bag ^ bit):
            branches: list[int] = []
            for choice in (False, True):
                bits = partial | (bit if choice else 0)
                p.work.entries += 1
                lookups: list[int] = []
                for _, c in local:
                    p.work.checks += 1
                    if not any(bool(bits & (1 << (abs(x) - 1))) == (x > 0) for x in c):
                        break
                else:
                    lookups.append(p.pin(v if choice else -v))
                    for child in children:
                        p.work.checks += 1
                        lookups.append(child.values[bits & child.scope])
                    branches.append(p.fold("&", lookups))
            out[partial] = p.fold("|", branches)
        p.work.peak_rows = max(
            p.work.peak_rows, len(out) + sum(len(t.values) for t in messages)
        )
        messages = [*other, _Table(bag ^ bit, out)]
    if todo or any(t.scope for t in messages):
        raise ArithmeticError("Unconsumed clauses or boundary variables")
    return p.export(p.fold("&", (t.values[0] for t in messages))), p.work


def symbolic(
    f: Formula,
    order: Order,
    *,
    local: bool = True,
    factor: bool = True,
    profile: bool = False,
) -> tuple[Circuit, Work]:
    """Eliminate by restriction, sharing identical subexpressions syntactically."""
    _check(f, order)
    p = Printer(f.n, factor=factor)
    forest: list[int] = [p.fold("|", map(p.literal, c)) for c in f.clauses]
    if profile:
        p.checkpoint(forest)
    for v in order:
        mask = 1 << (v - 1)
        p.work.checks += len(forest)
        if local:
            active = [x for x in forest if p.scope[x] & mask]
            forest = [x for x in forest if not p.scope[x] & mask]
        else:
            active = forest
            forest = []
        root = p.fold("&", active)
        p.work.width = max(p.work.width, (p.scope[root] | mask).bit_count())
        lo = p.join("&", p.pin(-v), p.restrict(root, v, value=False))
        hi = p.join("&", p.pin(v), p.restrict(root, v, value=True))
        forest.append(p.join("|", lo, hi))
        if profile:
            p.checkpoint(forest)
    return p.export(p.fold("&", forest)), p.work


def positive(f: Formula) -> tuple[Circuit, Work]:
    """If every literal is positive, choose the greatest allowed assignment."""
    if any(x < 0 for c in f.clauses for x in c):
        raise ValueError("Expected all positive literals")
    p = Printer(f.n)
    legal = [p.join("|", p.pin(-i), p.pin(i)) for i in range(1, f.n + 1)]
    tests = [p.fold("|", map(p.pin, c)) for c in f.clauses]
    p.work.checks = 3 * len(f.clauses)
    return p.export(p.fold("&", [*legal, *tests])), p.work
