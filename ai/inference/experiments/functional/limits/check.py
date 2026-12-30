"""Certify limits on polynomials and linear factorizations of fixed rank lists."""

from __future__ import annotations

from hashlib import sha256
from itertools import pairwise
from pathlib import Path

FILES = {
    "word-ranks": "5717cf785cd2ff93a9b95c814a55c56620cff6e259d9901849a13d84e44aa0cf",
    "semantic-ranks": "36cb5b20a3d375080c911ff57f1c8cabd5e50fc1fef42fddbddb812917cfe7e0",
}
N = 6119
SIZE = N * (N - 1) // 2


def unpack(name: str) -> bytearray:
    """Decode the pinned upper triangle, skipping the final padding nibble."""
    data = (Path("tmp") / name / "ranks.bin").read_bytes()
    if sha256(data).hexdigest() != FILES[name]:
        raise ValueError(f"Unexpected {name} rank file")
    values = bytearray(SIZE + 1)
    values[0::2] = data[10:].translate(bytes((i & 15) + 1 for i in range(256)))
    values[1::2] = data[10:].translate(bytes((i >> 4) + 1 for i in range(256)))
    values.pop()
    return values


def parity(values: bytearray) -> int:
    """Return the highest forward difference modulo two via submasks."""
    m = len(values) - 1
    i = m
    result = 0
    while True:
        result ^= values[i] & 1
        if i == 0:
            return result
        i = (i - 1) & m


def count_roots(values: bytearray) -> tuple[int, int]:
    """Count zero steps and consecutive strict changes of direction."""
    flat = turns = last = 0
    for x, y in pairwise(values):
        step = y - x
        flat += step == 0
        turns += step * last < 0
        last = step
    return flat, turns


def binary_rank(rows: list[int]) -> int:
    """Reduce packed binary rows by their highest nonzero column."""
    pivots: dict[int, int] = {}
    for original in rows:
        row = original
        while row:
            column = row.bit_length()
            if column not in pivots:
                pivots[column] = row
                break
            row ^= pivots[column]
    return len(pivots)


def odd_even(values: bytearray, n: int) -> list[int]:
    """Build the odd-by-even submatrix in both halves of the symmetric array."""
    rows = [0] * (n // 2)
    offset = 0
    for a in range(n):
        for b in range(a + 1, n, 2):
            if values[offset + b - a - 1] & 1:
                odd, even = (a, b) if a % 2 else (b, a)
                rows[odd // 2] |= 1 << (even // 2)
        offset += n - 1 - a
    return rows


def first_last(values: bytearray, n: int) -> list[int]:
    """Use the first half for rows and second half for columns, always in order."""
    rows: list[int] = []
    low = bytes(i & 1 for i in range(256))
    offset = 0
    for a in range(n // 2):
        start = offset + n // 2 - a - 1
        stop = offset + n - a - 1
        # One byte per column, with seven unused bits. Rank is unchanged.
        rows.append(int.from_bytes(values[start:stop].translate(low), "big"))
        offset = stop
    return rows


def test_checks() -> None:
    """Compare the certificates with small hand-checkable results."""
    # f(x)=x^2 has second difference 2. One changed value flips its parity.
    if parity(bytearray([0, 1, 4])) or not parity(bytearray([0, 1, 5])):
        raise AssertionError("Incorrect finite difference")
    if count_roots(bytearray([1, 2, 1, 1, 2])) != (1, 1):
        raise AssertionError("Incorrect derivative root count")
    rows = odd_even(bytearray([1, 2, 3, 4, 5, 6]), 4)
    if first_last(bytearray([1, 2, 3, 4, 5, 6]), 4) != [1, 1]:
        raise AssertionError("Incorrect cross block")
    if rows != [1, 1] or binary_rank(rows) != 1 or binary_rank([1, 2, 3]) != 2:
        raise AssertionError("Incorrect binary matrix")


if __name__ == "__main__":
    test_checks()
    for dataset in FILES:
        ranks = unpack(dataset)
        if not parity(ranks):
            raise AssertionError("The parity certificate failed")
        ties, changes = count_roots(ranks)
        block = odd_even(ranks, N)
        print(
            dataset,
            "degree",
            SIZE - 1,
            "flat",
            ties,
            "turns",
            changes,
            "terms >=",
            ties + changes + 1,
            "rank >=",
            binary_rank(block),
            "ordered rank >=",
            binary_rank(first_last(ranks, N)),
        )
