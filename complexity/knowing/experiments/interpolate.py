"""Test the path interpolation reduction on every row of three one-bit relations.

One bit in a Python integer is one possible choice of *all* relation
tables. Skip vertices of the cube at which no choice of tables can pass.
"""

from __future__ import annotations

from itertools import product
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Iterator

type Label = tuple[int, int]
type Vertex = tuple[int, Label]
type Entry = tuple[int, int, int, int]
BITS = (0, 1)
WRITTEN = (1, 2)
BOTH = 3


def _entries(r: int) -> Iterator[Entry]:
    for step in range(r):
        for x, z, y in product(
            BITS if step else (0,), BITS, BITS if step + 1 < r else (0,)
        ):
            yield step, x, z, y


def _tests(r: int) -> tuple[dict[Entry, int], int]:
    keys = list(_entries(r))
    ones = (1 << (1 << len(keys))) - 1
    return {
        key: ones // ((1 << (1 << k)) + 1) << (1 << k) for k, key in enumerate(keys)
    }, ones


def _vertex(v: int, r: int, tables: dict[Entry, int], ones: int) -> Vertex | None:
    """Read the pair statuses directly, with no record of how they arose."""
    count = 2 * r - 1
    slots = [v >> (2 * k) & BOTH for k in range(count)]
    if all(p == BOTH for p in slots):
        return ones, (r, 0)
    if v >> (2 * count):
        return None
    for step in range(r):
        left, right = step > 0, step + 1 < r
        k = 2 * step
        if any(p != BOTH for p in slots[: k - int(left)]) or any(
            slots[k + 1 + int(right) :]
        ):
            continue
        old = slots[k - 1] if left else 1
        scratch = slots[k]
        new = slots[k + 1] if right else 1
        if old in WRITTEN and BOTH not in {scratch, new}:
            if not scratch or not new:
                return ones, (step, old - 1)
            return tables[(step, old - 1, scratch - 1, new - 1)], (step + 1, new - 1)
        if old and scratch and new in WRITTEN:
            return ones, (step + 1, new - 1)
    return None


def _assignments(r: int, tables: dict[Entry, int], ones: int) -> int:
    """Independently try each assignment to states and private bits."""
    possible = 0
    for v in product(BITS, repeat=2 * r - 1):
        run = (0, *v, 0)
        active = ones
        for i in range(r):
            active &= tables[(i, run[2 * i], run[2 * i + 1], run[2 * i + 2])]
        possible |= active
    return possible


def _vertices(
    r: int, tables: dict[Entry, int], ones: int
) -> tuple[int, dict[int, Vertex]]:
    n = (1 << (2 * (2 * r - 1)).bit_length()) - 1
    top = (1 << n) - 1
    vertices = {
        v: item
        for v in range(top + 1)
        if (item := _vertex(v, r, tables, ones)) is not None
    }
    return top, vertices


def _bad_interpolants(interp: tuple[int, ...], tables: dict[Entry, int]) -> int:
    bad = 0
    for (i, x, _, y), allowed in tables.items():
        if (interp[i] >> x & 1) and not (interp[i + 1] >> y & 1):
            bad |= allowed
    return bad


def _closed(interp: tuple[int, ...], vertices: dict[int, Vertex], ones: int) -> int:
    """Check the cut on every arrow, including steps that do not lie on a complete path."""
    closed = ones
    for v, (mask, (i, y)) in vertices.items():
        if interp[i] >> y & 1:
            continue
        for u in _predecessors(v, vertices):
            enabled, (j, x) = vertices[u]
            if interp[j] >> x & 1:
                closed &= ~(enabled & mask)
    return closed


def _predecessors(v: int, vertices: dict[int, Vertex]) -> Iterator[int]:
    for i in range(v.bit_length()):
        if (v >> i) & 1 and (v ^ 1 << i) in vertices:
            yield v ^ 1 << i


def verify(r: int) -> tuple[int, int, int]:
    """Compare paths, state values and closure for all choices of interpolants."""
    if r not in {1, 2, 3}:
        raise ValueError("The exhaustive test has at most three steps")
    tables, ones = _tests(r)
    top, vertices = _vertices(r, tables, ones)
    reachable = {0: ones}
    for v, (mask, _) in vertices.items():
        if v:
            reach = 0
            for u in _predecessors(v, vertices):
                reach |= reachable[u]
            reachable[v] = reach & mask
    possible = _assignments(r, tables, ones)
    if possible != reachable[top]:
        raise ArithmeticError(f"Spurious or missing path with {r} steps")
    covered = proofs = 0
    for choices in product(range(4), repeat=r - 1):
        interp = (1, *choices, 0)
        valid = ones ^ _bad_interpolants(interp, tables)
        if valid != _closed(interp, vertices, ones):
            raise ArithmeticError(f"Cut mismatch with interpolants {choices}")
        covered |= valid
        proofs += valid.bit_count()
    if covered != ones ^ possible:
        raise ArithmeticError("Reachability and interpolation disagree")
    return ones.bit_count(), covered.bit_count(), proofs
