# Check the two sources and the three paths

> **[Traditional physics and experiments](../README.md)** · The calculation
> assumes quantum overlaps and a shared phase for the sources.

[The experiment](../paths/which_source.md) ·
[Phase comparison](../paths/one_pair.md) ·
[Two paths](../paths/before_a_reply.md) · [Three paths](../paths/third_path.md)
· [Two-way messages](two_messages.md)

Run [Pair.lean](../../checks/Pair.lean) in the Lean project from the space
paper, with its submodule checked out. It verifies the four real differences,
equality of strength ratios given agreement for a nonzero factor, the overlap
bound in an arbitrary complex inner product space, its perfect-contrast
consequence and the algebraic identities for attainment. The interpretation,
unitary extension and many-path argument are in the notes.

```sh
cd space/lean/ReasonSpace
lake env lean ../../../physics/gravity/notes/checks/Pair.lean
```

Use Python 3.11 or later for the three blocks together. The numbers in the first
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

## Can we give all paths records?

Use the
[difference and average phase](../paths/before_a_reply.md#what-could-keep-the-record)
with response matrix $R$. Assume that contrast depends only on the difference
$u$ of the two lists and is twice differentiable near zero. Here is one way of
obtaining the proposed exponential. Require $V(0)=1$ and $V(u)=V(u/\sqrt2)^2$.
This split leaves the squared amplitudes adding to their old value. It concerns
two independent components of **one** record. Making a new independent record on
each tick is a [different proposal](../paths/a_fresh_copy.md).

$V$ is positive near zero and therefore everywhere by the split. The even
function $-\log V(u)$ has leading expansion $u^{\mathsf T}Nu/2+o(|u|^2)$.
Evaluate at $u/\sqrt{2^n}$ and multiply by $2^n$. The remainder tends to zero
and the answer stays unchanged. This gives the exponential exactly.

Put $F=(R-R^{\mathsf T})/2$ and $G=N-iF$. If $m(x)$ is the unit record for path
$x$, the overlap has to be

$$
\langle m(x),m(y)\rangle
=\overline{f(x)}f(y)\exp(x^{\mathsf T}Gy),\qquad
f(x)=\exp\left(\frac{i x^{\mathsf T}Rx-x^{\mathsf T}Nx}{2}\right).
$$

Expand the exponent to check the sign. The second record has phase $\phi(x,y)$
relative to the first. The matrix $G$ has to be positive semidefinite. Remove
the nonzero factors $f$ by dividing each record by its factor. Take differences
between the resulting vectors at $\epsilon e_i$ and at zero and divide by
$\epsilon$, where $e_i$ is a coordinate vector. Their overlap table has entries

$$
\frac{\exp(\epsilon^2 G_{ij})-1}{\epsilon^2}\longrightarrow G_{ij}.
$$

The limit keeps the nonnegative squared lengths of all combinations. Even
without the exponential proposal the same test applies to the mixed second
derivatives at zero for smooth overlaps after removing the individual phases.

Conversely if $G$ passes, write $x^{\mathsf T}Gy$ as the overlap of two vectors.
Its $k$th power is the overlap of $k$ tensor copies. Each term of the
exponential series gives a positive semidefinite table and so does the sum.
Restore $f$. The diagonal entries are one. For any particular finite table,
ordinary matrix factorization now gives finite vectors of records. The series
was a proof. It doesn't by itself decide every exact comparison with an
exponential.

### Can we choose the cheapest table?

For a fixed finite list of unit changes, minimize the sum of diagonal entries of
$N$. Write $K=-iF$. Both $N+K$ and its conjugate $N-K$ must be positive
semidefinite. In an orthonormal eigenbasis of $K$, each diagonal entry of $N$
must be at least the absolute value of the corresponding eigenvalue. Thus

$$
N=|K|=\sqrt{-F^2},\qquad G=2K_+
$$

attains the minimum, with $K_+$ retaining just the positive eigenvalues. This
$N$ is real. Equality forces each basis vector to be killed by one of $N+K$ or
$N-K$ since its squared length there is zero. So the minimum is unique for this
list and these units.

Compare [Sorkin's construction](https://arxiv.org/abs/1107.0698). The example
with $R_{BA}=2$ shows that taking this minimum anew on longer lists can change
earlier entries. A prescription for the whole experiment also has to say which
alternatives were available when A was read.

## Which waves can keep a record?

Use the signal gap and tick with energy in phase units. For two real, smooth
source changes $X,Y$ of bounded duration and extent, use the
[weak response](../field/the_whole_step.md) of $X$ to $Y$,

$$
R(X,Y)=\chi\int X^{ab}\mathcal P
(2Y_{ab}-\eta_{ab}\operatorname{tr}Y)\,dt\,d^3x .
$$

This is half the contraction with the change of the comparison, as in
[the work calculation](../waves/wave_power.md#the-work-done-by-changing-the-comparison).
Require conservation for each change including its supporting apparatus. Use
$\eta$ of signature $(-,+,+,+)$.

For a unit direction $n$ and $q>0$, put

$$
\tilde X(q,n)=\int e^{iq(t-n\cdot x)}X(t,x)\,dt\,d^3x .
$$

Use the same waves for every list. The positive-frequency prescription is

$$
G(X,Y)=\frac{\chi}{4\pi^2}
\int_0^\infty q\,dq\int d\Omega\,
\left[2\overline{\tilde X^{ab}}\tilde Y_{ab}
-\overline{\operatorname{tr}\tilde X}\operatorname{tr}\tilde Y\right].
$$

Here $G$ names the overlap matrix, while $G$ in formulas with SI units denotes
the gravitational constant. Three checks fix the meaning of this expression.

1. **Sign.** Write $s$ for the difference of the dates, $r$ for the separation.
   Integrating over directions gives $4\pi\sin(qr)/(qr)$. In the imaginary part
   we are left with $-\int_0^\infty\sin(qs)\sin(qr)\,dq/(\pi r)$. This gives
   $-[\delta(s-r)-\delta(s+r)]/(2r)$ when integrated against the smooth records.
   To check this, insert $e^{-\epsilon q}$, use the difference of two cosines
   and let $\epsilon/[\pi(\epsilon^2+t^2)]$ concentrate at $t=0$. The result is
   exactly $-F$. Taking the other sign would interchange the source and
   receiver.
2. **Positive lengths.** Choose direction three along $n$. Conservation gives
   $\tilde X^{0a}=\tilde X^{3a}$, and likewise for $Y$. All those terms cancel
   in the bracket. The remaining terms are the products of the two lists
   $(\tilde X^{11}-\tilde X^{22},2\tilde X^{12})$ and
   $(\tilde Y^{11}-\tilde Y^{22},2\tilde Y^{12})$ with the first list
   conjugated. The bracket is twice the product of the transverse trace-free
   arrays. For $\chi\ge0$ this is a table of inner products.
3. **Normalization.** At a distant radius $r$, the transverse trace-free wave
   has transform $4\chi e^{iqr}\tilde X^{\mathrm{TT}}/r$. Substitute into the
   [outgoing power](../waves/wave_power.md) and integrate over the whole burst.
   For real functions Parseval gives $1/\pi$ for the frequency integral over
   $q>0$. Thus

$$
dE_X(q)=\frac{\chi q^2\,dq}{2\pi^2}
\int |\tilde X^{\mathrm{TT}}|^2\,d\Omega,\qquad
G(X,X)=\int_0^\infty\frac{dE_X(q)}q.
$$

Use $X$ equal to the difference of the sources. The loss exponent is $G(X,X)/2$.
This reproduces the [vacuum prescription](https://arxiv.org/abs/2607.20867). No
point source switched on and off in isolation meets the smoothness and
conservation assumptions. The result allows a
[test with the cesium data](minute.md#how-much-can-separating-two-waves-change-the-contrast)
under further assumptions about the motion.

[A finite wave record](wave_records.md) gives a least loss for every duration
with the chosen orbital response and shift symmetry.

## Can the first arrival carry the whole phase?

Test another proposal. A change qualifies at the
[first mark it reaches](../../rules/one_moving_step.md#a-reading-at-a-mark-or-a-change-during-a-step).
Could we assign the whole effect to the receiving step **starting** at that
mark? For lag $\ell\ge1$ between starts, the weight at distance $r$ would be one
for $\ell-1<r\le\ell$ and zero elsewhere. The alternative uses the share
$\max(0,1-|\ell-r|)$.

First test a single spatial pattern of wave number $q>0$. The spatial comparison
with weight $w_\ell(r)/r$ gives $4\pi\int_0^\infty w_\ell(r)\sin(qr)\,dr/q$ by
the [spherical average](../../rules/how_the_change_spreads.md). The two results
are

$$
\begin{aligned}
H_\ell^{\mathrm{mark}}&=\frac{4\pi}{q^2}
[\cos((\ell-1)q)-\cos(\ell q)],\\
H_\ell^{\mathrm{step}}&=\frac{4\pi}{q}
\left(\frac{\sin(q/2)}{q/2}\right)^2\sin(\ell q).
\end{aligned}
$$

Responses at negative lags vanish. Lag zero cancels in $R-R^{\mathsf T}$ for
this one pattern. So **half of minus the displayed answer** must be the
imaginary part of the overlap between the later and earlier unit changes. With
the whole step, write $H_\ell=C\sin(\ell q)$. The records $\sqrt{C/2}\,e^{ijq}$
at successive marks $j$ work. These are vectors for the mixed derivatives at
zero, before forming the exponential.

For the first proposal set $q=\pi$. Change the sign of every second record. Now
the imaginary part between **every** later and earlier record has the same
positive value $c=4/\pi$. Could all the records have length at most some finite
$L$? Average each consecutive block of records. For two consecutive block
averages $u,v$ in time order,

$$
c=|\operatorname{Im}\langle v-u,u\rangle|
\le L\|v-u\|,\qquad
\left\|\frac{u+v}{2}\right\|^2
=\frac{\|u\|^2+\|v\|^2}{2}-\frac{\|u-v\|^2}{4}.
$$

Each doubling knocks at least $c^2/(4L^2)$ off the upper bound on squared
lengths. After more than $4L^4/c^2$ doublings the bound would be negative. This
is a contradiction on a finite list. Charging the step **ending** at the mark
instead shifts the first formula by one lag. It reverses the sign in this
example and has the same problem.

### Does that depend on an infinite plane wave?

Here are conditions under which the same problem occurs for localized patterns
in the smooth spatial model. Suppose we allow independent changes of stress on
each step. Take the spatial stress with Fourier entries $u_i u_j \hat f(k)$
where $u=(k_2,-k_1,0)$, and zero changes of momentum and energy densities. Its
divergence vanishes. This is a signed change between sources. The tensor
contraction in the response gives the nonnegative weight $|u|^4|\hat f|^2$.

Take a smooth real pulse with Fourier support in a bounded band $0<|k|<\pi$,
separated from the endpoints. It can decay rapidly in space. Assume that the
cost of each such test is translation invariant in space and time, with a fixed
nonnegative spectral weight giving a finite cost for the pulse. Allow the same
tests on the two patterns obtained by multiplying $\hat f$ by $\cos(j|k|)$ and
$\sin(j|k|)$ at mark $j$. These assumptions about available stresses and the
spatial spectrum are additional ones.

Take the direct sum of the two record vectors. Their squared lengths add to the
same value at every $j$. For a pair of marks the two products add to the
original spectral weight times $\cos(\ell q)$, $q=|k|$. Under this weighting the
bracket for the mark prescription becomes

$$
(\cos q-1)\cos^2(\ell q)+\sin q\sin(\ell q)\cos(\ell q).
$$

After integration over the band only $(\cos q-1)/2$ survives at large lag. The
oscillating parts tend to zero by integration by parts in $q$. Thus for a
nontrivial pulse the imaginary parts again have one sign and are bounded away
from zero at all sufficiently large lags. Space our tests that many marks apart
and repeat the block argument.

So sampling the beginning or end alone fails as a **phase Rule** with bounded
records in this class. The yes or no arrival test remains useful for a reading
at a given mark. We haven't established that all these stress patterns can be
made of physical Collections.

## Try three choices

Run after the two blocks above. We test the minimum on finite lists and the
response at various spatial frequencies. The frequency test drops the positive
prefactors in the two formulas. A pure sine obeys $H_2=2\cos(q)H_1$. The
discrepancy for the mark calculation is $1-\cos q$.

```python
def least(R):
    # Hermitian matrix K with eigenvalues in opposite pairs.
    K = -0.5j * (R - R.T)
    values, vectors = np.linalg.eigh(K)
    N = ((vectors * np.abs(values)) @ vectors.conj().T).real
    return N, K


def overlaps(x, R, N):
    skew = (R - R.T) / 2
    D = x[None, :, :] - x[:, None, :]
    S = (x[None, :, :] + x[:, None, :]) / 2
    loss = np.einsum("ija,ab,ijb->ij", D, N, D) / 2
    angle = np.einsum("ija,ab,ijb->ij", D, R, S)
    product = np.exp(1j * angle - loss)
    self_angle = ((x @ R) * x).sum(axis=1) / 2
    real_scale = ((x @ N) * x).sum(axis=1) / 2
    factor = np.exp(1j * self_angle - real_scale)
    expanded = (
        factor.conj()[:, None] * np.exp(x @ (N - 1j * skew) @ x.T) * factor[None, :]
    )
    assert np.max(abs(product - expanded)) < 1e-12
    return product


R = np.array([[0.0, 0.0], [2.0, 0.0]])
N, K = least(R)
assert np.max(abs(N - np.eye(2))) < 1e-14
assert least(R[:1, :1])[0][0, 0] == 0.0
x = 0.1 * np.array([[0, 0], [1, 0], [0, 1], [1, 1]])
for scale in [0.5, 1.0, 2.0]:
    H = overlaps(x, R, scale * N)
    assert abs(H[0, 1] - H[2, 3]) < 1e-15
    assert abs(H[1, 3] / H[0, 2] - np.exp(0.02j)) < 1e-15
    eig = np.linalg.eigvalsh(H[:3, :3])
    print("cost, three-path eigenvalues", scale, eig)
    assert (eig[0] < -1e-5) == (scale < 1)

# One spatial frequency. Remove positive constants from the responses.
for q in (1.0, 2.5, pi, 3.7, 2 * pi):
    lag = np.subtract.outer(np.arange(15), np.arange(15))
    sharp = np.where(
        lag > 0,
        cos(q) * np.cos(q * lag) + sin(q) * np.sin(q * lag) - np.cos(q * lag),
        0.0,
    )
    whole = np.where(lag > 0, np.sin(q * lag), 0.0)
    records = np.exp(1j * q * np.arange(len(lag))) / sqrt(2)
    G = np.outer(records.conj(), records)
    assert abs(G.imag + (whole - whole.T) / 2).max() < 1e-13
    residual = sharp[2, 0] - 2 * cos(q) * sharp[1, 0]
    assert abs(residual - (1 - cos(q))) < 1e-13
    assert abs(whole[2, 0] - 2 * cos(q) * whole[1, 0]) < 1e-13
    if q == pi:
        unit = least(sharp)[0]
        print("cost for fifteen sharp probes", np.trace(unit) / len(unit))
        assert np.max(abs(whole)) < 1e-13
```
