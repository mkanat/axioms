"""Exactly-one rows and columns with pinned prefix flags and a Boolean circuit."""

from __future__ import annotations

from itertools import permutations
from typing import TYPE_CHECKING

from .books import FREE, Formula
from .circuit import Printer

if TYPE_CHECKING:
    from collections.abc import Iterator, Sequence

    from .circuit import Circuit, Work

type Line = tuple[tuple[int, ...], tuple[int, ...]]
type Matrix = list[list[int]]
type Edge = tuple[int, int]


def lines(n: int) -> Iterator[Line]:
    """Return edge and prefix variable indices, first rows and then columns."""
    for line in range(2 * n):
        start = n * n + line * (n - 1) + 1
        flags = tuple(range(start, start + n - 1))
        edges = tuple(
            1 + (line * n + j if line < n else j * n + line - n) for j in range(n)
        )
        yield edges, flags


def variable_count(n: int) -> int:
    """Include n-1 prefix flags on every row and column."""
    return n * n + 2 * n * (n - 1)


def formula(n: int) -> Formula:
    """Encode a permutation. Each prefix flag says the choice has already occurred."""
    if n < 1:
        raise ValueError("Expected a positive side length")
    clauses: list[tuple[int, ...]] = []
    for edges, flags in lines(n):
        if not flags:
            clauses.append((edges[0],))
            continue
        clauses.extend(((-edges[0], flags[0]), (edges[0], -flags[0])))
        for i in range(1, n - 1):
            before, edge, after = flags[i - 1], edges[i], flags[i]
            clauses.extend(
                (
                    (-before, after),
                    (-edge, after),
                    (-after, before, edge),
                    (-before, -edge),
                )
            )
        clauses.extend(((flags[-1], edges[-1]), (-flags[-1], -edges[-1])))
    return Formula.padded(variable_count(n), clauses)


def solutions(n: int) -> tuple[int, ...]:
    """Generate the n! complete assignments independently of the circuit."""
    out: list[int] = []
    for perm in permutations(range(n)):
        bits = sum(1 << (i * n + j) for i, j in enumerate(perm))
        for edges, flags in lines(n):
            chosen = next(i for i, edge in enumerate(edges) if bits & (1 << (edge - 1)))
            bits |= sum(1 << (v - 1) for v in flags[chosen:])
        out.append(bits)
    return tuple(out)


def _others(p: Printer, edges: tuple[int, ...], flags: tuple[int, ...]) -> list[int]:
    """Check all pins except the chosen edge, sharing prefixes and suffixes."""
    left = [1]
    for x, t in zip(edges[:-1], flags, strict=True):
        left.append(p.fold("&", (left[-1], p.pin(-x), p.pin(-t))))
    right = [1]
    for x, t in zip(reversed(edges[1:]), reversed(flags), strict=True):
        right.append(p.fold("&", (right[-1], p.pin(-x), p.pin(t))))
    return [p.join("&", left[i], right[-1 - i]) for i in range(len(edges))]


def _first(p: Printer, candidates: list[int]) -> tuple[list[int], int]:
    """Select the first true entry and report whether there was one."""
    used = 0
    chosen: list[int] = []
    for c in candidates:
        chosen.append(p.join("&", c, p.invert(used)))
        used = p.join("|", used, c)
    return chosen, used


def _search(p: Printer, graph: Matrix, old: Matrix) -> tuple[Matrix, list[int], int]:
    """Grow a tree of alternating paths from the next unmatched row."""
    n, r = len(graph), len(old)
    parent = [[0] * n for _ in range(r + 1)]
    seen = [0] * n
    frontier = [0] * r + [1]
    for _ in range(r + 1):
        found: list[int] = []
        for j in range(n):
            fresh = p.invert(seen[j])
            choices, any_row = _first(
                p,
                [p.fold("&", (fresh, frontier[i], graph[i][j])) for i in range(r + 1)],
            )
            seen[j] = p.join("|", seen[j], any_row)
            found.append(any_row)
            for i, take in enumerate(choices):
                parent[i][j] = p.join("|", parent[i][j], take)
        frontier = [
            p.fold("|", (p.join("&", found[j], row[j]) for j in range(n)))
            for row in old
        ] + [0]
    free = [p.invert(p.fold("|", (row[j] for row in old))) for j in range(n)]
    end, ok = _first(p, [p.join("&", seen[j], free[j]) for j in range(n)])
    return parent, end, ok


def _flip(p: Printer, old: Matrix, parent: Matrix, end: list[int]) -> Matrix:
    """Trace selected parent links backwards and change the matching simultaneously."""
    n, r = len(end), len(old)
    add = [[0] * n for _ in range(r + 1)]
    active = end
    for _ in range(r + 1):
        step = [
            [p.join("&", a, b) for a, b in zip(row, active, strict=True)]
            for row in parent
        ]
        moved = [p.fold("|", row) for row in step]
        for i in range(r + 1):
            for j in range(n):
                add[i][j] = p.join("|", add[i][j], step[i][j])
        active = [
            p.fold("|", (p.join("&", old[i][j], moved[i]) for i in range(r)))
            for j in range(n)
        ]
    for i, row in enumerate(old):
        keep = p.invert(p.fold("|", add[i]))
        for j, edge in enumerate(row):
            add[i][j] = p.join("|", add[i][j], p.join("&", keep, edge))
    return add


def _distinct_firsts(p: Printer, graph: Matrix) -> int:
    """Test whether each row is the first neighbor of at least one column."""
    empty = [1] * len(graph)
    chosen: list[int] = []
    for row in graph:
        first = [p.join("&", e, empty[j]) for j, e in enumerate(row)]
        chosen.append(p.fold("|", first))
        empty = [p.join("&", empty[j], p.invert(e)) for j, e in enumerate(row)]
    return p.fold("&", chosen)


def compile_matching(n: int, *, shortcut: bool = False) -> tuple[Circuit, Work]:
    """Print a polynomial circuit for every pin, including every auxiliary flag."""
    if n < 1:
        raise ValueError("Expected a positive side length")
    p = Printer(variable_count(n))
    ok = [_others(p, edges, flags) for edges, flags in lines(n)]
    graph = [
        [p.fold("&", (p.pin(i * n + j + 1), ok[i][j], ok[n + j][i])) for j in range(n)]
        for i in range(n)
    ]
    matched: Matrix = []
    success = 1
    for _ in range(n):
        parent, end, found = _search(p, graph, matched)
        success = p.join("&", success, found)
        matched = _flip(p, matched, parent, end)
    if shortcut:
        # Keep the two accepting branches separate for trace measurements.
        p.factor = False
        success = p.join("|", _distinct_firsts(p, graph), success)
    return p.export(success), p.work


def projection(
    n: int, free_edges: Sequence[Edge], small: tuple[int, ...]
) -> tuple[int, ...]:
    """Embed k-by-k matching using only k² designated vertex-disjoint variable edges.

    All matrix indices here start at zero. Row and column dummies require all
    but one endpoint of each group. Only the designated edges join two groups.
    """
    k = len(small)
    if k < 1 or k * (2 * k - 1) > n or len(free_edges) != k * k:
        raise ValueError("Not enough distinct vertices for the projection")
    rows = {i for i, _ in free_edges}
    cols = {j for _, j in free_edges}
    if len(rows) != k * k or len(cols) != k * k or not rows | cols <= set(range(n)):
        raise ValueError("The selected edges must form a matching")
    left = sorted(set(range(n)) - rows)
    right = sorted(set(range(n)) - cols)
    pins = [1] * (n * n)
    for position, (a, b) in enumerate(free_edges):
        i, j = divmod(position, k)
        if small[i] & (1 << j):
            pins[a * n + b] = FREE
        for t in range(k - 1):
            pins[a * n + right[i * (k - 1) + t]] = FREE
            pins[left[j * (k - 1) + t] * n + b] = FREE
    offset = k * (k - 1)
    for a, b in zip(left[offset:], right[offset:], strict=True):
        pins[a * n + b] = FREE
    return tuple(pins) + (FREE,) * (variable_count(n) - n * n)
