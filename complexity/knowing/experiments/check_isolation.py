"""Finite checks for Faster SAT Circuits from Witness Isolation."""

from __future__ import annotations

from itertools import product

from .check import equal, require


def _all_sets() -> int:
    count = 0
    for d in range(1, 5):
        n = 1 << d
        levels = [
            [((1 << width) - 1) << start for start in range(0, n, width)]
            for k in range(1, d + 1)
            for width in [n >> k]
        ]
        for mask in range(1 << n):
            numer = sum(
                (n >> k) * sum((mask & cell).bit_count() == 1 for cell in row)
                for k, row in enumerate(levels, 1)
            )
            require(numer <= 2 * n, mask, d)
            count += 1
    return count


def _positions(d: int, b: int) -> list[tuple[int, ...]]:
    r = (d + b - 1) // b
    return [
        tuple(
            (i << r) | ((tag << (r * b - d)) >> (r * (b - 1 - i)) & ((1 << r) - 1))
            for i in range(b)
        )
        for tag in range(1 << d)
    ]


def _live(d: int, b: int, k: int, u: int) -> set[int]:
    """Find the compatible digits directly, respecting right padding."""
    r = (d + b - 1) // b
    stem = f"{u:0{k}b}"
    live = set()
    for j in range(b << r):
        i = j >> r
        digits = f"{j % (1 << r):0{r}b}"
        if all(
            bit == stem[off] if off < k else off < d or bit == "0"
            for off, bit in enumerate(digits, r * i)
        ):
            live.add(j)
    return live


def _replace(
    table: tuple[int, ...],
    live: set[int],
    at: list[tuple[int, ...]],
    wanted: dict[int, tuple[int, ...]],
) -> list[int]:
    # A no source has no permissible one-bit witness.
    current = list(table)
    for j in range(len(table)):
        if j in live:
            continue
        current[j] = -1
        # Forget this slot. Even an arbitrary new value in it
        # must leave all the queried completions unchanged.
        for w in (0, 1):
            fake = list(current)
            fake[j] = w
            for tag, bits in wanted.items():
                equal(tuple(fake[h] for h in at[tag]), bits)
    return current


def _tables() -> tuple[int, int]:
    cases = steps = 0
    for d in range(1, 4):
        for b in range(1, d + 1):
            at = _positions(d, b)
            m = b << ((d + b - 1) // b)
            for table in product((0, 1), repeat=m):
                known = [tuple(table[j] for j in row) for row in at]
                if b == d:
                    # An affine vector function has constant first differences.
                    for i in range(d):
                        equal(
                            len(
                                {
                                    tuple(
                                        x ^ y
                                        for x, y in zip(
                                            known[t], known[t ^ (1 << i)], strict=True
                                        )
                                    )
                                    for t in range(1 << d)
                                }
                            ),
                            1,
                        )
                for k in range(1, d + 1):
                    for u in range(1 << k):
                        live = _live(d, b, k, u)
                        wanted = {
                            t: known[t] for t in range(1 << d) if (t >> (d - k)) == u
                        }
                        current = _replace(table, live, at, wanted)
                        steps += m - len(live)
                        actual = {
                            tag: bits
                            for tag, row in enumerate(at)
                            for bits in product((0, 1), repeat=b)
                            if all(
                                current[h] == w for h, w in zip(row, bits, strict=True)
                            )
                        }
                        equal(actual, wanted, d, b, k, u, table)
                        cases += 1
    return cases, steps


def _hashes() -> int:
    """Check exact success by enumerating every diagonal and offset."""
    cases = 0
    for q in range(1, 4):
        n = 1 << q
        for m in range(2, q + 3):
            size = 1 << (m + q - 1)
            preimages = []
            for diag in range(size):
                # One bucket per offset producing output zero.
                buckets = [0] * (1 << m)
                for t in range(n):
                    out = sum(
                        ((((diag >> i) & t).bit_count()) & 1) << i for i in range(m)
                    )
                    buckets[out] |= 1 << t
                preimages.extend(buckets)
            for mask in range(1, 1 << n):
                if mask.bit_count().bit_length() + 1 == m:
                    hits = sum((mask & pre).bit_count() == 1 for pre in preimages)
                    require(16 * hits >= 3 * len(preimages), q, m, mask)
                    cases += 1
    return cases


if __name__ == "__main__":
    print("Tag sets", _all_sets())
    print("Tables with a chosen prefix and single replacements", _tables())
    print("Nonempty sets with Toeplitz counts", _hashes())
