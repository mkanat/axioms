"""Exponential independent tests of the single-output circuit constructions."""

from __future__ import annotations

from itertools import product
from typing import TYPE_CHECKING

from . import saving
from .books import Formula

if TYPE_CHECKING:
    from collections.abc import Iterator


def _dnf(n: int, table: int) -> saving.Program:
    t = saving.Build(n)
    negative = [t.neg(x) for x in t.x]
    out = t.fold(
        "|",
        (
            t.fold("&", [v if x >> i & 1 else negative[i] for i, v in enumerate(t.x)])
            for x in range(1 << n)
            if table >> x & 1
        ),
    )
    return t.finish(out)


def _good(n: int, table: int) -> int:
    odd = sum(1 << x for x in range(1 << n) if x.bit_count() % 2)
    return table ^ odd


def _cuts(n: int, good: int) -> Iterator[int]:
    top = (1 << n) - 1
    edges = [
        (x, x | 1 << i) for x in range(1 << n) for i in range(n) if not (x >> i & 1)
    ]
    reached = good & 1
    for x, y in edges:
        if (reached >> x) & (good >> y) & 1:
            reached |= 1 << y
    valid = False
    for d in range(1 << (1 << n)):
        if d & ~good or (good & 1 and not d & 1) or d >> top:
            continue
        if all(not (d >> x) & ((good & ~d) >> y) & 1 for x, y in edges):
            valid = True
            yield d
    if valid == bool(reached >> top):
        raise ArithmeticError(f"Path and cut disagree on {good}")


def paths() -> int:
    """Try every cut up to irrelevant values on bad points for one and three inputs."""
    count = 0
    for n in range(1, 4):
        for table in range(1 << (1 << n)):
            f = _dnf(n, table)
            base = saving.compile_at(f)
            if base.table() != table or base.negations != (n + 1).bit_length() - 1:
                raise ArithmeticError(f"Invalid baseline for {n}, {table}")
            if n & (n + 1):
                continue
            for d in _cuts(n, _good(n, table)):
                smaller = saving.from_cut(f, _dnf(n, d))
                if smaller.negations >= n.bit_length() or smaller.table() != table:
                    raise ArithmeticError(
                        f"Invalid cut conversion for {n}, {table}, {d}"
                    )
                word = [smaller.counter(x) for x in range(1 << n)]
                if any(
                    word[x] > word[x | 1 << i] for i in range(n) for x in range(1 << n)
                ):
                    raise ArithmeticError(
                        f"Decreasing transcript for {n}, {table}, {d}"
                    )
                count += 1
    return count


def _formula(n: int, table: int) -> Formula:
    """Exclude precisely the assignments missing from the desired table."""
    return Formula.padded(
        n,
        (
            tuple(-i if (x >> (i - 1)) & 1 else i for i in range(1, n + 1))
            for x in range(1 << n)
            if not table >> x & 1
        ),
    )


def _points(a: Formula, size: int, *, upper: bool) -> int:
    mask = 0
    for v in a.solutions():
        point = sum(1 << (2 * i + ((v >> i) & 1)) for i in range(a.n))
        if upper:
            point = ((1 << size) - 1) ^ (point << (2 * a.n))
        mask |= 1 << point
    return mask


def _pair(a: Formula, b: Formula, ordinary: int) -> None:
    n = a.n
    raw = saving.task(a, b)
    size = raw.n
    left = _points(a, size, upper=False)
    right = _points(b, size, upper=True)
    table = ordinary ^ left ^ right
    base = saving.compile_at(raw)
    if (
        raw.table() != table
        or base.table() != table
        or base.negations != size.bit_length()
    ):
        raise ArithmeticError(f"Invalid task circuit for {a},{b}")
    if saving.choose(n, base) != 0:
        raise ArithmeticError("An over-budget program was read")
    for layer, wrong, bit in ((n, left, 1), (size - n, right, 0)):
        candidate = saving.compile_at(raw, layer)
        if candidate.table() != table ^ wrong or candidate.negations >= base.negations:
            raise ArithmeticError(f"Invalid candidate for {a},{b},{layer}")
        if saving.choose(n, candidate) != bit:
            raise ArithmeticError("Transcript did not recover the intended branch")


def _search(f: Formula, *, default: bool) -> None:
    def mock(a: Formula, b: Formula) -> saving.Program | None:
        # Use the exponential oracle only to satisfy the compiler promise.
        if a.solutions() and b.solutions():
            return (
                saving.Program((1 << (4 * a.n).bit_length()) - 1, (), 1)
                if default
                else None
            )
        raw = saving.task(a, b)
        return saving.compile_at(raw, a.n if not a.solutions() else raw.n - a.n)

    result = saving.search(f, mock)
    if (result is None) != (not f.solutions()) or (
        result is not None and not f.satisfies(result)
    ):
        raise ArithmeticError(f"Bad answer on {f} with default {default}")


def pairs(*, slow: bool) -> tuple[int, int]:
    """Cover all four witness cases and both possible off-promise behaviors."""
    trials = searches = 0
    for n in (1, 2):
        size = (1 << (4 * n).bit_length()) - 1
        ordinary = sum(
            1 << x
            for x in range(1 << size)
            if (x.bit_count() % 2 == 0) != (x.bit_count() in {n, size - n})
        )
        sample = range(1 << (1 << n)) if slow else (0, 1, 2, (1 << (1 << n)) - 1)
        fs = [_formula(n, m) for m in sample]
        for a, b in product(fs, repeat=2):
            _pair(a, b, ordinary)
            trials += 1
        for a in fs:
            for fallback in (True, False):
                _search(a, default=fallback)
                searches += 1
    return trials, searches
