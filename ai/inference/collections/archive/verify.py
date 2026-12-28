"""Check the lower bound for simple Collection questions through eight labels.

All matrices use integer entries. Rows are linear functionals of successive
gaps x[i+1] - x[i], with labels ordered by the interpolated center.
"""

from __future__ import annotations

from collections import defaultdict
from functools import cache, lru_cache
from itertools import (
    accumulate,
    combinations,
    combinations_with_replacement,
    pairwise,
    starmap,
)
from math import gcd, prod

type Row = tuple[int, ...]
type Matrix = tuple[Row, ...]
type Pair = tuple[Row, Row]


def _normalize(row: Row) -> Row:
    """Represent a line by its primitive vector with positive first nonzero entry."""
    d = gcd(*row)
    if not d:
        return row
    if next(x for x in row if x) < 0:
        d = -d
    return tuple(x // d for x in row)


def _pivot(row: Row) -> int:
    return next(i for i, x in enumerate(row) if x)


def _eliminate(row: Row, base: Row, j: int) -> Row:
    return _normalize(
        tuple(x * base[j] - y * row[j] for x, y in zip(row, base, strict=True))
    )


def _extend(basis: Matrix, extra: Matrix) -> Matrix | None:
    """Form a reduced echelon basis, discarding any row that rules out positive gaps."""
    rows = list(basis)
    for original in extra:
        v = _normalize(original)
        for row in rows:
            j = _pivot(row)
            if v[j]:
                v = _eliminate(v, row, j)
        if not any(v):
            continue
        if min(v) >= 0:
            return None
        j = _pivot(v)
        for i, row in enumerate(rows):
            if row[j]:
                rows[i] = _eliminate(row, v, j)
                if min(rows[i]) >= 0:
                    return None
        rows.append(v)
        rows.sort(key=_pivot)
    return tuple(rows)


def _spans(n: int, generators: list[Matrix]) -> list[dict[Matrix, int]]:
    """Enumerate spans by increasing generator index.

    If two prefixes span the same space, keeping the smaller last index
    permits every continuation of either prefix.
    """
    levels: list[dict[Matrix, int]] = [{} for _ in range(n - 1)]
    levels[0][()] = -1
    for rank, level in enumerate(levels[:-1]):
        for basis, last in level.items():
            for i in range(last + 1, len(generators)):
                larger = _extend(basis, generators[i])
                if larger and rank < len(larger) < n - 1:
                    child = levels[len(larger)]
                    child[larger] = min(i, child.get(larger, len(generators)))
    print("Candidate spans by rank", list(map(len, levels)), flush=True)
    return levels


def _mark(n: int, i: int, j: int) -> Row:
    """Twice a mark with the first label fixed at the origin."""
    return tuple(int(t < i) + int(t < j) for t in range(n - 1))


def _sub(a: Row, b: Row) -> Row:
    return tuple(x - y for x, y in zip(a, b, strict=True))


def _dot(a: Row, b: Row) -> int:
    return sum(x * y for x, y in zip(a, b, strict=True))


@cache
def _expansions(width: int, size: int) -> tuple[tuple[tuple[int, int, int], ...], ...]:
    """Laplace expansion terms for all minors of the first size rows."""
    index = {s: i for i, s in enumerate(combinations(range(width), size - 1))}
    return tuple(
        tuple(
            (col, index[s[:j] + s[j + 1 :]], (-1) ** (size + j + 1))
            for j, col in enumerate(s)
        )
        for s in combinations(range(width), size)
    )


@lru_cache(maxsize=2048)
def _minors(rows: Matrix) -> Row:
    """Return maximal minors in lexicographic order of the selected columns."""
    if not rows:
        return (1,)
    previous = _minors(rows[:-1])
    row = rows[-1]
    return tuple(
        sum(sign * row[col] * previous[idx] for col, idx, sign in terms)
        for terms in _expansions(len(row), len(rows))
    )


def _cofactor(rows: Matrix) -> Row:
    return tuple((-1) ** j * x for j, x in enumerate(reversed(_minors(rows))))


def _coordinates(rows: Matrix) -> Row:
    return tuple(accumulate(_cofactor(rows), initial=0))


def _midpoint(x: Row, t: Row) -> int:
    i, j, k = t
    return x[i] + x[k] - 2 * x[j]


def _switches(z: Row, basis: tuple[Pair, ...], counts: list[int]) -> None:
    """Test all switches on a prefix while later rows remain at the center."""
    n = len(z)
    triples = list(combinations(range(n), 3))
    participants = [
        _mark(n, i, j) for i, j in combinations_with_replacement(range(n), 2)
    ]
    rows = tuple(starmap(_sub, basis))
    end = _coordinates(rows)[-1]
    if end == 0:
        return

    def possible(choice: Matrix) -> bool:
        x = _coordinates(choice)
        if x[-1] * end <= 0:
            return False
        if any((b - a) * end < 0 for a, b in pairwise(x)):
            return False
        return all(_midpoint(x, t) * _midpoint(z, t) * end >= 0 for t in triples)

    def visit(selections: list[Matrix], i: int) -> None:
        counts[i] += 1
        if i == n - 2:
            raise ValueError("Unresolved active family", z, selections)
        p, q = basis[i]
        options = {
            _sub(judge, alt)
            for judge in (p, q)
            for alt in participants
            if alt not in {p, q}
        }
        for b in options:
            alternatives = (_sub(rows[i], b), _sub(rows[i], tuple(-x for x in b)))
            children = [
                (*s[:i], v, *s[i + 1 :]) for s in selections for v in alternatives
            ]
            if all(possible(s) for s in children):
                visit(children, i + 1)

    visit([rows], 0)


def _active(n: int) -> None:
    """Without a closed subsystem all center equations compare disjoint pairs."""
    pairs = [
        (_mark(n, i, h), _mark(n, j, k)) for i, j, k, h in combinations(range(n), 4)
    ]
    generators: list[Matrix] = [(_sub(*p),) for p in pairs]
    for basis in _spans(n, generators)[-1]:
        z = _normalize(_coordinates(basis))
        if all(_midpoint(z, t) for t in combinations(range(n), 3)):
            gaps = tuple(y - x for x, y in pairwise(z))
            relations = [p for p in pairs if _dot(gaps, _sub(*p)) == 0]
            counts = [0] * (n - 1)
            for rows in combinations(relations, n - 2):
                _switches(z, rows, counts)
            print("Midpoint-free center", z, "prefixes", counts, flush=True)


def _principal(rows: Matrix, indices: Row) -> bool:
    """Check for a nonzero determinant matching the diagonal product in sign."""
    matrix = tuple(tuple(rows[j][k] for k in indices) for j in indices)
    return _minors(matrix)[0] * prod(rows[j][j] for j in indices) > 0


def _coherent(
    choices: Matrix, options: list[Matrix], masks: list[Matrix], counts: list[int]
) -> None:
    """Check the new principal minors each time a row is added."""
    i = len(choices)
    counts[i] += 1
    if i == len(options):
        raise ValueError("Unresolved closed subsystem", choices)
    for row in options[i]:
        # Check the 2 by 2 minors first.
        if any(
            (row[i] * old[j] - old[i] * row[j]) * (row[i] * old[j]) <= 0
            for j, old in enumerate(choices)
        ):
            continue
        next_rows = (*choices, row)
        if all(_principal(next_rows, s) for s in masks[i]):
            _coherent(next_rows, options, masks, counts)


def _selections(rank: int, questions: list[Pair], counts: list[int]) -> None:
    """Group questions by their first factor u, then test each possible basis U."""
    by_u: dict[Row, set[Row]] = defaultdict(set)
    for u, v in questions:
        by_u[_normalize(u)].add(_normalize(v))
    us = sorted(by_u, key=lambda u: len(by_u[u]))
    vs = sorted({v for values in by_u.values() for v in values})
    indices = {u: [vs.index(v) for v in by_u[u]] for u in us}
    masks: list[Matrix] = [
        tuple((*s, i) for k in range(2, i + 1) for s in combinations(range(i), k))
        for i in range(rank)
    ]

    @cache
    def values(h: Row) -> Row:
        return tuple(_dot(v, h) for v in vs)

    @cache
    def dual(rows: Matrix) -> Pair:
        h = _normalize(_cofactor(rows))
        return h, values(h)

    for rows in combinations(us, rank):
        h, first = dual(rows[1:])
        if not _dot(rows[0], h):
            continue
        # Cofactors give the columns of the inverse of U up to nonzero scaling.
        duals = [first] + [dual(rows[:i] + rows[i + 1 :])[1] for i in range(1, rank)]
        options = []
        for i, u in enumerate(rows):
            candidates = tuple(
                tuple(c[j] for c in duals) for j in indices[u] if duals[i][j]
            )
            if not candidates:
                break
            options.append(candidates)
        else:
            _coherent((), options, masks, counts)

    dual.cache_clear()
    values.cache_clear()


def _questions(
    basis: Matrix, generators: list[Matrix], factors: list[tuple[Pair, ...]]
) -> list[Pair]:
    columns = [_pivot(v) for v in basis]

    def project(v: Row) -> Row:
        return tuple(v[i] for i in columns)

    return [
        (project(u), project(v))
        for rows, questions in zip(generators, factors, strict=True)
        if _extend(basis, rows) == basis
        for u, v in questions
    ]


def _inactive(n: int) -> None:
    """Search for a nonempty closed subsystem of each possible rank."""
    generators: list[Matrix] = []
    factors: list[tuple[Pair, ...]] = []
    for size in (5, 6):
        for indices in combinations(range(n), size):
            triple = tuple(_mark(n, indices[i], indices[-1 - i]) for i in range(3))
            a, b, c = triple
            generators.append((_sub(a, b), _sub(a, c)))
            choices = []
            for i, p in enumerate(triple):
                q, r = triple[(i + 1) % 3], triple[(i + 2) % 3]
                choices.append((_sub(q, r), _sub(_sub(p, q), _sub(r, p))))
            factors.append(tuple(choices))
    for rank, level in enumerate(_spans(n, generators)):
        if rank < 2:
            continue
        counts = [0] * (rank + 1)
        for basis in level:
            _selections(rank, _questions(basis, generators, factors), counts)
        print("Closed subsystem rank", rank, "prefixes", counts, flush=True)


if __name__ == "__main__":
    for size in range(3, 9):
        print("Labels", size, flush=True)
        _active(size)
        _inactive(size)
