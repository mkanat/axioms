"""Check the 22/9 and 2.5107 bounds for storage at length factor three.

Uses integer arithmetic and checks the whole finite inequality. Each color
is an eight-bit mask of available sign patterns on a triple. Bit s encodes
the pattern whose sign at position j is bit j of s.
"""

from __future__ import annotations

from functools import cache
from itertools import combinations, permutations, product, starmap
from typing import TYPE_CHECKING

from .check import equal, require
from .resolution_weights import SCALE, SCORES

if TYPE_CHECKING:
    from collections.abc import Iterator

type Support = tuple[int, ...]
type Table = list[list[int]]
V = range(4)
TRIPLES = tuple(tuple(i for i in V if i != j) for j in V)
SIGNS = range(8)
COLORS = range(256)
FULL = 255
LOG_SCALE = 100_000
MAX_RATE = 25_107
DENOMINATOR = 10_000


def patterns(mask: int) -> Iterator[int]:
    """Yield the sign patterns in one color."""
    return (b for b in SIGNS if mask >> b & 1)


def submasks(mask: int) -> Iterator[int]:
    """Enumerate all allowed submasks, largest first."""
    t = mask
    while t:
        yield t
        t = (t - 1) & mask
    yield 0


def independent(mask: int) -> bool:
    """Test whether the color avoids every Hamming-distance-one pair."""
    return all(not mask >> (a ^ d) & 1 for a in patterns(mask) for d in (1, 2, 4))


def count(mask: int) -> int:
    """Count choices of original signs, including the empty set."""
    return sum(map(independent, submasks(mask)))


@cache
def bits(n: int) -> int:
    """Return the ceiling of LOG_SCALE times log base two of n."""
    return (n**LOG_SCALE - 1).bit_length()


def change(mask: int, order: Support, flip: int) -> int:
    """Reorder the variables and then flip the indicated signs."""
    return sum(
        1 << (flip ^ sum((s >> j & 1) << i for i, j in enumerate(order)))
        for s in patterns(mask)
    )


def first(mask: int) -> bool:
    """Test minimality of this color under signed permutations."""
    return all(
        mask <= change(mask, order, flip)
        for order in permutations(range(3))
        for flip in SIGNS
    )


def clash(omitted: Support, signs: Support) -> bool:
    """One inconsistent pair off the center and agreement at the center."""
    values: list[list[int]] = [[] for _ in V]
    for j, s in zip(omitted, signs, strict=True):
        for i, v in enumerate(TRIPLES[j]):
            values[v].append(s >> i & 1)
    bad = [i for i in V if len(set(values[i])) > 1]
    return len(bad) == 1 and bad[0] in omitted


def conflicts(i: int, j: int, k: int) -> Table:
    """For two colors, return every pattern that would complete an obstruction."""
    base = [
        [sum(1 << z for z in SIGNS if clash((i, j, k), (x, y, z))) for y in SIGNS]
        for x in SIGNS
    ]
    out: Table = [[0] * len(COLORS) for _ in COLORS]
    for a in range(1, len(COLORS)):
        for b in range(1, len(COLORS)):
            x, y = a.bit_length() - 1, b.bit_length() - 1
            out[a][b] = out[a ^ (1 << x)][b] | out[a][b ^ (1 << y)] | base[x][y]
    return out


def as_flag(omit: int, extra: int, mask: int) -> tuple[int, ...]:
    """Concatenate two scores for each order and signing of the common pair."""
    row = TRIPLES[omit]
    pair = tuple(i for i in row if i != extra)
    answer: list[int] = []
    for x, y in permutations(pair):
        order = (row.index(x), row.index(y), row.index(extra))
        for flip in V:
            t = change(mask, order, flip)
            answer.extend(SCORES[min(t, (t >> 4) | ((t & 15) << 4))])
    return tuple(answer)


def pair_costs(i: int, j: int) -> Table:
    """Sum the inner products for the eight common orders and signings."""
    left = [as_flag(i, j, m) for m in COLORS]
    right = [as_flag(j, i, m) for m in COLORS]
    return [
        [sum(x * y for x, y in zip(a, b, strict=True)) for b in right] for a in left
    ]


def candidates() -> Iterator[Support]:
    """Fix a least color in first place. Other colors keep their given order."""
    abc, abd, acd, bcd = starmap(conflicts, combinations(V, 3))
    for a in filter(first, COLORS):
        for b in range(a, len(COLORS)):
            for c in submasks(FULL ^ abc[a][b]):
                if c < a:
                    break
                exclude = abd[a][b] | acd[a][c] | bcd[b][c]
                for d in submasks(FULL ^ exclude):
                    if d < a:
                        break
                    yield a, b, c, d


def upper() -> None:
    """Check mean price plus mean inner product on every candidate."""
    equal(set(SCORES), {m for m in COLORS if (m & 15) >= m >> 4})
    equal(count(FULL), 35)
    ab, ac, ad, bc, bd, cd = starmap(pair_costs, combinations(V, 2))
    # Common denominator 48 * LOG_SCALE * SCALE^2.
    charge = [12 * bits(count(m)) * SCALE**2 for m in COLORS]
    top = trials = 0
    for a, b, c, d in candidates():
        trials += 1
        value = charge[a] + charge[b] + charge[c] + charge[d]
        value += LOG_SCALE * (
            ab[a][b] + ac[a][c] + ad[a][d] + bc[b][c] + bd[b][d] + cd[c][d]
        )
        top = max(value, top)
    denominator = 48 * LOG_SCALE * SCALE**2
    require(trials and DENOMINATOR * top <= MAX_RATE * denominator, trials, top)
    print(f"{trials:,} cases, corrected mean at most {top}/{denominator}")


def allowed(parts: Support) -> int:
    """Use even parity across the three groups and two signs everywhere else."""
    groups = set(parts)
    if len(groups) == len(parts):
        return sum(1 << s for s in SIGNS if s.bit_count() % 2 == 0)
    if len(groups) == 1:
        return (1 << 0) | (1 << 7)
    one = min(groups, key=parts.count)
    two = max(groups, key=parts.count)
    if one == (two + 1) % 3:
        return (1 << 0) | (1 << 7)
    return (1 << 0) | (1 << (7 ^ (1 << parts.index(one))))


def lower() -> None:
    """Check that no assignment of groups creates either forbidden pattern."""
    total = 0
    for t in product(range(3), repeat=3):
        m = allowed(t)
        require(independent(m))
        total += m.bit_count()
    equal(9 * total, 22 * 27)
    tested = 0
    for groups in product(range(3), repeat=4):
        colors = [allowed(tuple(groups[v] for v in row)) for row in TRIPLES]
        for omit in combinations(V, 3):
            for x in product(*(patterns(colors[i]) for i in omit)):
                tested += 1
                require(not clash(omit, x), groups, omit, x)
    print(f"{tested:,} signed tests of the three-group construction")


if __name__ == "__main__":
    lower()
    upper()
