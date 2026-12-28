"""Exact lower bound for four individuals when all participants are pairs."""

from __future__ import annotations

from collections import Counter
from itertools import combinations, permutations, product
from typing import TYPE_CHECKING

from ai.inference.collections.decisions import coefficients, individual

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.inference.collections.decisions import Question, Row

EDGES = tuple(combinations(range(4), 2))
RELABELINGS = tuple(permutations(range(4)))


def canonical(row: Row) -> Row:
    """Identify sign reversals of a test."""
    return max(row, tuple(-v for v in row))


def tests() -> dict[Row, Question]:
    """Record the distinct comparisons of three pair marks."""
    return {
        canonical(coefficients(4, (p, q, r))): (p, q, r)
        for p, q, r in permutations(EDGES, 3)
    }


def representatives(forms: dict[Row, Question]) -> Iterator[tuple[int, ...]]:
    """Take triples of tests up to relabeling the individuals."""
    index = {r: i for i, r in enumerate(forms)}
    maps: list[tuple[int, ...]] = []
    for p in RELABELINGS:
        cols = [EDGES.index(tuple(sorted((p[i], p[j])))) for i, j in EDGES]
        maps.append(tuple(index[canonical(tuple(r[i] for i in cols))] for r in forms))
    for triple in combinations(range(len(forms)), 3):
        if all(triple <= tuple(sorted(m[i] for i in triple)) for m in maps):
            yield triple


def psd(entries: Row) -> bool:
    """Check all principal minors with diagonal a,b,c and upper entries d,e,f."""
    a, b, c, d, e, f = entries
    return (
        min(a, b, c) >= 0
        and min(a * b - d * d, a * c - e * e, b * c - f * f) >= 0
        and a * b * c + 2 * d * e * f >= a * f * f + b * e * e + c * d * d
    )


def drawings() -> set[Row]:
    """Generate two finite sets of realizable squared distances."""
    samples: set[Row] = set()
    for x, y, z, r, s, t in product(range(1, 7), repeat=6):
        if psd((2 * x, 2 * y, 2 * z, x + y - r, x + z - s, y + z - t)):
            samples.add((x, y, z, r, s, t))
    grid = set(product(range(-3, 4), repeat=2)) - {(0, 0)}
    planar: set[Row] = set()
    for triple in combinations(grid, 3):
        points = ((0, 0), *triple)
        planar.add(
            tuple(
                (points[i][0] - points[j][0]) ** 2 + (points[i][1] - points[j][1]) ** 2
                for i, j in EDGES
            )
        )
    for p in RELABELINGS:
        cols = [EDGES.index(tuple(sorted((p[i], p[j])))) for i, j in EDGES]
        samples.update(tuple(r[i] for i in cols) for r in planar)
    return samples


def masks(form: Row, samples: list[Row]) -> tuple[int, ...]:
    """Use bit sets to intersect answer classes. Index by signs 0, 1, -1."""
    size = (len(samples) + 7) // 8
    storage = [bytearray(size) for _ in range(3)]
    a, b, c, d, e, f = form
    for j, (x, y, z, r, s, t) in enumerate(samples):
        value = a * x + b * y + c * z + d * r + e * s + f * t
        storage[(value > 0) - (value < 0)][j // 8] |= 1 << (j % 8)
    return tuple(int.from_bytes(v, "little") for v in storage)


def nonnegative(row: Row) -> bool:
    """Test a combination of squared lengths on all scalar positions."""
    x, y, z, r, s, t = row
    return psd((x + r + s, y + r + t, z + s + t, -r, -s, -t))


def impossible(questions: tuple[Row, ...], signs: Row) -> str:
    """Search for a nonnegative form contradicting strictness or distinctness."""
    choices = [(-s, 0) if s else (-1, 0, 1) for s in signs]
    for m in product(*choices):
        row = tuple(
            sum(a * b for a, b in zip(col, m, strict=True))
            for col in zip(*questions, strict=True)
        )
        if not nonnegative(row):
            continue
        if any(s and a for s, a in zip(signs, m, strict=True)):
            return "strict"
        for edge in range(6):
            smaller = tuple(20 * v - int(i == edge) for i, v in enumerate(row))
            if nonnegative(smaller):
                return "collision"
    raise ValueError("No obstruction found", questions, signs)


def main() -> None:
    """Verify that no three answers determine the individual sheet."""
    forms = tests()
    rows = list(forms)
    samples = sorted(drawings())
    given = [masks(form, samples) for form in rows]
    targets = [masks(coefficients(4, q), samples) for q in individual(4)]
    counts: Counter[str] = Counter()
    classes = list(representatives(forms))
    print(len(rows), "questions,", len(classes), "representative triples")
    for i, j, k in classes:
        for u, v, w in product((-1, 0, 1), repeat=3):
            mask = given[i][u] & given[j][v] & given[k][w]
            if any(sum(bool(mask & group) for group in t) >= 2 for t in targets):
                counts["two answers"] += 1
            else:
                counts[impossible((rows[i], rows[j], rows[k]), (u, v, w))] += 1
    print(dict(counts))


if __name__ == "__main__":
    main()
