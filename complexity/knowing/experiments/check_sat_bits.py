"""Check one-bit-per-triple compression with independently solved boards.

The board checks use CaDiCaL. The local block codec needs only the standard
library and small block sizes, independent of the number of blocks.
"""

from __future__ import annotations

from collections import Counter
from functools import cache
from itertools import combinations, count, product
from math import comb, gcd
from random import Random
from typing import TYPE_CHECKING

from .against_sat import solve
from .books import Formula
from .check import equal, require

if TYPE_CHECKING:
    from collections.abc import Iterator

type Support = tuple[int, ...]
type Query = Formula | None
type Questions = tuple[tuple[Query, ...], ...]

CHOICES = 6
D = 2
SUPPORTS = tuple(combinations(range(1, D * D + 1), 3))
ROWS = range(2 ** len(SUPPORTS))
YES = Formula.padded(2, [(1, -2), (-1,), (-2,)])
NO = Formula.padded(2, [(1, 2), (1, -2), (-1, 2), (-1, -2)])


def board(questions: Questions, marks: int) -> Formula:
    """Build the chain, guard, link and table clauses. None means invalid."""
    d = len(questions[0])
    require(len(questions) == CHOICES and all(len(row) == d for row in questions))
    size = max((q.n for row in questions for q in row if q), default=0)
    pool = count(d * d + 1)
    paths = [[next(pool) for _ in range(d + 1)] for _ in questions]
    selectors = [[next(pool) for _ in row] for row in questions]
    clauses: list[Support] = []
    for row, chain, group in zip(questions, paths, selectors, strict=True):
        clauses.extend([(chain[0],), (-chain[-1],)])
        for i, (q, s) in enumerate(zip(row, group, strict=True)):
            clauses.append((-chain[i], chain[i + 1], s))
            wires = [(next(pool), next(pool)) for _ in range(size + 1)]
            clauses.extend((-s, -a, -b) for a, b in wires)
            if q is None:
                clauses.append((-s,))
            else:
                clauses.extend(
                    tuple(wires[abs(x) - 1][int(x > 0)] for x in c) for c in q.clauses
                )
    for j in range(3):
        for a, b in product(range(d), repeat=2):
            clauses.append(
                (-selectors[2 * j][a], -selectors[2 * j + 1][b], 1 + a * d + b)
            )
    for bit, (x, y, z) in enumerate(combinations(range(1, d * d + 1), 3)):
        if marks >> bit & 1:
            clauses.append((-x, -y, -z))
    n = next(pool) - 1
    equal(n, d * d + 6 * (d + 1) + 6 * d + 12 * d * (size + 1))
    return Formula.padded(n, clauses)


def sat(q: Query) -> bool:
    """Decide a source question by exhaustive assignment search."""
    return q is not None and any(q.satisfies(a) for a in range(1 << q.n))


def expected(questions: Questions, marks: int) -> bool:
    """Quantify over choices independently of the auxiliary variables."""
    d = len(questions[0])
    choices = [[i for i, q in enumerate(row) if sat(q)] for row in questions]
    forbidden = [
        set(t)
        for i, t in enumerate(combinations(range(1, d * d + 1), 3))
        if marks >> i & 1
    ]
    for digits in product(*choices):
        cells = {1 + digits[j] * d + digits[j + 1] for j in (0, 2, 4)}
        if not any(s <= cells for s in forbidden):
            return True
    return False


def check_boards() -> None:
    """Check every two-digit choice and table, then probe arbitrary batches."""
    patterns: list[tuple[bool, ...]] = []
    count_sat = 0
    for digits in product(range(D), repeat=CHOICES):
        questions = tuple(
            tuple(YES if i == j else NO for i in range(D)) for j in digits
        )
        outcomes = []
        for marks in ROWS:
            f = board(questions, marks)
            got = solve(f, f.free)
            equal(got, expected(questions, marks), digits, marks)
            outcomes.append(got)
            count_sat += 1
        patterns.append(tuple(outcomes))
    columns = set(zip(*patterns, strict=True))
    equal(len(columns), len(ROWS))
    equal(len(set(patterns)), len(SUPPORTS) + 1)
    for rows in ([(NO, NO)] * CHOICES, [(None, NO)] * CHOICES):
        for marks in ROWS:
            f = board(tuple(rows), marks)
            require(not solve(f, f.free))
            count_sat += 1
    rng = Random(0x3023)  # ruff: ignore[suspicious-non-cryptographic-random-usage] - repeatable test data
    cases = (None, YES, NO, Formula(0, ()), Formula.padded(1, [(-1,), (1,)]))
    for d in (2, 3, 4):
        for _ in range(50):
            questions = tuple(
                tuple(rng.choice(cases) for _ in range(d)) for _ in range(CHOICES)
            )
            marks = rng.getrandbits(comb(d * d, 3))
            f = board(questions, marks)
            equal(solve(f, f.free), expected(questions, marks), d, marks)
            count_sat += 1
    print(f"{count_sat} CaDiCaL checks, {len(columns)} distinct answer columns")


def modulus(n: int, s: int) -> int:
    """Return the first available bin size. Composite moduli are allowed."""
    q = max(1, (n + s - 1) // s)
    while any(gcd(q, i) > 1 for i in range(1, s)):
        q += 1
    return q


def blocks(k: int, s: int, q: int) -> Iterator[Support]:
    """One point per bin, indexed by the evaluation of a polynomial."""
    for c in product(range(q), repeat=k):
        yield tuple(
            i * q + 1 + sum(a * i**j for j, a in enumerate(c)) % q for i in range(s)
        )


def signs(support: Support) -> Iterator[Support]:
    """Generate all sign choices on a fixed set of variables."""
    for p in product((-1, 1), repeat=len(support)):
        yield tuple(a * b for a, b in zip(support, p, strict=True))


def local(k: int, s: int) -> Iterator[Support]:
    """Enumerate the possible clauses on a block."""
    for t in combinations(range(1, s + 1), k):
        yield from signs(t)


def violations(c: Support, s: int) -> int:
    """Pack the inputs falsifying a clause into a bit mask."""
    return sum(
        1 << a
        for a in range(1 << s)
        if all(bool(a >> (abs(i) - 1) & 1) != (i > 0) for i in c)
    )


@cache
def dictionary(
    k: int, s: int
) -> tuple[dict[int, int], tuple[tuple[Support, ...], ...]]:
    """Generate distinct functions by closing under addition of one clause."""
    formulas: dict[int, tuple[Support, ...]] = {0: ()}
    for c in local(k, s):
        mask = violations(c, s)
        for key, f in tuple(formulas.items()):
            formulas.setdefault(key | mask, (*f, c))
    keys = sorted(formulas)
    return {x: i for i, x in enumerate(keys)}, tuple(formulas[x] for x in keys)


def noncrossing(n: int, k: int, q: int) -> Iterator[Support]:
    """Yield every clause stored outside the block codes."""
    for j in range(k + 1):
        for t in combinations(range(1, n + 1), j):
            if len({(i - 1) // q for i in t}) < k:
                yield from signs(t)


def normalize(clauses: tuple[Support, ...]) -> set[Support]:
    """Deduplicate literals and remove tautologies."""
    return {
        tuple(sorted(set(c), key=abs)) for c in clauses if all(-i not in c for i in c)
    }


def place(c: Support, b: Support) -> Support:
    """Substitute a block's global variable names."""
    return tuple(b[abs(i) - 1] * (1 if i > 0 else -1) for i in c)


def encode(clauses: tuple[Support, ...], n: int, k: int, s: int) -> str:
    """Store the unary header, explicit exceptions and fixed-width block ranks."""
    q = modulus(n, s)
    rows = normalize(clauses)
    ranks, _ = dictionary(k, s)
    bits = (len(ranks) - 1).bit_length()
    symbols = [
        "1" * n + "0",
        *("1" if c in rows else "0" for c in noncrossing(n, k, q)),
    ]
    masks = [(c, violations(c, s)) for c in local(k, s)]
    for b in blocks(k, s, q):
        mask = 0
        for c, violation in masks:
            if place(c, b) in rows:
                mask |= violation
        symbols.append(f"{ranks[mask]:0{bits}b}")
    return "".join(symbols)


def decode(word: str, k: int, s: int) -> tuple[int, tuple[Support, ...]]:
    """Decode at a fixed block size and replace dummy variables by false."""
    n = word.index("0")
    q = modulus(n, s)
    index = n + 1
    rows = []
    for c in noncrossing(n, k, q):
        if word[index] == "1":
            rows.append(c)
        index += 1
    _, representatives = dictionary(k, s)
    bits = (len(representatives) - 1).bit_length()
    for b in blocks(k, s, q):
        rank = int(word[index : index + bits], 2)
        index += bits
        for c in representatives[rank]:
            clause = place(c, b)
            if not any(i < -n for i in clause):
                rows.append(tuple(i for i in clause if i <= n))
    equal(len(word), index)
    return n, tuple(rows)


def truth_table(n: int, clauses: tuple[Support, ...]) -> int:
    """Compute the mask of inputs excluded by at least one clause."""
    result = 0
    for c in clauses:
        result |= violations(c, n)
    return result


def check_codec() -> None:
    """Check unique coverage and exact agreement of truth tables."""
    block_count = 0
    for k, s, q in ((2, 5, 7), (3, 4, 5), (3, 4, 25), (4, 6, 7)):
        hits = Counter(t for b in blocks(k, s, q) for t in combinations(b, k))
        require(all(v == 1 for v in hits.values()))
        require(all(len({(i - 1) // q for i in t}) == k for t in hits))
        equal(len(hits), comb(s, k) * q**k)
        block_count += q**k
    print(f"{block_count} blocks, including a composite modulus")
    ranks, codes = dictionary(3, 4)
    for i, formula in enumerate(codes):
        equal(ranks[truth_table(4, formula)], i)
    print(f"{len(codes)} distinct exact-width 3-CNF functions on four variables")
    rng = Random(311245)  # ruff: ignore[suspicious-non-cryptographic-random-usage] - repeatable test data
    comparisons = 0
    for k, s in ((2, 4), (3, 3), (3, 4)):
        for n in (0, 2, 4, 5, 7, 9):
            population = tuple(local(k, n))
            examples = [(), population, ((),)]
            if n >= k:
                examples.append(((1, 1), (-1, 1), (2, 2), (1, -2), (1, -2)))
                for _ in range(9):
                    f = tuple(rng.choices(population, k=rng.randint(1, 3 * n)))
                    examples.append(f)
            for clauses in examples:
                packed = encode(clauses, n, k, s)
                m, unpacked = decode(packed, k, s)
                equal(m, n)
                equal(truth_table(n, unpacked), truth_table(n, clauses), k, n, clauses)
                comparisons += 1 << n
    print(f"{comparisons} assignment comparisons after encoding and decoding")


if __name__ == "__main__":
    check_boards()
    check_codec()
