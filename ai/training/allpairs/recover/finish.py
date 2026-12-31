"""Use joint counts alone to resolve the remaining short rows after peeling."""

from __future__ import annotations

from collections import Counter, defaultdict
from itertools import combinations
from typing import TYPE_CHECKING

from .invert import normalize

if TYPE_CHECKING:
    from collections.abc import Iterator

    from .invert import Key, Row

# Positive tags stand for an exact row length. Negative tags indicate the
# coordinates used with a common offset, from the start or from the end.
RELATIVE = -1
LEFT = -2
RIGHT = -3
type Fact = tuple[int, Key]


def reverse(key: Key) -> Key:
    """Reflect the coordinates in the pattern's own interval."""
    return tuple((key[-1][0] - pos, w) for pos, w in reversed(key))


def fixed(relative: Counter[Key], k: int) -> Counter[Key]:
    """Read every nonzero absolute count by a sparse difference at the left edge."""
    result: Counter[Key] = Counter()
    for key, n in relative.items():
        if len(key) < k:
            result[key] += n
        if len(key) > 1:
            result[key[1:]] += n
            result[tuple((i - 1, w) for i, w in key[1:])] -= n
    if min(result.values(), default=0) < 0:
        raise ValueError("Invalid left difference")
    return +result


def tables(relative: Counter[Key], k: int) -> Counter[Fact]:
    """Derive both absolute orientations and exact-length counts from one table."""
    left = fixed(relative, k)
    right = fixed(Counter({reverse(key): n for key, n in relative.items()}), k)
    result: Counter[Fact] = Counter()
    for tag, data in [(RELATIVE, relative), (LEFT, left), (RIGHT, right)]:
        for key, n in data.items():
            result[(tag, key)] = n
    for key, n in left.items():
        length = key[-1][0] + 1
        if len(key) < k - 1:
            result[(length, key)] += n
        if len(key) > 1:
            result[(length, key[:-1])] += n
            result[(length - 1, key[:-1])] -= n
    if min(result.values(), default=0) < 0:
        raise ValueError("Invalid length difference")
    return +result


def extra(prefix: Row, length: int, k: int, *, absolute: bool) -> Iterator[Fact]:
    """Yield exactly the new placements closed by one more Mass."""
    end = len(prefix) - 1
    for width in range(1, min(k, end + 1) + 1):
        for slots in combinations(range(end), width - 1):
            key = tuple((i, prefix[i]) for i in (*slots, end))
            yield RELATIVE, normalize(key)
            if width < k or absolute:
                yield LEFT, key
            if width < k:
                yield RIGHT, tuple((length - 1 - i, w) for i, w in reversed(key))
            if width < k - 1:
                yield length, key


def placements(row: Row, k: int, *, absolute: bool) -> Iterator[Fact]:
    """All the contributions of a candidate row, with repetitions."""
    for j in range(1, len(row) + 1):
        yield from extra(row[:j], len(row), k, absolute=absolute)


def candidates(counts: Counter[Fact], k: int, *, absolute: bool) -> Iterator[Row]:
    """Branch only on Masses seen at this position of rows of this length."""
    choices: dict[tuple[int, int], set[int]] = defaultdict(set)
    lengths = set()
    for (n, key), value in counts.items():
        if n > 0 and len(key) == 1 and value:
            pos, w = key[0]
            choices[(n, pos)].add(w)
            lengths.add(n)

    def visit(row: Row, n: int) -> Iterator[Row]:
        if len(row) == n:
            yield row
            return
        for word in sorted(choices[(n, len(row))]):
            child = (*row, word)
            if all(counts[x] > 0 for x in extra(child, n, k, absolute=absolute)):
                yield from visit(child, n)

    for length in sorted(lengths):
        yield from visit((), length)


def forced(
    left: Counter[Fact], possible: list[Row], k: int, *, absolute: bool
) -> dict[int, int]:
    """Read forced multiplicities, including zero from exhausted patterns."""
    unique: dict[Fact, int] = {}
    values: dict[int, int] = {}
    for i, row in enumerate(possible):
        for f in placements(row, k, absolute=absolute):
            if not left[f]:
                values[i] = 0
            if f not in unique:
                unique[f] = i
            elif unique[f] != i:
                unique[f] = -1
    # A relative fact may occur repeatedly in its only possible contributor.
    singles: dict[int, Fact] = {
        index: fact
        for fact, index in unique.items()
        if index >= 0 and index not in values
    }
    for i, f in singles.items():
        m = sum(p == f for p in placements(possible[i], k, absolute=absolute))
        quotient, remainder = divmod(left[f], m)
        if remainder:
            raise ValueError("Nonintegral multiplicity")
        values[i] = quotient
    return values


def solve(
    counts: Counter[Fact], k: int, *, absolute: bool
) -> tuple[Counter[Row], list[Row], list[tuple[int, int, int]]]:
    """If one row type alone can supply a count, its multiplicity is forced."""
    if k < 3:
        raise ValueError("The shortest length queries require order three")
    left = counts.copy()
    possible = list(candidates(left, k, absolute=absolute))
    rounds = []
    solved: Counter[Row] = Counter()
    while possible:
        values = forced(left, possible, k, absolute=absolute)
        rounds.append((len(possible), len(values), sum(n > 0 for n in values.values())))
        if not values:
            break
        for i, n in values.items():
            if n:
                row = possible[i]
                solved[row] = n
                for f in placements(row, k, absolute=absolute):
                    left[f] -= n
                    if left[f] < 0:
                        raise ValueError("Overdrawn residual")
        possible = [row for i, row in enumerate(possible) if i not in values]
    if not possible and any(left.values()):
        raise ValueError("Unexplained observations")
    return solved, possible, rounds
