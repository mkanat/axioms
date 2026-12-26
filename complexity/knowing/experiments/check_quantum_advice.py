"""Exact checks of the advice dimension, query and trace-power estimates."""

from __future__ import annotations

from fractions import Fraction as Q
from itertools import product
from math import prod

from .check import equal, require

type Vector = tuple[Q, Q]
type Matrix = tuple[Vector, Vector]
STATES = ((Q(1), Q(0)), (Q(0), Q(1)), (Q(3, 5), Q(4, 5)), (Q(4, 5), Q(-3, 5)))
HALF = Q(1, 2)
DIMENSION = 2


def dot(v: Vector, w: Vector) -> Q:
    """Return a real inner product."""
    return v[0] * w[0] + v[1] * w[1]


def rotate(high: Q, low: Q, v: Vector) -> Matrix:
    """Symmetric matrix with eigenvalues high, low, and top eigenvector v."""
    x, y = v
    off = (high - low) * x * y
    return ((low + (high - low) * x * x, off), (off, low + (high - low) * y * y))


def weights() -> None:
    """Test the measurement weights and erased-row energy on two rotated bases."""
    size = len(STATES)
    transition = [[dot(v, w) ** 2 / 2 for w in STATES] for v in STATES]
    equal([sum(row) for row in transition], [1] * size)
    equal(sum(transition[i][i] for i in range(size)), DIMENSION)
    observables = [rotate(Q(1), Q(-1), v) for v in STATES]
    observables.extend([rotate(Q(1), Q(1), STATES[0]), rotate(Q(-1), Q(-1), STATES[0])])
    # Exact sign correlation of the two-bit Walsh row for each hidden word.
    scores = []
    for x in range(size):
        row = [
            sum(
                (-1) ** ((w & x).bit_count())
                * dot(v, (dot(matrix[0], v), dot(matrix[1], v)))
                for w, v in enumerate(STATES)
            )
            for matrix in observables
        ]
        scores.append(row)

    best = max(sum(selection) ** 2 for selection in product(*scores))
    require(best <= size**3 * DIMENSION, best)
    print("Measurement choices", len(observables) ** size, "maximum squared sum", best)


def trace_power(effect: Matrix, b: int) -> Q:
    """Compute the trace from closed paths without any matrix multiplication."""
    total = Q()
    for indices in product(range(DIMENSION), repeat=b):
        total += prod(effect[indices[j - 1]][indices[j]] for j in range(b))
    return total


def trace_tests() -> None:
    """Check the two cutoffs, including exact ties and mixed coordinates."""
    e = Q(1, 3)
    b = 12
    cases = 0
    for high, low in [
        (HALF, HALF),
        (HALF + e / 2, HALF + e / 2),
        (Q(3, 4), Q(1, 3)),
        (HALF + e, Q()),
        (Q(11, 12), Q(1, 4)),
        (Q(1), Q()),
    ]:
        effect = rotate(high, low, STATES[2])
        trace = trace_power(effect, b)
        equal(trace, high**b + low**b)
        passed = trace > DIMENSION * (HALF + e / 2) ** b
        require(high <= HALF + e or passed)
        require(not passed or high > HALF + e / 2)
        cases += 1
    print("Exact trace comparisons", cases, "paths per comparison", DIMENSION**b)


def probing() -> None:
    """Resolve one mark in two blocks. Advice specifies a superposition of blocks."""
    cases = 0
    for n in [4, 16, 64, 256]:
        for left in [Q(1), Q(3, 5), Q(4, 5)]:
            # In each possible world the true block starts with amplitude left.
            # Its entries use units of 1/sqrt(n). The other block stays uniform.
            a = b = left
            for rounds in range(9):
                equal(a * a + (n - 1) * b * b, n * left * left)
                mean = (a + (n - 1) * b) / n
                # Test the orthogonal complement of the uniform vectors.
                change = left * left - mean * mean
                total = DIMENSION * n * change
                require(0 <= total <= 4 * DIMENSION * rounds**2)
                if rounds == 1:
                    equal(total, 4 * DIMENSION * left * left * (1 - Q(1, n)))
                after = (-a + (n - 1) * b) / n
                a, b = 2 * after + a, 2 * after - b
                cases += 1
    print("Hidden block and query comparisons", cases)


if __name__ == "__main__":
    weights()
    trace_tests()
    probing()
