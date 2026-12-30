"""Recover a hidden set of ternary attributes from quantized pair ranks."""

from __future__ import annotations

import itertools
import random
import struct
import sys
from pathlib import Path

type Row = tuple[int, ...]
type Table = list[Row]
WIDTH = 16


def dot(a: Row, b: Row) -> int:
    """Compute a dot product, allowing partial rows in the search."""
    return sum(x * y for x, y in zip(a, b, strict=True))


def value(a: Row, b: Row) -> int:
    """Predict the stored four-bit value."""
    return min(15, (WIDTH - dot(a, b)) // 2)


def read(data: bytes) -> Table:
    """Build a symmetric array of zero-based values for this study."""
    magic, n, ranks, bits = struct.unpack("<4sIBB", data[:10])
    if (magic, ranks, bits) != (b"SR01", 16, 4) or len(data) != 10 + (
        n * (n - 1) + 3
    ) // 4:
        raise ValueError("Expected a four-bit SR01 file")
    matrix = [[0] * n for _ in range(n)]
    for i, (a, b) in enumerate(itertools.combinations(range(n), 2)):
        matrix[a][b] = matrix[b][a] = (data[10 + i // 2] >> (4 * (i % 2))) & 15
    return list(map(tuple, matrix))


def candidates(table: Table) -> Table:
    """Keep well-supported columns, up to sign, ignoring similar duplicates."""
    n = len(table)
    pool = set()
    for a, b in itertools.combinations(range(n), 2):
        if table[a][b] != 1:
            continue
        column = tuple(x - y for x, y in zip(table[a], table[b], strict=True))
        if min(column) >= -1 and max(column) <= 1 and column.count(0) <= n // 3:
            pool.add(max(column, tuple(-x for x in column)))
    kept = []
    for col in sorted(pool, key=lambda z: (z.count(0), z)):
        negative = tuple(-x for x in col)
        if any(
            sum(a != b for a, b in zip(v, old, strict=True)) < n // 10
            for old in kept
            for v in (col, negative)
        ):
            continue
        kept.append(col)
        if len(kept) == WIDTH:
            break
    return kept


def complete(table: Table, columns: Table) -> Table | None:
    """Fill at most three unknown attributes with exact constraint propagation."""
    known = list(zip(*columns, strict=True))
    n = len(table)
    choices = list(itertools.product((-1, 0, 1), repeat=WIDTH - len(columns)))
    # For each possible suffix, tabulate the bit mask of compatible partners.
    compat = []
    for left in choices:
        masks = {}
        for j, right in enumerate(choices):
            for r in range(-3, 6):
                if r - dot(left, right) in {0, 1}:
                    masks[r] = masks.get(r, 0) | (1 << j)
        compat.append(masks)
    residual = [
        [WIDTH - 2 * q - dot(known[i], known[j]) for j, q in enumerate(row)]
        for i, row in enumerate(table)
    ]
    strength = [
        max(abs(x) for j, x in enumerate(row) if j != i)
        for i, row in enumerate(residual)
    ]
    assigned = [0] * n
    nodes = 0

    def search(pending: list[int], domains: list[int]) -> bool:
        nonlocal nodes
        if not pending:
            return True
        nodes += 1
        if nodes > 10000:
            return False
        i = min(pending, key=lambda j: (domains[j].bit_count(), -strength[j]))
        rest = [j for j in pending if j != i]
        available = domains[i]
        while available:
            bit = available & -available
            available ^= bit
            selected = bit.bit_length() - 1
            updated = domains.copy()
            for j in rest:
                r = residual[i][j]
                allowed = compat[selected].get(r, 0)
                if table[i][j] == 15:
                    # Clipping adds the case of 16 disagreements.
                    allowed |= compat[selected].get(r - 2, 0)
                updated[j] &= allowed
                if not updated[j]:
                    break
            else:
                assigned[i] = selected
                if search(rest, updated):
                    return True
        return False

    if not search(list(range(n)), [(1 << len(choices)) - 1] * n):
        return None
    return [row + choices[j] for row, j in zip(known, assigned, strict=True)]


def fit(table: Table) -> tuple[Table, int]:
    """Drop candidates from the end until the remaining constraints can be met."""
    seed = candidates(table)
    for k in range(len(seed), WIDTH - 4, -1):
        solution = complete(table, seed[:k])
        if solution is not None:
            return solution, k
    raise ValueError("No representation found in the search budget")


def encode(rows: Table) -> bytes:
    """Pack five ternary entries into each byte."""
    trits = itertools.chain.from_iterable(rows)
    return struct.pack("<4sI", b"TV01", len(rows)) + bytes(
        sum((x + 1) * 3**j for j, x in enumerate(batch))
        for batch in itertools.batched(trits, 5)
    )


def decode(data: bytes) -> Table:
    """Recover the coordinates. Each rank follows from two rows."""
    magic, n = struct.unpack("<4sI", data[:8])
    if magic != b"TV01" or len(data) != 8 + (n * WIDTH + 4) // 5:
        raise ValueError("Bad file")
    trits = (b // power % 3 - 1 for b in data[8:] for power in (1, 3, 9, 27, 81))
    return list(itertools.batched(itertools.islice(trits, n * WIDTH), WIDTH))


def verify(table: Table, data: bytes) -> None:
    """Check the recovered function on every pair."""
    rows = decode(data)
    if len(rows) != len(table) or any(
        value(rows[i], rows[j]) != table[i][j]
        for i, j in itertools.combinations(range(len(table)), 2)
    ):
        raise ValueError("Inexact representation")


def test(table: Table, output: Path) -> None:
    """Exercise the original numbering and several permutations."""
    order = list(range(len(table)))
    for trial in range(6):
        if trial:
            random.Random(trial).shuffle(order)  # ruff: ignore[suspicious-non-cryptographic-random-usage] - reproducible trials.
        target = [tuple(table[a][b] for b in order) for a in order]
        rows, k = fit(target)
        data = encode(rows)
        if trial == 0:
            output.write_bytes(data)
            data = output.read_bytes()
        verify(target, data)
        print(trial, k, len(data))


if __name__ == "__main__":
    test(read(Path(sys.argv[1]).read_bytes()), Path(sys.argv[2]))
