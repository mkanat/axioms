# Check the two sources and the three paths

[The experiment](../paths/which_source.md) ·
[Phase comparison](../paths/one_pair.md) ·
[Two paths](../paths/before_a_reply.md) · [Three paths](../paths/third_path.md)

Run [Pair.lean](Pair.lean) in the Lean project from the space paper, with its
submodule checked out. It verifies the four real differences, equality of
strength ratios given agreement for a nonzero factor, the overlap bound in an
arbitrary complex inner product space, its perfect-contrast consequence and the
algebraic identities for attainment. The interpretation, unitary extension and
many-path argument are in the notes.

```sh
cd space/lean/ReasonSpace
lake env lean ../../../physics/gravity/notes/checks/Pair.lean
```

Use Python 3.11 or later for the two blocks together. The numbers in the first
block come from
[the original scan](https://bpfoundations.org/plans/page1981.pdf#page=3) of Page
and Geilker, the [Bose proposal](https://arxiv.org/abs/1707.06050) and
[CODATA](https://arxiv.org/abs/2409.03787). The binary label has mean zero and
unit root mean square. The printed data give $r=0.97881986$. The permutation
count holds the readings fixed and assumes the order labels are exchangeable. It
doesn't use the continuous null density on p. 982. The signed readings have mean
51.78 cm and standard error 3.62 cm.

For the proposed experiment the last two columns are the predicted contrast and
twice the magnitude of the determinant of the normalized amplitude table. The
rounded numbers give different phases from the rough estimates in the original
proposal. See [the sources and locations](../verification.md#two-sources).

```python
from itertools import combinations
from math import cos, hypot, pi, sin, sqrt, tan
from statistics import mean, stdev

# alpha = A then B. Table in prose on printed p. 981, right column.
order = "aaabbababb"
spot = [-61.3, -63.9, -36.0, 69.2, 36.1, -48.8, 46.4, -45.2, 51.3, 59.6]
s = [-1 if c == "a" else 1 for c in order]
assert sum(s) == 0
signed = [x * y for x, y in zip(s, spot, strict=True)]
r = mean(signed) / sqrt(mean((v - mean(spot)) ** 2 for v in spot))
print(
    "matched, r, mean and SE in cm",
    sum(x > 0 for x in signed),
    r,
    mean(signed),
    stdev(signed) / sqrt(10),
)
print("by order", *[mean(x for v, x in zip(s, spot) if v == u) for u in (-1, 1)])


# Condition on five labels of each kind. Work in tenths of a cm.
def score(negative):
    return sum((-1 if j in negative else 1) * round(10 * x) for j, x in enumerate(spot))


scores = [score(set(q)) for q in combinations(range(10), 5)]
obs = score({i for i, d in enumerate(s) if d == -1})
print(
    "at least as large, two tails, total",
    sum(x >= obs for x in scores),
    sum(abs(x) >= abs(obs) for x in scores),
    len(scores),
)
G = 6.67430e-11
hbar = 6.62607015e-34 / (2 * pi)
L, d, R, M, T = 0.05, 0.0463, 12.83, 1.497, 710.0
a = G * M * (d**-2 - d / hypot(2 * L, d) ** 3)
twist = a / L * (T / (2 * pi)) ** 2
print("angle in radians, shift in cm", twist, 200 * R * tan(2 * twist))


def mutual(m1, m2, hold, d, x):
    z = G * m1 * m2 * hold / hbar
    phis = [z * (1 / r - 1 / d) for r in (d - x, d + x)]
    omega = -sum(phis)
    assert abs(omega + 2 * z * x * x / (d * (d * d - x * x))) < 1.0e-13
    return *phis, omega, abs(cos(omega / 2)), abs(sin(omega / 2))


for gap in (450, 700, 900):
    print(gap, mutual(1.0e-14, 1.0e-14, 2.5, gap * 1.0e-6, 250.0e-6))
```

## Can we attain the limits?

The second block uses NumPy. It checks a construction on a general chord of the
unit disk and the many-path example for two through fourteen paths. In the sign
and exchange example we multiply the density matrix by six before the transpose
to do the eigenvector test with integers. We also check each restriction to two
probe paths.

```python
import numpy as np


def cap(w0, w1):
    if w0 == w1:
        return 1.0
    s = sum(sqrt(max(0.0, 1 - abs(w) ** 2)) for w in (w0, w1))
    return s / hypot(s, abs(w0 - w1))


def chord(w0, w1):
    # Endpoints of the line through two distinct interior points.
    direction = (w1 - w0) / abs(w1 - w0)
    offset = (w0 / direction).imag
    l = sqrt(1 - offset**2)
    ends = direction * np.array([-l + 1j * offset, l + 1j * offset])
    p = (1 + np.real(np.array([w0, w1]) / direction) / l) / 2
    amp = np.sqrt(np.stack([1 - p, p], axis=1))
    assert np.allclose(amp**2 @ ends, [w0, w1])
    assert abs(amp[0] @ amp[1] - cap(w0, w1)) < 1.0e-12
    return amp[0] @ amp[1]


for w0, w1 in [
    (0.6 + 0.48j, 0.6 - 0.48j),
    (0.15 - 0.7j, 0.2 + 0.9j),
    (-0.8, 0.9j),
    (0.0, 1.0),
]:
    print(w0, w1, chord(w0, w1))
assert cap(1.0, 1j) == 0


# Uniform phase steps over n paths. Complex coefficients of the records
# for each setting of the source, probe path and unobserved label.
def step(n, c):
    p = np.full((2, n), (1 - c) / n)
    p[0, 0] += c
    p[1, 1] += c
    angles = np.arange(n)
    F = np.exp(2j * pi / n * np.outer(angles, angles))
    R = np.sqrt(p)[:, None, :] * F[None, :, :]
    for i in range(2):
        gram = R[i].conj() @ R[i].T
        assert np.allclose(
            gram, (1 - c) * np.eye(n) + c * np.outer(F[:, i].conj(), F[:, i])
        )
        fourier = F.conj() @ R[i] / n
        assert np.allclose(np.sum(abs(fourier) ** 2, axis=1), p[i])
    V = (2 * sqrt((1 - c) * (1 + (n - 1) * c)) + (n - 2) * (1 - c)) / n
    assert np.allclose(np.sum(R[0].conj() * R[1], axis=1), V)
    return V


for n in range(2, 15):
    for c in np.arange(21) / 20:
        step(n, c)
c = 0.8
print("pair bound", cap(c, c * np.exp(2j * pi / 3)), "joint", step(3, c))
print("with errors of .01", (2 * sqrt(13.1 * 1.1) + 1.1) / 15)

# State for the source and the three paths, ordered by probe then source.
eye = np.eye(2, dtype=int)
record = np.array([eye, eye[::-1], np.diag([1, -1])])
R = record.transpose(0, 2, 1).reshape(6, 2)
state6 = R @ R.T


def flip_source(matrix, n):
    return matrix.reshape(n, 2, n, 2).transpose(0, 3, 2, 1).reshape(2 * n, 2 * n)


witness = np.array([-1, 0, 0, 1, 1, 0])
flipped = flip_source(state6, 3)
assert np.array_equal(flipped @ witness, -witness)
print("eigenvalues after transpose", np.linalg.eigvalsh(flipped) / 6)
for j, k in combinations(range(3), 2):
    sub = R[[2 * j, 2 * j + 1, 2 * k, 2 * k + 1]]
    assert np.min(np.linalg.eigvalsh(flip_source(sub @ sub.T, 2))) > -1.0e-14
```
