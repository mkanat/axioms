"""Check single positions, hidden parity scores, exact biases and row relations."""

from __future__ import annotations

import argparse
import random
from itertools import combinations, product

from . import feedback
from .check import equal, require


def _scan(m: int, k: int, p: int, state: int) -> int:
    """Use a sliding register instead of powers of matrices."""
    sheet = 0
    for i in range(m):
        sheet |= (state & 1) << i
        high = (p & state).bit_count() & 1
        state = (state >> 1) | (high << (k - 1))
    return sheet


def _addresses(*, slow: bool) -> int:
    count = 0
    for k in range(1, 6 if slow else 4):
        for p, seed in product(range(1 << k), repeat=2):
            label = p | (seed << k)
            length = min(1 << (2 * k), 5 * k + 2)
            equal(feedback.sheet(length, k, label), _scan(length, k, p, seed))
            count += length
    # A rotation with period k at addresses too large for a serial check.
    for k in [*range(1, 9), 32, 80, 256]:
        j = (1 << (2 * k)) - 1
        equal(feedback.row(k, 1, j), 1 << (j % k))
    return count + 11


def _field_product(u: int, v: int, modulus: int) -> int:
    z = 0
    while v:
        if v & 1:
            z ^= u
        v >>= 1
        u <<= 1
        if u.bit_length() == modulus.bit_length():
            u ^= modulus
    return z


def _family(m: int, modulus: int) -> int:
    """Use powers in the field directly and recover a feedback word separately."""
    k = modulus.bit_length() - 1
    size = 1 << k
    elements = range(size)
    votes = [0] * (1 << m)
    for a in elements:
        require(
            {_field_product(a, y, modulus) for y in elements}
            == (set(elements) if a else {0})
        )
        powers = [1]
        for _ in range(max(m, k)):
            powers.append(_field_product(powers[-1], a, modulus))
        words = [
            sum(((v & y).bit_count() & 1) << i for i, v in enumerate(powers[:m]))
            for y in elements
        ]
        # These sheets arise as linear observations of one binary recurrence.
        require(
            any(
                all(_scan(m, k, p, w & (size - 1)) == w for w in words)
                for p in elements
            )
        )
        for word in words:
            votes[word] += 1
    # Start again with no supplied modulus. Check one coefficient word
    # per element against the first cycle, independently of its ordering.
    base = feedback.full_cycle(k)
    cycle = [feedback.row(k, base, i) for i in range(size - 1)]
    equal(sorted(cycle), list(range(1, size)))
    for d, a in enumerate([0, *cycle]):
        relation = feedback.coefficients(k, base, d)
        x = 1
        total = 0
        for i in range(k):
            if (relation >> i) & 1:
                total ^= x
            x = _field_product(x, a, size | base)
        equal(x, total)
    samples = feedback.samples(m, k)
    independent = [0] * (1 << m)
    for word in samples:
        independent[word] += 1
    # If the element has degree below k, some initial bits of the recurrence
    # are free. Pointwise histograms can differ from direct field sampling.
    equal(sum(independent), size * size)
    _imbalance(m, independent, size)
    return _imbalance(m, votes, size)


def _imbalance(m: int, votes: list[int], size: int) -> int:
    # Transform the histogram in place into sums for all parity signs.
    for j in range(m):
        for i in range(1 << m):
            if i & (1 << j):
                continue
            other = i | (1 << j)
            votes[i], votes[other] = votes[i] + votes[other], votes[i] - votes[other]
    equal(votes[0], size * size)
    for s in range(1, 1 << m):
        require(0 <= votes[s] <= (s.bit_length() - 1) * size)
    return max(votes[1:])


def _all_choices(k: int, m: int) -> int:
    """Try every legal base and every legal choice of feedback words."""
    size = 1 << k
    count = 0
    scans = [[_scan(m, k, p, y) for y in range(size)] for p in range(size)]
    for base in range(size):
        if (
            feedback.row(k, base, size - 1) != 1
            or len({feedback.row(k, base, j) for j in range(size - 1)}) != size - 1
        ):
            continue
        choices: list[list[int]] = []
        for a in range(size):
            valid = []
            for p in range(size):
                x = 1
                total = 0
                for i in range(k):
                    if (p >> i) & 1:
                        total ^= x
                    x = _field_product(x, a, size | base)
                if x == total:
                    valid.append(p)
            require(bool(valid))
            choices.append(valid)
        for assignment in product(*choices):
            votes = [0] * (1 << m)
            for p in assignment:
                for word in scans[p]:
                    votes[word] += 1
            _imbalance(m, votes, size)
            count += 1
    require(count > 0)
    return count


def _score(terms: tuple[tuple[int, int], ...], x: int) -> int:
    return sum(-w if (s & x).bit_count() & 1 else w for s, w in terms)


def _hidden(*, slow: bool) -> tuple[int, int]:
    count = ties = 0
    rng = random.Random(701314)  # ruff: ignore[suspicious-non-cryptographic-random-usage] — reproducible tests
    for m in range(2, 6 if slow else 4):
        for a, b in combinations(range(1, 1 << m), 2):
            # Each case has ties, and each tie is an allowed true sheet.
            w = 1 if rng.getrandbits(1) else -1
            terms = ((a, w), (b, -w))
            label = feedback.choose(m, 2, lambda x, t=terms: _score(t, x) >= 0)
            rejected = feedback.sheet(m, feedback.width(m, 2), label)
            require(_score(terms, rejected) < 0)
            for sheet in range(1 << m):
                if _score(terms, sheet) == 0:
                    require(sheet != rejected)
                    ties += 1
            count += 1
    for _ in range(96 if slow else 8):
        m = rng.randrange(5, 11)
        terms = tuple(
            (a, rng.choice((-1, 1)) * rng.randrange(1, 1 << 96))
            for a in rng.sample(range(1, 1 << m), 5)
        )
        label = feedback.choose(m, len(terms), lambda x, t=terms: _score(t, x) >= 0)
        require(
            _score(terms, feedback.sheet(m, feedback.width(m, len(terms)), label)) < 0
        )
        count += 1
    equal(feedback.choose(0, 0, lambda _: True), 0)
    return count, ties


def _relations(*, slow: bool) -> int:
    count = 0
    for d in range(4 if slow else 3):
        for rows in product(range(1 << d), repeat=d + 1):
            support = feedback.dependence(rows, d)
            require(0 < support < 1 << (d + 1))
            for w in range(1 << d):
                sheet = sum(((v & w).bit_count() & 1) << i for i, v in enumerate(rows))
                equal((sheet & support).bit_count() % 2, 0)
            count += 1
    return count


def main() -> None:
    """Run finite checks, using --slow for the larger enumerations."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--slow", action="store_true")
    slow = parser.parse_args().slow
    equal(feedback.balanced(0, 2), [0] * 4)
    for modulus in [3, 7, 11]:
        _family(5, modulus)
    choices = sum(_all_choices(k, 6) for k in range(1, 5 if slow else 4))
    print("Full cycles and legal simultaneous coefficient choices", choices)
    for m, b in [(1, 2), (3, 4), (6, 2), (7, 5)]:
        family = feedback.balanced(m, b)
        require(len(family) < 4 * ((b + 1) * m + 2) ** 2)
        for s in range(1, 1 << m):
            bias = sum((-1) ** ((x & s).bit_count() % 2) for x in family)
            require(b * abs(bias) <= len(family))
    print("Uniform construction passed on all 198 nonempty parities")
    print("Individual positions checked", _addresses(slow=slow))
    print("Maximum sign imbalance over 255 parities on 256 sheets", _family(8, 0b10011))
    if slow:
        print(
            "Maximum sign imbalance over 1023 parities on 1024 sheets",
            _family(10, 0b100101),
        )
    count, ties = _hidden(slow=slow)
    print("Hidden score tests", count, "accepted ties", ties)
    print("Binary tables checked for every hidden weight vector", _relations(slow=slow))


if __name__ == "__main__":
    main()
