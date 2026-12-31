"""Match uses by the Masses which can occupy the same positions in books."""

from __future__ import annotations

from collections import Counter
from fractions import Fraction
from typing import TYPE_CHECKING, NamedTuple

if TYPE_CHECKING:
    from collections.abc import Callable

    from ai.training.lexicon.examples.positions import Case, Four, Matrix, Slots


def ratio(a: int, b: int) -> Fraction:
    """No positive comparison without evidence."""
    return Fraction(a, b or 1)


def similarity(a: int, b: int) -> Fraction:
    """Fraction of their joint inventory which two sets of alternatives share."""
    return ratio((a & b).bit_count(), (a | b).bit_count())


def sizes(a: int, b: int) -> Fraction:
    """Pretend the smaller set is contained in the larger."""
    x, y = a.bit_count(), b.bit_count()
    return ratio(min(x, y), max(x, y))


def shifted(a: int, b: int, n: int) -> Fraction:
    """Preserve cardinality but move one set one rank along the exposure order."""
    mask = (1 << n) - 1
    first = ((a << 1) & mask) | (a >> (n - 1))
    second = ((b << 1) & mask) | (b >> (n - 1))
    twice = (first & b).bit_count() + (second & a).bit_count()
    return ratio(twice, 2 * (a.bit_count() + b.bit_count()) - twice)


def sign(delta: Fraction) -> int:
    """Positive means like indices should be paired. Zero means a tie."""
    return int(delta > 0) - int(delta < 0)


def difference[T](sets: tuple[T, ...], score: Callable[[T, T], Fraction]) -> Fraction:
    """Compare the two assignments of right-hand items to left-hand items."""
    a, b, c, d = sets
    return score(a, c) + score(b, d) - score(a, d) - score(b, c)


def visible[T](sets: tuple[set[T], ...]) -> int:
    """Apply the same comparison to explicit sets of IDs or positions."""

    def score(a: set[T], b: set[T]) -> Fraction:
        return ratio(len(a & b), len(a | b))

    return sign(difference(sets, score))


class Witnesses(NamedTuple):
    """Each coordinate is a set of R supported by a specific observation rule."""

    signed: int
    mirror: int
    unsigned: int
    near: int
    two: int
    every: int


def supported(matrix: Matrix, row: Slots, allowed: int) -> Witnesses:
    """Keep signed evidence for one, two or all positions and loss-of-order controls."""
    yes = back = near = two = 0
    every = allowed if row else 0
    for i, u in row:
        found = matrix.at(u, i)
        back |= matrix.at(u, -i)
        near |= matrix.near(u)
        two |= yes & found
        yes |= found
        every &= found
    return Witnesses(
        yes & allowed,
        back & allowed,
        (yes | back) & allowed,
        near & allowed,
        two & allowed,
        every,
    )


def cues(matrix: Matrix, case: Case) -> tuple[Four, Four]:
    """Keep repetitions within one row. Drop a word that appears in two or more rows."""
    banned = {case.x, *case.offers}
    given = tuple(
        tuple((i, u) for i, u in row if u in matrix.cues and u not in banned)
        for row in case.uses
    )
    rows = Counter(w for row in given for w in {u for _, u in row})
    unique = tuple(tuple((i, u) for i, u in row if rows[u] == 1) for row in given)
    return given, unique


def union(matrix: Matrix, row: Slots, allowed: int) -> int:
    """Alternatives with at least one observation in the required position."""
    value = 0
    for i, u in row:
        value |= matrix.at(u, i)
    return value & allowed


def passage(matrix: Matrix, case: Case) -> tuple[dict[str, int], dict[str, int]]:
    """Predict a pairing and save the amount of evidence for each passage."""
    given, unique = cues(matrix, case)
    allowed = matrix.allowed(case)
    inventory = tuple(supported(matrix, r, allowed) for r in unique)
    signed = tuple(s.signed for s in inventory)
    votes: dict[str, int] = {}
    for name, sets in zip(Witnesses._fields, zip(*inventory, strict=True), strict=True):
        votes[name] = sign(difference(sets, similarity))
    votes["retain"] = sign(
        difference(tuple(union(matrix, r, allowed) for r in given), similarity)
    )
    votes["sizes"] = sign(difference(signed, sizes))
    votes["rotate"] = sign(difference(signed, lambda a, b: shifted(a, b, matrix.size)))
    alpha = tuple({(i, u) for i, u in r if u in matrix.alphabetic} for r in case.uses)
    votes["raw"] = visible(tuple({u for _, u in r} for r in alpha))
    votes["same"] = visible(alpha)
    votes["geometry"] = visible(tuple({i for i, u in r if u} for r in case.uses))
    votes["exposure"] = visible(
        tuple({(i, len(str(matrix.count(u)))) for i, u in r} for r in unique)
    )
    coverage = {
        "disjoint": int(given == unique and all(given)),
        "observed": int(matrix.count(case.x) > 0),
        "eligible": int(case.x in matrix.central),
    }
    for j, row in enumerate(inventory):
        coverage["slots" + str(j)] = len(unique[j])
        coverage["one" + str(j)] = row.signed.bit_count()
        coverage["two" + str(j)] = row.two.bit_count()
        coverage["all" + str(j)] = row.every.bit_count()
    return votes, coverage


def ending(matrix: Matrix, case: Case) -> dict[str, int]:
    """Save both possible companion choices. Only left positions are available."""
    if len(case.offers) != 2 or any(i >= 0 for row in case.uses for i, _ in row):
        raise ValueError("Expected only positions before X and two offers")
    _, unique = cues(matrix, case)
    allowed = matrix.allowed(case)
    signed = tuple(union(matrix, row, allowed) for row in unique)
    targets = tuple(matrix.at(y, 1) & allowed for y in case.offers)
    own = difference((*signed[2:], *targets), similarity)
    donor = difference((*signed[:2], *targets), similarity)

    def direct(row: Slots, y: int) -> Fraction:
        bit = matrix.bit(y)
        return ratio(sum(bool(matrix.at(u, i - 1) & bit) for i, u in row), len(row))

    a, b = unique[2:]
    y, z = case.offers
    return {
        "match": sign(difference(signed, similarity)),
        "own": sign(own),
        "direct": sign(direct(a, y) + direct(b, z) - direct(a, z) - direct(b, y)),
        "donor0": sign(donor),
        "donor1": sign(-donor),
        "sum0": sign(own + donor),
        "sum1": sign(own - donor),
    }
