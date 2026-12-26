"""Finite checks for the shift bound, using only integer arithmetic."""

from __future__ import annotations

from collections import Counter
from itertools import combinations_with_replacement, product
from math import prod

from .check import equal, require


def rotate(x: int, s: int, n: int) -> int:
    """Rotate by moving bit i of the input to (i + s) modulo n."""
    s %= n
    return ((x << s) | (x >> (n - s))) & ((1 << n) - 1)


def layout(n: int, h: int, q: int, m: int) -> tuple[int, int]:
    """Check a single address map and count wraparound selections."""
    tests = wraps = 0
    slot = [((j // h) % q, (j % h) % m) for j in range(2 * n)]
    counts = Counter(slot[:n])
    equal(len(counts), q * m)
    require(min(counts.values()) >= h // m, n, h, q, m)
    for t in range(q):
        s = h * t
        for j in range(n):
            g, i = slot[(j - s) % n]
            wanted = ((g + t) % q, i)
            equal(slot[j + n if j < s else j], wanted, n, h, q, m, t, j)
            tests += 1
            wraps += j < s
    return tests, wraps


def addresses() -> None:
    """Check both incoming addresses at every position, even in a partial tile."""
    tests = 0
    wraps = 0
    for n in range(1, 41):
        for h in range(1, n + 1):
            for q in range(1, n // h + 1):
                for m in range(1, h + 1):
                    count, wrapped = layout(n, h, q, m)
                    tests += count
                    wraps += wrapped
    print(f"{tests:,} selector addresses including {wraps:,} wraps")


def flat(counts: tuple[int, ...], k: int, u: int) -> bool:
    """Minimize over doubled centers, including a possible half integer."""
    return any(sum(abs(2 * c - a) for c in counts) <= 2 * k * u for a in range(k + 1))


def adversarial() -> None:
    """Tuples of outputs in the radius-one ball, up to order and XOR with truth."""
    n, k, u = 7, 1, 1
    cases = passes = 0
    for trials in (1, 2, 4, 7):
        # Position n denotes a run with no errors.
        for errors in combinations_with_replacement(range(n + 1), trials):
            col = tuple(errors.count(i) for i in range(n))
            for v in range(1 << n):
                counts = tuple(
                    trials - c if (v >> i) & 1 else c for i, c in enumerate(col)
                )
                if flat(counts, trials, u):
                    require(v.bit_count() <= k + u, errors, v)
                    passes += 1
                cases += 1
    print(f"{cases:,} proposed answers against adversarial runs, {passes:,} passed")


def replay_masks() -> None:
    """Check a relation that never admits an exact answer."""
    n = 3
    active = (0, 1, 3, 7)
    cases = 0
    tuples = tuple(product(active, repeat=n))
    schedules = tuple(product(range(n), repeat=n))
    for s in range(n):
        table = {x: rotate(x, s, n) ^ (1 << ((x + s) % n)) for x in active}
        for offsets in schedules:
            seen: list[set[tuple[int, ...]]] = [set() for _ in range(1 << n)]
            for xs in tuples:
                ys = tuple(table[x] for x in xs)
                errors = tuple(
                    rotate(y ^ rotate(x, s, n), -a, n)
                    for a, x, y in zip(offsets, xs, ys, strict=True)
                )
                balanced = flat(
                    tuple(sum((e >> i) & 1 for e in errors) for i in range(n)), n, 0
                )
                for z, masks in enumerate(seen):
                    truth = rotate(z, s, n)
                    b = tuple(
                        z ^ rotate(x, -a, n) for x, a in zip(xs, offsets, strict=True)
                    )
                    require(b not in masks)
                    ws = tuple(
                        rotate(y, -a, n) ^ rotate(mask, s, n)
                        for y, a, mask in zip(ys, offsets, b, strict=True)
                    )
                    equal(tuple(w ^ truth for w in ws), errors)
                    for x, y, mask, w, a in zip(xs, ys, b, ws, offsets, strict=True):
                        equal(rotate(z ^ mask, a, n), x)
                        equal(rotate(w ^ rotate(mask, s, n), a, n), y)
                    if balanced:
                        masks.add(b)
                    cases += 1
            equal(len({len(masks) for masks in seen}), 1)
            histogram = Counter(mask for masks in seen for mask in masks)
            require(
                (max(histogram.values(), default=0) << (n * n))
                >= len(seen) * len(seen[0])
            )
    print(f"{cases:,} reconstructions from fixed inputs, schedules and masks")


def spread() -> None:
    """Use all rotations of different, possibly highly correlated, error sets."""
    n = 7
    k = 4
    bound = k * n**4 * n**k
    tests = 0
    for words in ((0, 1, 2, 3), (3, 3, 3, 3), (1, 3, 7, 5), (0, 0, 0, 0)):
        total = sum(w.bit_count() for w in words)
        scores = 0
        for sched in product(range(n), repeat=k):
            rows = tuple(rotate(w, -a, n) for w, a in zip(words, sched, strict=True))
            col = [sum((x >> i) & 1 for x in rows) for i in range(n)]
            equal(sum(col), total)
            scores += sum(abs(n * c - total) for c in col) ** 2
            tests += 1
        require(scores <= bound, words, scores)
    print(f"{tests:,} second moment samples with exact rational centers")


def code_check() -> None:
    """Check an edge code on K3,3 with simultaneous cyclic translation."""

    def bits(w: int, i: int, j: int) -> int:
        return (w >> ((i % 3) * 3 + j % 3)) & 1

    def parity(w: int) -> bool:
        return all(
            sum(bits(w, i, j) for j in range(3)) % 2 == 0
            and sum(bits(w, j, i) for j in range(3)) % 2 == 0
            for i in range(3)
        )

    def encode(w: int) -> int:
        # Every vertex sees all three left vertices, starting at itself.
        out = 0
        for g in range(3):
            view = sum(
                bits(w, g + i, g + j) << (3 * i + j) for i in range(3) for j in range(3)
            )
            out |= sum(((view & h).bit_count() & 1) << h for h in range(512)) << (
                g * 512
            )
        return out

    code = {encode(w) for w in range(512) if parity(w)}
    equal(len(code), 16)
    for x in code:
        for t in range(3):
            require(rotate(x, t * 512, 1536) in code)
        for y in code:
            if x != y:
                equal((x ^ y).bit_count(), 768)
    print("16 edge code words, all 240 ordered distances and 48 rotations checked")


def partial() -> None:
    """Witness a diagonal submatrix on each cut with arbitrary nonzero entries."""
    tests = 0
    for subset in range(1, 1 << 8):
        # Slots of the path are 0 | 0,1 | 1,2 | 2.
        support = [x for x in range(8) if (subset >> x) & 1]
        for cut in range(1, 8):
            left = right = 0
            for i in range(4):
                local = (1 << i | (1 << i) >> 1) & 7
                if cut >> i & 1:
                    left |= local
                else:
                    right |= local
            cross = left & right
            matrix = {(x & left, x & right): (-1) ** x * (1 + 7 * x) for x in support}
            reps = {x & cross: x for x in support}
            require(len(support) <= len(reps) << (3 - cross.bit_count()))
            require(prod(matrix[(x & left, x & right)] for x in reps.values()))
            for a, x in reps.items():
                for b, y in reps.items():
                    equal((x & left, y & right) in matrix, a == b)
            tests += 1
    print(f"{tests:,} cuts of weighted partial matchings")


if __name__ == "__main__":
    partial()
    replay_masks()
    spread()
    code_check()
    addresses()
    adversarial()
