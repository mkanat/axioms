"""Finite checks of exclusion, row collisions and resolution proof search."""

from __future__ import annotations

from collections import Counter
from itertools import combinations, product
from math import comb

from . import resolution
from .check import equal, require
from .check_rounds import verify

type Addresses = tuple[int, ...]


def cells(key: Addresses, r: int) -> Addresses:
    """Use one-based variable numbers for the clause checker."""
    return tuple(i * r + j + 1 for i, j in enumerate(key))


def mask(key: Addresses, r: int) -> int:
    """Convert disjoint block addresses to an incidence vector."""
    return sum(1 << (v - 1) for v in cells(key, r))


def dependency(rows: tuple[int, ...]) -> int:
    """Return the first dependence or zero for independent rows."""
    pivots: dict[int, tuple[int, int]] = {}
    for i, row in enumerate(rows):
        selected = 1 << i
        v = row
        while v:
            pivot = v.bit_length() - 1
            if pivot not in pivots:
                pivots[pivot] = v, selected
                break
            w, other = pivots[pivot]
            selected ^= other
            v ^= w
        else:
            return selected
    return 0


def image(rows: tuple[int, ...], k: int) -> set[int]:
    """Enumerate every possible right-hand side by trying all boards."""
    return {
        sum(((s & row).bit_count() % 2) << i for i, row in enumerate(rows))
        for s in range(1 << k)
    }


def rank_examples() -> None:
    """Test the exact deterministic cutoff and count exclusions on unit rows."""
    for q in range(1, 11):
        r = 1 << q
        base = mask((0,) * q, r)
        entries = [base]
        entries.extend(
            base ^ (1 << start) ^ (1 << (start + j))
            for start in range(0, q * r, r)
            for j in range(1, r)
        )
        equal(len(entries), q * (r - 1) + 1)
        equal(dependency(tuple(entries)), 0)
        entries.append(mask((r - 1,) * q, r))
        require(dependency(tuple(entries)))
    tested = 0
    for q, r in [(1, 2), (2, 2), (3, 2)]:
        n = q * (r - 1) + 2
        all_rows = tuple(mask(a, r) for a in product(range(r), repeat=q))
        for sample in product(all_rows, repeat=n):
            h = dependency(sample)
            require(h)
            found = image(sample, q * r)
            for offsets in range(1 << n):
                # Label zero contributes nothing. A coordinate gives one bit.
                label = 0 if (h & offsets).bit_count() % 2 else h & -h
                require((offsets ^ label) not in found)
                tested += 1
    print(f"{tested} linear exclusions checked against all boards")


def clauses(names: Addresses, bit: int) -> resolution.CNF:
    """List one clause per forbidden assignment for one parity equation."""
    return tuple(
        tuple(-x if z >> j & 1 else x for j, x in enumerate(names))
        for z in range(1 << len(names))
        if z.bit_count() % 2 != bit
    )


def pair_proof(names: Addresses) -> tuple[resolution.CNF, bytes]:
    """Use the two input rows and ordinary binary resolution only."""
    formula = clauses(names, 0) + clauses(names, 1)
    ids = {clause: i + 1 for i, clause in enumerate(formula)}
    proof: list[resolution.Line] = []

    def build(row: tuple[int, ...]) -> int:
        if len(row) == len(names):
            line = resolution.Line(ids[row], 0, 0, row)
        else:
            v = names[len(row)]
            left = build((*row, v))
            right = build((*row, -v))
            line = resolution.Line(left, right, v, row)
        proof.append(line)
        return len(proof)

    equal(build(()), (2 << len(names)) - 1)
    return formula, resolution.encode(tuple(proof))


def proof_examples() -> None:
    """Check parent indices, sign conventions and every input clause."""
    total = bad = 0
    for q in range(1, 13):
        r = 1 << q
        names = cells(tuple((i * i + 1) % r for i in range(q)), r)
        formula, data = pair_proof(names)
        checked = resolution.replay(formula, data)
        equal(len(checked.lines), (2 << q) - 1)
        equal(checked.width, q)
        equal(len(formula), r)
        total += len(data)
        for wrong in [formula[::-1], formula[: r // 2] * 2]:
            try:
                resolution.replay(wrong, data)
            except ValueError:
                bad += 1
            else:
                raise AssertionError("a changed input passed")
        if q in {4, 8, 12}:
            print(q, "probes,", len(checked.lines), "lines,", len(data), "bytes")
    equal(bad, 24)
    print(total, "proof bytes checked,", bad, "altered inputs rejected")


def round_examples() -> None:
    """Use the actual verifier for the separated trees and repeat a pair."""
    leaves = 0
    for width, depth in [(1, 1), (2, 1), (1, 2), (1, 3), (3, 1), (2, 2)]:
        count = width * depth
        groups = ((1 << width) - 1) * count * 2 + 1
        shape = groups, width, depth
        rows = [
            ((word ^ (1 << count)).bit_count() + 1) % 2
            for word in histories(groups, width, depth)
        ]

        def ask(_x: int, history: int) -> int:
            return 2 * (history.bit_length() - 1)

        def parity(_x: int, history: int) -> int:
            return (history.bit_count() - 1) % 2

        require(verify(rows, (ask, parity), int, shape))
        rows[0] ^= 1
        require(not verify(rows, (ask, parity), int, shape))
        leaves += len(rows)
    print(leaves, "separated leaves checked with both correct and altered records")


def histories(size: int, width: int, depth: int, prefix: int = 1) -> list[int]:
    """Read every leaf in the order used by the verifier."""
    if depth == 0:
        return [prefix]
    return [
        leaf
        for _ in range(size)
        for i in range(1 << width)
        for leaf in histories(size, width, depth - 1, (prefix << width) + i)
    ]


def adaptive() -> None:
    """Count the distribution after choosing fresh rows from earlier replies."""
    counts: Counter[tuple[int, ...]] = Counter()
    for oracle in product(range(4), repeat=6):
        rest = list(range(6))
        seen: list[int] = []
        for i in range(4):
            address = rest.pop((i + sum(seen)) % len(rest))
            seen.append(oracle[address])
        counts[tuple(seen)] += 1
    equal(len(counts), 4**4)
    equal(set(counts.values()), {4**2})
    print(
        sum(counts.values()), "oracles give", len(counts), "equally likely transcripts"
    )


def minimal_rows() -> None:
    """Check the private cells in every minimal obstruction after pinning."""
    candidates = tuple(mask(x, 2) for x in product(range(2), repeat=2))
    count = 0
    for assignment in product(range(-1, 2), repeat=4):
        fixed = sum(1 << i for i, v in enumerate(assignment) if v >= 0)
        ones = sum(1 << i for i, v in enumerate(assignment) if v == 1)
        for s in range(1, len(candidates) + 1):
            for rows in combinations(candidates, s):
                available = {
                    sum(((u & row).bit_count() % 2) << j for j, row in enumerate(rows))
                    for u in range(16)
                    if u & fixed == ones
                }
                for b in set(range(1 << s)) - available:
                    # Each single deletion must restore consistency.
                    if not all((b ^ (1 << i)) in available for i in range(s)):
                        continue
                    for v in range(4):
                        only = sum((row >> v) & 1 for row in rows) == 1
                        require(not only or (fixed >> v) & 1)
                    count += 1
    require(count)
    print(count, "minimal parity obstructions after restrictions")


def fourier(r: int, s: int) -> int:
    """Return the number of strings with each letter used an even number of times."""
    value = sum(comb(r, j) * (r - 2 * j) ** s for j in range(r + 1))
    equal(value % (1 << r), 0)
    return value >> r


def even_samples() -> None:
    """Compare exact moments to zero sums over random incidence rows."""
    draws = 0
    for q, r, limit in [(1, 3, 9), (2, 2, 6), (3, 2, 5)]:
        keys = tuple(mask(x, r) for x in product(range(r), repeat=q))
        for s in range(1, limit + 1):
            total = 0
            for sample in product(keys, repeat=s):
                word = 0
                for v in sample:
                    word ^= v
                total += word == 0
                draws += 1
            equal(total, fourier(r, s) ** q)
    print(draws, "sequences compared with the parity moment formula")


def array_test() -> None:
    """Count second-batch failures exactly on uniform and uneven arrays."""
    trials = 0
    for m, keys in [(16, 32), (24, 72), (32, 128)]:
        pairs = m * m
        for shift, slope, cutoff in product(
            range(11), range(1, 16), [0, m, pairs // 2]
        ):
            table = [
                0 if i < cutoff else (slope * i + (i // m) ** 2 + shift) % keys
                for i in range(pairs)
            ]
            sizes = Counter(table)
            fail = 0
            for j in range(m):
                stripe = table[j::m]
                if len(set(stripe)) == m:
                    others = sum(sizes[k] - 1 for k in stripe)
                    # Count only collisions involving the first batch.
                    fail += (pairs - others) ** m
            require(4 * fail <= 3 * m * pairs**m)
            trials += 1
    print(trials, "arrays checked by exact counting of second batches")


def overlap_test() -> None:
    """Enumerate repeated slots and compare to the representative count."""
    trials = 0
    for r, q, s in product(range(2, 9), range(1, 7), range(1, 7)):
        counts = [1]
        # Append one more draw in a block, remembering its distinct cells.
        for _ in range(s):
            hit = [0] * (len(counts) + 1)
            for j, weight in enumerate(counts):
                hit[j] += weight * j
                hit[j + 1] += weight * (r - j)
            counts = hit
        hist = Counter({0: 1})
        for _ in range(q):
            sums: Counter[int] = Counter()
            for k, weight in hist.items():
                for j, c in enumerate(counts):
                    sums[k + s - j] += weight * c
            hist = sums
        equal(sum(hist.values()), r ** (q * s))
        for d in range(q * s + 1):
            bad = sum(c for j, c in hist.items() if j >= d)
            bound = comb(q * s, d) * s**d * r ** (q * s - d)
            require(bad <= bound, r, q, s, d)
            trials += 1
    print(trials, "exact overlap bounds")


def main() -> None:
    """Exercise both ways of certifying an excluded label."""
    rank_examples()
    proof_examples()
    round_examples()
    adaptive()
    minimal_rows()
    even_samples()
    array_test()
    overlap_test()


if __name__ == "__main__":
    main()
