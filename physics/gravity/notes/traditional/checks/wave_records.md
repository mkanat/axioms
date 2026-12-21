# What can the outgoing wave keep at a mark?

> **[Traditional physics and experiments](../README.md)** · The overlap model
> for outgoing waves uses quantum alternatives and an assumed emission law.

[The proposed Rule](../paths/before_a_reply.md#what-can-one-new-mark-add) ·
[The orbit](reaction.md) ·
[The cesium test](minute.md#compare-the-scans-at-any-common-frequency)

We need a table of overlaps that makes sense for every collection of
alternatives. We also need to be able to stop at any mark. Optimizing a new
table for each length of experiment
[can change an earlier answer](pair.md#can-we-choose-the-cheapest-table).

Here we construct one table for a slow, compact source using the same finite
differences as in the orbital calculation. Three choices do the work.

1. Use the proposed response to the outgoing quadrupole wave, with the midpoint
   for a change across one step.
2. Test arbitrary signed pulse lists. Use the
   [difference and average phase and quadratic loss](pair.md#can-we-give-all-paths-records)
   with the same weights after any shift in the starting date.
3. Give up as little contrast as the first two choices allow.

The answer will work for every finite duration. We use integrals to prove this.
The update itself uses sums over the pulses that already exist.

## Which pulse?

Put the origin at the center of inertia. Use one reference light step for
distance. With $b$ denoting each body's rest energy in radians per tick, use

$$
Q_j=\sum b\left(xx^{\mathsf T}-\tfrac13 |x|^2 I\right)_j,\quad
A_j=Q_j-2Q_{j-1}+Q_{j-2},\quad k=\chi/5.
$$

Include the apparatus and assume the approximation by slow bodies is adequate
for the differences between the alternatives. In the
[quadrupole calculation](../waves/wave_power.md#from-a-source-to-those-two-changes)
the wave at radius $r$ is $2\chi/r$ times the transverse trace-free part of $A$.
For example, a wave along the third axis has the 12 entry of $A$ and the
difference of its 11 and 22 entries, after removing the factor. The three axis
directions suffice to recover the whole trace-free table. This describes which
information we use in an outgoing shell. We assume the alternatives and this
information still exist coherently. Measuring which path sent the pulse would
change the experiment.

Use the full weighted $Q$ here. In [the orbit](reaction.md) we divided $Q$ and
the energies by the reduced inertia. That accounts for the extra factor of
reduced inertia in the coefficient there.

## What response does the work require?

For a list $Y$ write $\delta Y_j=Y_{j+1}-2Y_j+Y_{j-1}$ and $U_j=Y_{j+1}-Y_j$.
Our proposed energy emitted is
$k\sum_j |\delta U_j|^2=k\sum_j|A_j(Y)-A_{j-1}(Y)|^2$. We used the response
$-k\delta^2 U_j$ against a displacement of the shape. Test it against another
shape $X$ averaged over that step.

$$
\begin{aligned}
P(X,Y)&=-k\sum_j\frac{X_{j+1}+X_j}{2}:\delta^2 U_j\\
&=\frac{k}{2}\sum_j A_j(X):[A_{j-1}(Y)-A_{j+1}(Y)].
\end{aligned}
$$

To get the second line move one $\delta$ to the other factor, and shift the
index on half of the terms. Use lists of finite support with the ends included.
The answer changes sign on interchanging $X$ and $Y$. This step uses the chosen
midpoint. Work alone would not fix all phases.

Call the two pulse lists $x=A(X)$ and $y=A(Y)$. Choose a bilinear response
$x^{\mathsf T} R y$ whose antisymmetric part is $P$. Let a pulse respond only to
earlier and current pulses. The earlier coefficients are then fixed. Put the
current coefficient at the value that cancels the response to a steady input.
Take the same scalar response on every independent component. This gives

$$
(R y)_j=k(y_{j-1}-y_j).
$$

The symmetric part contributes $-(k/2)\sum_j(x_j-x_{j-1}):(y_j-y_{j-1})$ on
completed lists. This part gives individual phases and cancels from the
positivity test. Writing $d=y-x$ and $m=(x+y)/2$, the phase $d^{\mathsf T}Rm$
needs only $d_j$ and the current and preceding $m$ for its next term. The
ordering is in **emitted pulses**. This doesn't give a new position equation for
the individual bodies or describe how two remote apparatuses exchange the steady
pull.

## One least cost for every duration

The exponent of the contrast loss is $L=d^{\mathsf T}Nd/2$ for a real symmetric
$N$. The [test for all overlaps](pair.md#can-we-give-all-paths-records) is that
the following matrix be positive semidefinite on every finite list,

$$
G=N-\tfrac i2(R-R^{\mathsf T}).
$$

Its conjugate must pass too. Try this $N$, with the same weights separately on
each component. Put $s=j-i$.

$$
N_{ij}=\frac{k}{\pi}\int_0^\pi\sin\theta\cos(s\theta)\,d\theta
=\begin{cases}
2k/[\pi(1-s^2)]& s\ \text{even},\\
0 & s\ \text{odd}.
\end{cases}
$$

The product of two sines integrates to zero here except for $s=\pm1$, when it
gives $\pm\pi/2$. Consequently

$$
G_{ij}=\frac{k}{\pi}\int_0^\pi\sin\theta\,e^{is\theta}\,d\theta.
$$

Its quadratic form integrates a squared length with positive weight for $k>0$.
It is strictly positive for a nonzero finite vector. A nonzero polynomial can't
vanish on an entire arc. This also explains the odd delays. At separation one
the overlap in $G$ is purely imaginary.

**Why can't a different choice cost less on just one pulse pattern?** Take any
other real table $B$ that passes and depends only on the lag. Use $n$
consecutive marks. Insert the same complex vector $v$ on each mark, multiplied
on mark $j$ by $e^{ij\theta}/\sqrt n$. Define

$$
B_n(\theta)=\sum_{|s|<n}(1-|s|/n) B_s e^{is\theta}
$$

where $B_s$ is the block at lag $s$. The two signs of the imaginary part give

$$
v^*B_n(\theta)v\ge(1-1/n) k |\sin\theta|\,|v|^2.
$$

This works for every $\theta$ and $v$. Now take $v$ to be the polynomial
$\sum_j d_j e^{-ij\theta}$ of any **fixed finite** pulse list. Average from
$-\pi$ to $\pi$. On the left only the finitely many lags between its entries
survive. As $n$ grows their weights approach one. On the right the coefficients
of $k|\sin\theta|$ are exactly the $N_{ij}$ above. Therefore

$$
d^{\mathsf T}B d\ge d^{\mathsf T}N d.
$$

No assumption about the sum of the absolute values of all the lags is needed. We
have imposed the same Rule at any starting date and tested lists of unbounded
finite length. A universe with a prescribed last experiment would pose a
different optimization problem.

### What if we discard all the old pulses?

Give a single component its minimum cost $N_{00}=2k/\pi$. Erase all off-diagonal
entries of $N$ while retaining $R$. On just **three** marks the smallest
eigenvalue of $G$ is $k(2/\pi-1/\sqrt2)<0$. The earlier pulse two marks away
already matters. The diagonal choice $N=kI$ would work, at higher cost for a
single pulse. It bounds $k|\sin\theta|$ at every angle. Nothing here forces
Nature to use the minimum.

The exact minimum requires access to arbitrarily old differences. Even a fixed
number of linear sums of the past, updated linearly, cannot suffice in general.
Look at the coefficients coupling earlier even marks to later even marks across
a cut. Up to a common factor they are

$$
\frac{1}{4(i+j+1)^2-1}
=\frac12\int_0^1 (1-t^2)t^{2i}t^{2j}\,dt,\qquad i,j\ge0.
$$

Every square starting at $i=j=0$ has full rank by the same polynomial argument.
A fixed number of linear sums would bound that rank. Retaining the finite wave
train available at a given present works. This reasoning doesn't bound nonlinear
encodings in Similarity relations.

### Does it count the same waves as the smooth formula?

Use angle $\theta$ per tick and write $\hat A(\theta)=\sum_j A_j e^{ij\theta}$.
With measure $d\theta/(2\pi)$ on $[-\pi,\pi]$, the energy and twice the loss of
the difference wave have respective weights on $|\hat A|^2$

$$
4k\sin^2(\theta/2),\qquad k|\sin\theta|.
$$

The ratio is $2|\tan(\theta/2)|$. At small angles this gives $|\theta|$ to
leading order, as required by
[energy per radian of phase advance](pair.md#which-waves-can-keep-a-record). At
angles near $\pi$ the match fails. Alternating pulses can cost little contrast
for a great deal of energy in this model. We have no justification for extending
the slow orbital calculation to such a physical source.

## Can the energy fix the record?

For a completed experiment we can replace the instruction to minimize the loss
by a different physical assumption. Give the outgoing wave positive energy and a
**midpoint Rule for free motion**. Use coherent wave amplitudes. That means
additions to the source add their complex amplitudes, the squared length of the
difference is twice the loss exponent, and a mode's energy is its squared length
times a positive energy per excitation. This is an extra hypothesis about
radiation.

For a single component let $v_j$ be the vector emitted by a unit pulse on mark
$j$, expressed at a common later date. Write $G_{ij}=\langle v_i,v_j\rangle$.
Let $H_{ij}$ use the same sum over components, multiplying each product by its
mode energy $\epsilon$ in radians per tick. For real pulse amounts $a_j$ we
already have an energy from the [work on the orbit](reaction.md#two-balances).
Include the changes from and to zero outside the list.

$$
a^{\mathsf T} H a=k\sum_j (a_j-a_{j-1})^2 .
$$

Thus at lags $0,1,2,\ldots$ the real entries of $H$ are $2k,-k,0,\ldots$.

### One more mark of free motion

An older pulse has rotated for one extra step. Denote the components of $v_j$
and $v_{j+1}$ in one mode by $u$ and $w$. Try the rotation law

$$
w-u=i\epsilon\,\frac{w+u}{2},\qquad
\frac{w}{u}=e^{i\theta}=\frac{2+i\epsilon}{2-i\epsilon},
\qquad\epsilon=2\tan(\theta/2).
$$

Here $0<\theta<\pi$ and the ratio is for $u\ne0$. This is the same midpoint
procedure as for a rotating pair of arrows. Applying the comparison in the other
direction rotates the wave forward from its emission date. Write
$E=\epsilon|u|^2$ for a mode's share of the energy of a single pulse. **Already
two pulses fix the first imaginary entry**

$$
\operatorname{Im}G_{01}=\sum E\frac{\sin\theta}{\epsilon}
=\frac12\sum E(1+\cos\theta)
=\frac{2k-k}{2}=\frac k2.
$$

This agrees with the independently chosen response above.

Using $\epsilon=\theta$ exactly on $0<\theta\le\pi$ would give **more** than
$k/2$ when $k>0$. The inequality $\sin\theta/\theta>(1+\cos\theta)/2$ holds in
the interior, and putting all energy at $\pi$ would give $-2k$ for the cross
term. The two prescriptions agree to leading order at small angles. The strict
inequality concerns the model. We have no measurement resolving the difference.

It also matters whether we know how many whole turns a mode makes per tick. At
any one angle set $b=2\tan(\theta/2)$. There are consecutive energies
$\theta+2\pi n$ and $\theta+2\pi(n+1)$ bracketing $b$, with $n\ge0$. Splitting
the squared amplitude between the two in proportions that average to $b$
reproduces both tables with the usual energy to phase conversion. We see the
same angle on every mark. This construction needs the higher energies to be
available. The tables alone don't say that they are.

### Why a completed experiment has a fixed loss

Take any finite number of marks. Each mode supplies a point at $\theta$ with
weight $E$. The real entries of $H$ give the sums of $E\cos(s\theta)$ for all
lags $s$ on the list. These agree with the integrals of $\cos(s\theta)$ against

$$
\frac{2k}{\pi}(1-\cos\theta)\,d\theta,\qquad 0\le\theta\le\pi .
$$

The cosine recurrence supplies every polynomial in $\cos\theta$ of degree at
most the largest lag. In particular $\sin(s\theta)/\epsilon$ for positive
integer $s$ is such a polynomial of degree $s$. Multiply
$\sin(s\theta)/\sin\theta$ by $(1+\cos\theta)/2$. Thus the imaginary entries of
$G$ agree with the proposed ones at **every** available lag.

Now hold one finite real pulse pattern fixed, with $\sum a_j=0$. This happens
for a shape that starts and ends at rest since the second differences telescope.
The contribution to twice the loss per unit of mode energy is

$$
f(\theta)=\frac{|\sum_j a_j e^{ij\theta}|^2}{2\tan(\theta/2)} .
$$

It extends continuously by zero at both ends. Even a zero-energy constant mode
would cancel for this list. As a continuous function of $\cos\theta$ on a closed
interval it can be approximated uniformly by polynomials. Require that appending
blank marks never change the earlier answer. For every polynomial we can take a
long enough finite extension to know its weighted sum exactly. A uniform error
$\eta$ changes either sum or integral by at most $2k\eta$. Thus $f$ gives the
same answer with the mode sums as with the displayed density. Dividing that
density by $2\tan(\theta/2)$ leaves

$$
\frac{k}{\pi}\sin\theta\,d\theta.
$$

This gives exactly the earlier $G$ in the quadratic form on the completed
pattern. Apply the argument to each independent component. We didn't need to
choose the least loss. We also didn't fix the cost of a constant mode on
unfinished lists by this argument.

### A finite realization

For each length $n$ take the $n$ by $n$ matrix $G$ above and use

$$
H_{ij}=\frac{2k}{\pi}\int_0^\pi(1-\cos\theta)e^{i(j-i)\theta}\,d\theta .
$$

We already know its real part. At lag $s$ the imaginary part is
$2k[J_s-(J_{s-1}+J_{s+1})/2]/\pi$ where $J_s=[1-(-1)^s]/s$ and $J_0=0$. These
are finite formulas. Both matrices are positive definite for $k>0$ by the
polynomial argument. Use $G$ for the inner product and the coordinate vectors as
the pulses. Then $B=G^{-1}H$ is a positive self-adjoint energy operator in this
inner product. For adjacent columns direct multiplication gives

$$
B(v_{j+1}+v_j)=-2i(v_{j+1}-v_j).
$$

In an orthonormal eigenbasis this is precisely the midpoint law. Each extension
keeps both earlier tables. The individual eigenvalues can depend on $n$. We
haven't identified a fixed inventory of physical modes or shown that a small
source can pay for each quantum of a coherent wave. In particular the energy
assigned near $\pi$ can be arbitrarily large. See
[the collision test](../waves/wave_power.md#let-the-pair-pay-for-each-emission).

### What angular momentum leaves?

We can calculate this from the phase. Add the assumption that the angular
momentum along axis $n$ is minus the phase derivative for an active rotation of
the whole outgoing pattern about that axis, in units of $\hbar$. Use
$Jx=n\times x$. Then a small rotation of a pulse $A$ changes it at the rate
$JA-AJ$. For symmetric tables use
$B(X,Y)_i=\sum_{jkl}\varepsilon_{ijk}X_{jl}Y_{kl}$ as in
[the orbital balance](reaction.md#two-balances). Direct contraction gives

$$
X:(JY-YJ)=-2n\cdot B(X,Y).
$$

Compare the list $A$ with its slightly rotated copy using $d^{\mathsf T}Rm$. At
zero angle $d=0$, so only its derivative contributes. The contraction at the
same mark vanishes. Only the preceding pulse remains. This gives

$$
\boxed{\boldsymbol L_{\mathrm{out}}=2k\sum_j B(A_j,A_{j+1}).}
$$

The same result follows by taking the expectation of $i$ times the rotation
generator on the mode amplitudes. The real part of $G$ cancels by antisymmetry,
and its imaginary part supplies the two adjacent lags. This result uses no
assumption about how the two half-steps of the orbit share the torque. It gives
a [check on that choice](reaction.md#use-the-shapes-at-both-ends).

## What must be present at the next mark?

Add the new row and column to $d^{\mathsf T}Nd/2$. The diagonal and twice the
older cross terms give precisely the
[finite update](../paths/before_a_reply.md#what-can-one-new-mark-add). Use the
latest three shape readings, the preceding average pulse, the differences still
present in the wave and the accumulated phase and loss. For a finite list of
alternatives keep the comparisons for each pair. With the same new pulse on both
sides the overlap is unchanged. This is enough for a consistent extension of the
records.

Indeed, fix a value of the next pulse. The old record vectors and their
extensions with that value have identical inner products. Thus their linear
combinations have identical lengths. Sending each old vector to its extension is
a well-defined isometry on their span. Different pulse values can give different
isometries into the _same_ new space since the joint table also passes. This is
the sense in which the Rule can be applied sequentially. We are assuming quantum
superposition, and we haven't built the physical apparatus for these operations.

### Can the Observer actually compare the answers?

Use **rational turns** for the pulse inputs to this version of the Rule. Write
$b_T=b/(2\pi)$, $\chi_T=2\pi\chi$ and $g=\chi_T/5$, so $M=\chi b=\chi_T b_T$.
Supply rational $g$ and rational records for the shapes in these units, for
example with
[markers at rational positions](../waves/pulse_calculation.md#what-the-observer-can-do).
The $d,m$ in the next formula use turns too. For one component add

$$
\begin{aligned}
\Delta(\phi/2\pi)&=g\,d_j(m_{j-1}-m_j),\\
\Delta L&=2g\,d_j\left(d_j-2\sum_{n=1}^{\lfloor j/2\rfloor}
  \frac{d_{j-2n}}{4n^2-1}\right).
\end{aligned}
$$

Both are rational. We changed units on an already specified Rule. We didn't
impose a new numerical equality on $\chi_T$. This restriction on exact inputs is
useful. A rational turn gives an algebraic complex phase. Multiplication by
$e^{-L}$ leaves a finite sum of exponentials of algebraic numbers with algebraic
coefficients. The
[finite comparison](../paths/finite_phases.md#can-several-paths-interfere) still
works, now with real parts in the exponents as well. Combine equal exponents and
test all the coefficients for zero. Otherwise refine rational bounds until the
sign of a real difference is known. This decides even a tie against an algebraic
probability threshold.

The rationality assumption needn't hold for arbitrary physical records. It
doesn't tell us the absolute strength or select an individual result. For a
finite accuracy test separated from a tie, enclosing the inputs and the computed
answer can be enough.

## Reproduce a small experiment

[WaveRecords.lean](../../checks/WaveRecords.lean) checks the midpoint and
boundary identities, the split of the response, the partial sum of the weights
and algebra for
[the two scans](minute.md#compare-the-scans-at-any-common-frequency). The
positivity and minimality proofs above are separate.

```sh
cd space/lean/ReasonSpace
lake env lean ../../../physics/gravity/notes/checks/WaveRecords.lean
```

Run the next block with Python 3.11 or newer and NumPy. The first calculation
compares pulses that agree or oppose one another at different separations. The
second takes every zero-or-one list through six marks. The update uses exact
fractions. The independent matrix checks use floating point.

```python
from fractions import Fraction as Q
from itertools import product
from math import pi

import numpy as np


def compare(x, y, g):
    # One scalar component. Inputs and phase in turns.
    assert len(x) == len(y)
    d = []
    loss = phase = last = Q(0)
    for a, b in zip(x, y, strict=True):
        d.append(b - a)
        avg = Q(a + b, 2)
        phase += g * d[-1] * (last - avg)
        cross = sum(Q(d[-1 - j], j * j - 1) for j in range(2, len(d), 2))
        loss += 2 * g * d[-1] * (d[-1] - 2 * cross)
        last = avg
        assert loss >= 0
    return loss, phase


# Normalize the unit pulse to a loss of one for this example.
g = Q(1, 2)
assert compare([0], [1], g) == (1, Q(-1, 4))
assert compare([0] * 3, [1, 0, Q(1, 3)], g)[0] == Q(8, 9)
for h in range(1, 7):
    print(
        h,
        [str(compare([0] * (h + 1), [1] + [0] * (h - 1) + [a], g)[0]) for a in (1, -1)],
    )


def check(n):
    # Response and real cost for pulses at n consecutive marks.
    d = np.subtract.outer(np.arange(n), np.arange(n))
    N = np.zeros((n, n))
    use = d % 2 == 0
    N[use] = 4 * float(g) / (1 - d[use] ** 2)
    R = 2 * pi * float(g) * ((d == 1).astype(float) - np.eye(n))
    J = -0.5j * (R - R.T)
    records = np.linalg.eigvalsh(N + J)
    assert records[0] > 0
    choices = list(product([0, 1], repeat=n))
    table = np.zeros((2**n,) * 2, dtype=complex)
    for i, x in enumerate(choices):
        for j, y in enumerate(choices):
            L, p = compare(x, y, g)
            for a in [0, 1]:
                assert (L, p) == compare((*x, a), (*y, a), g)
            dx = np.subtract(y, x)
            m = np.add(y, x) / 2
            np.testing.assert_allclose(
                [float(L), 2 * pi * float(p)], [dx @ N @ dx / 2, dx @ R @ m], atol=4e-14
            )
            table[i, j] = np.exp(-float(L) + 2j * pi * float(p))
    assert np.allclose(table, table.T.conj())
    assert np.allclose(np.diag(table), 1)
    ev = np.linalg.eigvalsh(table)
    assert ev[0] > 0
    print("marks, alternatives, lowest eigenvalues", n, len(table), records[0], ev[0])
    if n == 3:
        short = np.linalg.eigvalsh(np.diag(N.diagonal()) + J)
        print("omit the correlations, in units of k", short[0] / (2 * pi * float(g)))
        assert short[0] < 0


for n in range(1, 7):
    check(n)
```

### Check the energy and rotation

Use SciPy and NumPy to test finite bases of two through nine pulses. Rebuild
both tables from the modes and test the midpoint relation. For the last
comparison use the two unit planar tables proportional to $x^2-y^2$ and $2xy$.
They rotate by twice the angle of the drawing. We get the same angular momentum
from the mode amplitudes and from adjacent pulses. The two-mode energies are
1.284 and 6.915 in these units. At nine marks the extreme energies are 0.140 and
70.17. These are two realizations of the same earlier comparisons.

```python
from math import pi
import numpy as np
from scipy.linalg import eigh


def moments(n):
    # Unit k. Positive lag when the column is later.
    s = np.subtract.outer(np.arange(n), np.arange(n)).T
    even = s % 2 == 0
    G = 0.5j * ((s == 1).astype(float) - (s == -1))
    G[even] = 2 / pi / (1 - s[even] ** 2)

    def J(s):
        return np.divide(
            1 - (-1.0) ** s, s, out=np.zeros_like(s, dtype=float), where=s != 0
        )

    H = 2 * (s == 0) - (abs(s) == 1) + 2j / pi * (J(s) - (J(s + 1) + J(s - 1)) / 2)
    return G, H


def modes(n):
    G, H = moments(n)
    assert np.allclose(G, G.T.conj()) and np.allclose(H, H.T.conj())
    assert np.allclose(H[:, 1:] + H[:, :-1], -2j * (G[:, 1:] - G[:, :-1]))
    # Coordinates of the pulse vectors in an energy basis.
    eps, V = eigh(H, G)
    assert min(eps) > 0
    C = V.T.conj() @ G
    assert np.max(abs(C.T.conj() @ C - G)) < 2.0e-10
    assert np.max(abs(C.T.conj() @ (eps[:, None] * C) - H)) < 2.0e-10
    phase = (2 + 1j * eps) / (2 - 1j * eps)
    assert np.max(abs(C[:, 1:] - C[:, :-1] * phase[:, None])) < 2.0e-10
    print("marks, least and greatest energy", n, eps[0], eps[-1])
    # Check both real losses and the phase under rotation.
    t = np.arange(n)
    A = np.column_stack((np.cos(0.8 * t), np.sin(0.8 * t)))
    p = C @ A
    energy = np.sum(eps[:, None] * abs(p) ** 2)
    direct = np.sum(
        np.diff(A, axis=0, prepend=np.zeros((1, 2)), append=np.zeros((1, 2))) ** 2
    )
    assert abs(energy - direct) < 1.0e-9
    # The two normalized planar traceless components rotate by twice the angle.
    angular = 4 * np.imag(np.vdot(p[:, 0], p[:, 1]))
    sides = 2 * np.sum(A[:-1, 0] * A[1:, 1] - A[:-1, 1] * A[1:, 0])
    assert abs(angular - sides) < 1.0e-9


for n in range(2, 10):
    modes(n)
```
