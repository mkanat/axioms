"""Exact checks of the affine advice codes and the adversarial trace test."""

from __future__ import annotations

from fractions import Fraction
from itertools import combinations, product, starmap

from .check import equal, require

# Each number is the exponent of i, in computational basis order.
PHASES = (
    (0, 0, 0, 0, 0, 0, 0, 0),
    (0, 1, 0, 3, 0, 1, 2, 1),
    (0, 0, 1, 1, 0, 2, 3, 1),
    (0, 3, 3, 0, 2, 3, 1, 0),
    (0, 2, 2, 2, 1, 1, 3, 1),
    (0, 1, 0, 1, 1, 0, 3, 2),
    (0, 0, 3, 1, 1, 1, 2, 0),
    (0, 1, 3, 0, 3, 0, 2, 3),
)
DIM = 8
type Z = tuple[int, int]  # a + i b
ONE: Z = (1, 0)
ZERO: Z = (0, 0)
PHASE: tuple[Z, ...] = (ONE, (0, 1), (-1, 0), (0, -1))
type Vector = tuple[Z, ...]
type Matrix = tuple[Vector, ...]


def chi(u: int, v: int) -> int:
    """Evaluate a binary character, with the lowest bit first."""
    return 1 - 2 * ((u & v).bit_count() % 2)


def switch(v: int) -> int:
    """Exchange the upper two bits of a three-bit word."""
    return (v & 1) | ((v & 2) << 1) | ((v & 4) >> 1)


def conj(c: Z) -> Z:
    """Conjugate a Gaussian integer."""
    return c[0], -c[1]


def scale(c: Z, t: int) -> Z:
    """Multiply a Gaussian integer by an integer."""
    return c[0] * t, c[1] * t


def times(a: Z, b: Z) -> Z:
    """Multiply two Gaussian integers."""
    return a[0] * b[0] - a[1] * b[1], a[0] * b[1] + a[1] * b[0]


def dot(row: Vector, col: Vector) -> Z:
    """Pair a row and column without conjugation."""
    u = v = 0
    for (a, b), (c, d) in zip(row, col, strict=True):
        u += a * c - b * d
        v += a * d + b * c
    return u, v


def mv(matrix: Matrix, vec: Vector) -> Vector:
    """Apply a matrix to a column vector."""
    return tuple(dot(row, vec) for row in matrix)


def inner(left: Vector, right: Vector) -> Z:
    """Compute a Hermitian inner product."""
    return dot(tuple(map(conj, left)), right)


def state(label: int, word: int) -> Vector:
    """Unnormalized amplitudes. Their squared norm is eight or one."""
    if label == DIM:
        return tuple(ONE if b == switch(word) else ZERO for b in range(DIM))
    return tuple(scale(PHASE[k], chi(word, b)) for b, k in enumerate(PHASES[label]))


def coupling(x: int, y: int, b: int) -> Z:
    """Return the coefficient sent from b to b xor x, before dividing by three."""
    parts = [
        scale(PHASE[(row[b ^ x] - row[b]) % 4], chi(label, y))
        for label, row in enumerate(PHASES)
    ]
    return sum(z[0] for z in parts), sum(z[1] for z in parts)


def observable(x: int, y: int) -> Matrix:
    """Three times the sign observable, in row-major order."""
    cols = []
    for b in range(DIM):
        col = [ZERO] * DIM
        col[b] = (chi(b, switch(x)) * chi(y, DIM), 0)
        col[b ^ x] = coupling(x, y, b)
        cols.append(col)
    return tuple(zip(*cols, strict=True))


def square(matrix: Matrix) -> None:
    """Check every entry of the adjoint and square of a proposed measurement."""
    for j in range(DIM):
        col = tuple(row[j] for row in matrix)
        equal(col, tuple(map(conj, matrix[j])), j)
        equal(mv(matrix, col), tuple((9 if i == j else 0, 0) for i in range(DIM)), j)


def three_qubits() -> None:
    """All 72 targets on all 64 inputs. Everything below is integer arithmetic."""
    inputs = list(product(range(1, 8, 2), range(16)))
    matrices = list(starmap(observable, inputs))
    for matrix in matrices:
        square(matrix)
    labels = list(product(range(9), range(8)))
    vectors = {p: state(*p) for p in labels}
    targets = {p: tuple(chi(p[0], y) * chi(p[1], x) for x, y in inputs) for p in labels}
    for label, word in labels:
        p = label, word
        vec = vectors[p]
        norm = 1 if label == DIM else DIM
        equal(inner(vec, vec), (norm, 0), p)
        for i, other in labels:
            z = inner(vec, vectors[(i, other)])
            if label == i:
                equal(z, (norm if word == other else 0, 0), p, i, other)
            else:
                equal(
                    times(z, conj(z)), (1 if DIM in {i, label} else DIM, 0), p, i, other
                )
            overlap = sum(
                a * b for a, b in zip(targets[p], targets[(i, other)], strict=True)
            )
            equal(
                overlap,
                64
                if p == (i, other)
                else -64
                if label == i and word ^ other == 1
                else 0,
                p,
                i,
                other,
            )
        for inp, matrix, answer in zip(inputs, matrices, targets[p], strict=True):
            # Tr[|v><v| (3A)] = norm^2 times the target sign.
            equal(inner(vec, mv(matrix, vec)), (norm * answer, 0), p, inp)
    print("Three qubits: 64 Hermitian involutions, 72 states, 4,608 exact biases.")


def one_qubit() -> None:
    """Test the four advice states symbolically, keeping sqrt(1/2) formal."""
    for u, v in product((-1, 1), repeat=2):
        # rho=(I + beta*B)/2. The coefficient of beta is B/2.
        a, b, c, d = u, v, v, -u
        equal(
            (a * a + b * c, a * b + b * d, c * a + d * c, c * b + d * d), (2, 0, 0, 2)
        )
        equal(a + d, 0)
        equal((a - d, b + c), (2 * u, 2 * v))
    print("One qubit: four pure density matrices and both Pauli measurements.")


def one_more() -> None:
    """Isolate the ninth basis with a flag and use only the shift on the first eight."""
    checks = 0
    for x, y in product(range(1, 8, 2), range(8)):
        matrix = observable(x, y)
        shift = tuple(
            tuple(z if i != j else ZERO for j, z in enumerate(row))
            for i, row in enumerate(matrix)
        )
        for b in range(DIM):
            col = tuple(row[b] for row in shift)
            equal(mv(shift, col), tuple((8 if i == b else 0, 0) for i in range(DIM)))
        for label, word in product(range(8), repeat=2):
            vec = state(label, word)
            equal(inner(vec, mv(shift, vec)), (8 * chi(label, y) * chi(word, x), 0))
            checks += 1
    print(f"One more qubit: {checks:,} biases with absolute value 1/sqrt(8).")


# A two-by-two Hermitian matrix [[a,x-iy],[x+iy,d]].
type Two = tuple[int, int, int, int]


def radical_nonnegative(a: int, b: int) -> bool:
    """Test whether a + b sqrt(2) is nonnegative."""
    if b >= 0:
        return a >= 0 or 2 * b * b >= a * a
    return a >= 0 and a * a >= 2 * b * b


def trace_rule() -> None:
    """All two-input decoders with readouts among ±I, ±X, ±Y, ±Z.

    Compute the second and third trace moments without diagonalizing.
    Then use the principal minors to bound every mixed state's bias.
    """
    basis: tuple[Two, ...] = ((1, 0, 0, 1), (0, 1, 0, 0), (0, 0, 1, 0), (1, 0, 0, -1))
    choices = (*basis, *((-a, -b, -c, -d) for a, b, c, d in basis))
    denominator = 2
    hits = 0
    for first, second in product(choices, repeat=2):
        total = 0
        found = False
        for u in (-1, 1):
            # This is twice a Fourier coefficient.
            a, x, y, d = (p + u * q for p, q in zip(first, second, strict=True))
            off = x * x + y * y
            square_sum = a * a + d * d + 2 * off
            total += square_sum
            if square_sum > denominator**2:
                continue
            found = True
            cube_sum = a**3 + d**3 + 3 * (a + d) * off
            s = -1 if cube_sum > 0 else 1
            require(radical_nonnegative(-s * a, 1))
            require(radical_nonnegative(-s * d, 1))
            require(radical_nonnegative(2 + a * d - off, -s * (a + d)))
            hits += 1
        require(found)
        equal(total, 8)
    # Trace alone can give the wrong orientation even at zero trace.
    diag = 3, -2, -1
    equal(sum(diag), 0)
    require(sum(x * x for x in diag) <= 4**2 < 2 * max(diag) ** 2)
    require(sum(x**3 for x in diag) > 0)
    print(f"Trace test: {len(choices) ** 2} decoders, {hits} admissible slopes.")


def nine_characters() -> None:
    """Enumerate nine distinct signed characters up to an affine basis change.

    Multiplication by a common signed character puts +1 in the list.
    Choose a linear basis of r remaining slopes. In those coordinates translate
    the input to make all r basis signs positive. Unused coordinates disappear.
    """
    maxima = []
    cases = 0
    for r in range(4, 9):
        inputs = range(1 << r)
        extras = [z for z in inputs if z.bit_count() > 1]
        characters = {z: [chi(z, x) for x in inputs] for z in extras}
        initial = [1 + r - 2 * x.bit_count() for x in inputs]
        best = 0
        for tail in combinations(extras, 8 - r):
            for signs in product((-1, 1), repeat=len(tail)):
                row = initial
                for z, s in zip(tail, signs, strict=True):
                    row = [a + s * b for a, b in zip(row, characters[z], strict=True)]
                best = max(best, sum(map(abs, row)))
                cases += 1
        maxima.append(Fraction(best, len(inputs)))
    equal(
        maxima,
        [
            Fraction(11, 4),
            Fraction(21, 8),
            Fraction(41, 16),
            Fraction(5, 2),
            Fraction(315, 128),
        ],
    )
    print(
        f"Classical advice: {cases:,} normalized cases, max mean absolute sum {max(maxima)}."
    )


def main() -> None:
    """Run all exact finite checks."""
    one_qubit()
    trace_rule()
    three_qubits()
    one_more()
    nine_characters()


if __name__ == "__main__":
    main()
