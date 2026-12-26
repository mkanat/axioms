"""Small exhaustive tests for Linear Advice from Membership Comparability."""

from __future__ import annotations

from itertools import combinations, product
from math import comb

from .check import equal, require

type Rule = tuple[int, int]
type Table = frozenset[Rule]


def _subsets(s: int) -> tuple[int, ...]:
    return tuple(t for t in range(s + 1) if not t & ~s)


def _scopes(n: int, h: int) -> tuple[int, ...]:
    return tuple(sum(1 << j for j in p) for p in combinations(range(n), h))


def grow(n: int, table: Table) -> set[int]:
    """Maintain only colorings that avoid named exclusions so far."""
    words = {0}
    for j in range(n):
        m = 1 << j
        relevant = [(u, b) for u, b in table if m <= u < 2 * m]
        words = {
            c for t in words for c in (t, t + m) if all(c & u != b for u, b in relevant)
        }
    return words


def check_triples() -> None:
    """All single forbidden words on every triple of four positions."""
    triples = _scopes(4, 3)
    maximum = 0
    labelings = 0
    total = 0
    for words in product(*(_subsets(u) for u in triples)):
        rules = frozenset(zip(triples, words, strict=True))
        candidates = grow(4, rules)
        equal(
            candidates,
            {c for c in range(16) if all(c & u != b for u, b in rules)},
            rules,
        )
        maximum = max(maximum, len(candidates))
        labelings += len(candidates)
        total += 1
    equal(maximum, sum(comb(4, i) for i in range(3)))
    equal(labelings, 16 * 7**4)
    print(
        f"{total:,} ternary tables, {labelings:,} compatible labelings, maximum {maximum}"
    )


def project(words: set[int], site: int, query: int, *, bit: bool) -> set[int]:
    """All pair words extending with the label on one advised position."""
    return {c & query for c in words if bool(c & site) == bit}


def check_omissions() -> None:
    """Every nonempty proper exclusion table for each pair of three sites."""
    pairs = _scopes(3, 2)
    options = [
        tuple(
            tuple((u, v) for i, v in enumerate(_subsets(u)) if m & (1 << i))
            for m in range(1, 15)
        )
        for u in pairs
    ]
    total = omissions = strict = 0
    for rows in product(*options):
        rules = frozenset(b for row in rows for b in row)
        words = grow(3, rules)
        total += 1
        for row in rows:
            if len(row) == 1:
                continue
            for drop in row:
                fewer = rules.difference((drop,))
                more = grow(3, fewer)
                for pair in pairs:
                    for bit in (True, False):
                        site = 7 ^ pair
                        a = project(words, site, pair, bit=bit)
                        b = project(more, site, pair, bit=bit)
                        require(a <= b, rules, drop, pair, bit)
                        strict += a < b
                        omissions += 1
    print(
        f"{total:,} pair tables, {omissions:,} comparisons after deletions, "
        f"{strict:,} strict increases"
    )


def _eligible(
    marks: set[tuple[int, Rule]], matrix: tuple[int, ...], pattern: int, p: Rule
) -> bool:
    return all(
        (m, p) in marks if pattern & (1 << i) else not m & (1 << p[0])
        for i, m in enumerate(matrix)
    )


def check_erasure() -> None:
    """All mark rules on 2 rows, 2 words per row and 3 columns."""
    pairs = tuple((j, b) for j in range(2) for b in range(2))
    allowed = [(m, p) for m in range(4) for p in pairs if m & (1 << p[0])]
    matrices = tuple(product(range(4), repeat=3))
    patterns = range(8)
    tested = encoded = 0
    for code in range(1 << len(allowed)):
        marks = {v for i, v in enumerate(allowed) if code & (1 << i)}

        for pattern in patterns:
            images: set[tuple[tuple[int, ...], int]] = set()
            for matrix in matrices:
                tested += 1
                if any(_eligible(marks, matrix, pattern, p) for p in pairs):
                    continue
                for j, b in pairs:
                    if not all((m, (j, b)) in marks for m in matrix):
                        continue
                    new = tuple(
                        m if pattern & (1 << i) else m & ~(1 << j)
                        for i, m in enumerate(matrix)
                    )
                    equal(
                        {p[0] for p in pairs if _eligible(marks, new, pattern, p)},
                        {j},
                        matrix,
                        pattern,
                    )
                    equal(tuple(m | (1 << j) for m in new), matrix)
                    require((new, b) not in images, new, b)
                    images.add((new, b))
                    encoded += 1
    print(
        f"{tested:,} mark-rule, matrix and pattern combinations, "
        f"{encoded:,} erased rows recovered"
    )


if __name__ == "__main__":
    check_triples()
    check_omissions()
    check_erasure()
