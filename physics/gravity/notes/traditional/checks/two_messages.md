# Checking gravity with two-way messages

> **[Traditional physics and experiments](../README.md)** · The bounds depend on
> the quantum process and allowed messages.

[The proposal](../paths/two_messages.md) · [Shared phase](../paths/one_pair.md)
· [Source checks](../verification.md#readable-messages)

The first calculation concerns four possible experiments on one pair. A weaker
inequality lets us test the exchange when we see just one end. The final
calculation compares measurements from different flights. That step requires
additional physical assumptions.

[TwoMessages.lean](../../checks/TwoMessages.lean) checks the inequalities for
finite weighted sums, starting with the stated constraints on the readings. It
also checks the two flight windows and the cancellation of gains for two output
ports. The physical interpretation and the statistical assumptions are given
here.

```sh
cd space/lean/ReasonSpace
lake env lean ../../../physics/gravity/notes/checks/TwoMessages.lean
```

To reproduce the numbers, combine the three Python blocks in order. Run from the
[notes directory](https://github.com/mkanat/axioms/tree/main/physics/gravity/notes).
Python 3.11 or later with NumPy suffices with no arguments. The
[optional figure checks](#read-the-figures) use SciPy and Pillow too.

````sh
work=$(mktemp -d)
awk '/^```python$/ {inside=1; next} /^```$/ {inside=0} inside' traditional/checks/two_messages.md > "$work/messages.py"
python3 "$work/messages.py"
````

## Which interactions does this cover?

Each participant has two paths, labeled 0 and 1. Use ordinary linear quantum
operations, local to each participant, with shared randomness allowed. Start
with equal coherent splits and no shared entanglement. An entire sequence of
messages that can be read separately has a simple property. If we condition on a
complete record of the local outcomes, the final state is a product. That holds
after the first message. Given the record so far, the next local operation
changes only one factor. We can include private outcomes too.

So if we don't select outcomes, the joint state is a finite mixture of products.
Write $E$ for the average with the probabilities of the records. For one
participant in one product write the local state as

$$
\frac12\begin{pmatrix}1+Z&X-iY\\X+iY&1-Z\end{pmatrix}.
$$

The determinant is nonnegative, so $X^2+Y^2+Z^2\le1$. Here $Z$ gives the
difference between the path populations. $X$ and $Y$ give the interference in
two phase settings a quarter turn apart.

Require every definite input pair to leave on those same paths, with total
probability one. In a sum of probabilities for a wrong path each term has to
vanish. Thus each complete outcome acts diagonally in the four-path basis. For
both inputs equally split the four path probabilities stay $1/4$, giving
$E Z_A=E Z_B=E(Z_AZ_B)=0$.

Let $z_A(j)$ be the complex interference reading at A with B fixed to path $j$.
Its magnitude is the contrast and its argument the phase. Since this is the same
linear operation, keeping B on $j$ just selects the corresponding block of the
output from the two equal splits. Dividing by its probability $1/2$ gives

$$
z_A(j)=E[(X_A+iY_A)(1+(-1)^jZ_B)].
$$

Exchange A and B for $z_B(j)$. If physically fixing a path changes which Rule
acts, we can't use the block argument.

## Mean of the four contrasts

Use the [same mutual phase](../paths/one_pair.md) for both changes from $j=0$ to
$j=1$. Choose the smaller angle $d$ in $[0,\pi]$. We can reverse the sense of
both phase scales. Center each pair of readings at angles $+d/2,-d/2$, allowing
different magnitudes. Put $c=\cos(d/2)$, $s=\sin(d/2)$ and write $V$ for the
mean magnitude of the four readings. Adding the real parts and subtracting the
imaginary parts gives

$$
E(X_A+X_B)=2Vc,\qquad E(Y_A Z_B+Z_A Y_B)=2Vs.
$$

For each record, twice a product is at most the sum of the squares. Apply this
to the two products on the right, then use the two determinant bounds. Taking
the average gives

$$
2Vs\le 1-\tfrac12 E(X_A^2+X_B^2)\le1-V^2c^2.
$$

The last inequality follows by subtracting $Vc$ from each $X$ and averaging the
two squared differences. Thus

$$
0\le(1-V(1+s))(1+V(1-s)),\qquad
\boxed{V\le\frac{1}{1+s}.}
$$

### How to attain the limit

Let A send a sign $u=\pm1$ with path-dependent probability $(1+(-1)^i u a)/2$ on
path $i$. Implement that outcome by multiplying each path amplitude by the
positive square root of its probability. Have B send a sign $v$ using strength
$b$ the same way. These two local operations can happen independently. Now
multiply A's path 1 by

$$
\frac{bc-ivs}{\sqrt{b^2c^2+s^2}}.
$$

Do the same at B with $a,u$ in place of $b,v$. Summing over A's two signs
contributes a factor $\sqrt{1-a^2}$ to its interference. Averaging over B's
signs gives $b(c-i(-1)^j s)/\sqrt{b^2 c^2+s^2}$. The phases differ by $d$. Here
we chose the opposite sense for the two phase scales.

For $d>0$ put $a^2=b^2=s/(1+s)$. Both contrasts on each side are $1/(1+s)$. For
$d=0$ just do nothing. For a counterexample to a limit on A alone, use $d=\pi$,
$a=0.01$, $b=0.9999$. A keeps 0.99985 and B keeps about 0.00014. All four
readings still have defined phases.

### Check against a proposed experiment

[Plávala](https://arxiv.org/abs/2508.03052) uses a numerical test with a common
lower bound for the four conditional magnitudes. Use the parameters in the
appendix. For two $1.485\times10^{-12}$ kg masses, one second, a separation of
0.053115 m and a split of 0.000250 m along their line, our
[pair formula](pair.md) gives $d=0.00116426$ radians. No mixture of products
with these path readings can have all four contrasts above **0.99941821**. A
common lower limit of 0.9995 would suffice, as in the numerical example.

This uses a measured $G$ to reproduce a proposed geometry. Inferring all four
contrasts from an experiment on different bodies needs a further hypothesis. A
small error on a phase by itself doesn't bound the loss of contrast.

```python
from hashlib import sha256
from itertools import combinations, product
from math import comb, cos, exp, log, pi, sin, sqrt
from pathlib import Path
import re
import sys
import zlib

import numpy as np


def messages(d, a, b):
    # Probabilities of the two signs are path dependent.
    # Pick the feedback phases so each conditional pair differs by d.
    c, s = cos(d / 2), sin(d / 2)

    def phase(z, r):
        u = r * c - 1j * z * s
        return u / abs(u)

    diag = []
    for u, v in product([-1, 1], repeat=2):
        first = [sqrt((1 + (-1) ** i * u * a) / 2) * phase(v, b) ** i for i in [0, 1]]
        second = [sqrt((1 + (-1) ** j * v * b) / 2) * phase(u, a) ** j for j in [0, 1]]
        diag.append(np.kron(first, second))
    data = np.array(diag)
    table = data.conj().T @ data
    assert np.max(abs(table.diagonal() - 1)) < 1e-13
    z = table[[0, 1, 0, 2], [2, 3, 1, 3]].reshape(2, 2)
    assert np.max(abs(z[:, 0] * np.exp(1j * d) - z[:, 1])) < 1e-13
    return abs(z)


for d in np.linspace(0.001, pi, 201):
    s = sin(d / 2)
    r = sqrt(s / (1 + s))
    assert np.max(abs(messages(d, r, r) - 1 / (1 + s))) < 2e-14
print("unequal", messages(pi, 0.01, 0.9999))

# Numerical example in Plávala. Only this example uses G.
g, m, t, d, x = 6.67430e-11, 1.485e-12, 1, 0.053115, 0.000250
angle = 2 * g * m * m * t * x * x / ((6.62607015e-34 / (2 * pi)) * d * (d * d - x * x))
print("proposed angle and threshold", angle, 1 / (1 + sin(angle / 2)))
```

## When we see only one end

The two paths for each participant form a rectangle of four joint arrangements.
Put the reference at corner 00. This time set both phase scales so $z_A(0)$ and
$z_B(0)$ are real and nonnegative. Let

$$
v=\frac{z_A(0)+z_B(0)}2,\qquad
x+iy=\frac{z_A(1)+z_B(1)}2.
$$

The other two magnitudes may differ from each other and from the first two.
Since the two phase changes agree, choose the sense with
$(x,y)=(u\cos d,u\sin d)$ for some $u\ge0$. We will show that the other readings
have to lie, **on average**, in a disk,

$$
\boxed{(x-(3v-2))^2+y^2\le 8(1-v)^2.}
$$

As $v$ approaches one this disk shrinks to the point $(1,0)$. To see why, for a
single record write $D_A=1-X_A$, $D_B=1-X_B$. Define

$$
D=E(D_A+D_B)=2-v-x,\quad
P=E(D_A Z_B+D_B Z_A)=x-v,\quad
Q=E(Y_A Z_B+Y_B Z_A)=-y.
$$

We claim $D+kP+lQ\ge0$ for every $k,l$ with $k^2/2+l^2=1$. We can add
$(k^2/2)Z_A Z_B$ to the expression inside the average since its mean is zero.
Group the result according to the components of B. It becomes

$$
q-U X_B+V Y_B+W Z_B,
$$

where

$$
\begin{aligned}
F&=D_A+k Z_A/2,& q&=2-X_A+k Z_A,\\
U&=1+k Z_A,& V&=l Z_A,& W&=k F+l Y_A.
\end{aligned}
$$

We have $q\ge2-\sqrt{1+k^2}>0$. Expand the squares to get

$$
q^2-U^2-V^2-W^2
=1-X_A^2-Y_A^2-Z_A^2+2(lF-kY_A/2)^2\ge0.
$$

By the length bound for B the expression is nonnegative for each record. To get
the strongest result set $m=\sqrt{2P^2+Q^2}$, $k=-2P/m$, $l=-Q/m$ when $m>0$.
Thus $D\ge m$. Substitute the three means to get the disk.

### The price of one exchange

The distance of the center of that disk from the ray at angle $d$ must fit
inside the radius. For $d\le\pi/2$ project perpendicular to the ray and set
$s=\sin d$. For $d\ge\pi/2$ project onto the real axis and set $s=1$. In either
case

$$
(3v-2)s\le2\sqrt2(1-v),\qquad
1-v\ge\frac{s}{2\sqrt2+3s}
\ge(3-2\sqrt2)\frac{d}{\pi}.
$$

For the last step $s\le1$ and $s\ge d/\pi$. The latter follows for acute angles
from the chord below the sine curve. The projection inequality also holds if the
center is negative. We haven't claimed this second bound is sharp.

To apply it to A, assume exchanging the two participants and reversing the
spatial arrangement gives the same contrast at the reference corner. Then
$|z_A(0)|=v$. This is a symmetry of the proposed pair Rule. An exchange that
also reads the bindings or the environment of each participant needn't have that
symmetry.

## From a pair to the Earth

Let the atom's paths at a particular stage be at $z$ and $z+a$. For every
contributing pair, give the remote participant the alternative of moving down by
$a$. Interchanging the participants and reversing the arrangement maps one
choice of motion onto the other. The remote alternative is hypothetical.

Use the weak stationary [phase Rule](../paths/one_pair.md) for a shared
interaction depending on relative position. Write $U$ for the potential per unit
inertia with positive sign for an attracting source, so the vertical
acceleration is $U'$. The phase in a short interval of duration $\Delta t$ at a
fixed height is $U\Delta t/\sigma$, where $\sigma=\hbar/m$ is measured through
recoil. Sum the signed mutual phases $\Omega_i$ over all the pairs for that
interval. The four relative positions use the heights $z,z+a,z+a,z+2a$. By
additivity we get

$$
\sum_i\Omega_i
=\frac{U(z+2a)-2U(z+a)+U(z)}{\sigma}\Delta t
=\frac{a^2\Gamma}{\sigma}\Delta t.
$$

This defines the finite gradient $\Gamma$ when $a\ne0$. Use zero contribution
when $a=0$. For finite intervals with motion take the corresponding sums of the
phase increments. We assume the two directions of each exchange can be
represented by these reciprocal phases. Rapid motion during a signal's flight
would require a different calculation.

If each elementary exchange has $|\Omega_i|\le\pi$ before reducing modulo a
turn, the small angle in its bound is $|\Omega_i|$. If the contrast factors
multiply, use $1-h\le e^{-h}$ for each and $\sum_i|\Omega_i|\ge|\sum_i\Omega_i|$
at each stage. Even starting with perfect contrast we have

$$
C\le\exp\left(-\frac{3-2\sqrt2}{\pi\sigma}
\sum_t a(t)^2|\Gamma(t)|\,\Delta t\right).
$$

The times index independent exchanges, possibly with many replies in each. This
step assumes that the per-pair losses apply to the coherence of the whole
translated atom and that subsequent interactions neither select nor restore it.
It allows different numbers of participants in different atoms provided the same
aggregate phase and recoil relation applies to each. A small mean phase alone
would be insufficient if some atoms escaped the pull altogether. Grouping many
phases into one exchange with whole turns can also evade this test.

## Two flights

The [five gradients](https://arxiv.org/pdf/1610.03832#page=3) use a ten
centimeter baseline, a momentum split of ten photon recoils and a pulse spacing
$S=0.5$ s. In the short-pulse approximation the paths separate linearly and
close linearly. The phase change from displacing the interferometer weights the
acceleration gradient by that separation. In detail, subtract the potential on
the two paths, subtract again for the displaced copy and divide by the baseline
and the separation. This gives a spatial average of the gradient. With
$f(t)=\max(0,S-|t|)$ the reported gradient corresponds to a signed average with
weights $f(t)\Delta t/S^2$. The triangle has area $S^2$. Equivalently use a
finite grid containing the vertices and the exact trapezoid weights.

For the long flight we need the same weighted average
$\bar\Gamma=\sum_t f(t)\Gamma(t)\Delta t/S^2$ of **its** finite gradients. These
involve different spatial averages. Substituting a short-flight reading assumes
the transfer between flights works to the level stated. The published
statistical error of about $6\times10^{-9}$ per second squared doesn't measure
that transfer error.

Suppose the long separation peaks at no less than $A$, its rate of change never
exceeds $b$ in magnitude and its peak differs in time from the center of the
short weighting by at most $e$. Whenever $f>0$ we have $a(t)\ge b(f(t)+L)$ with
$L=A/b-e-S$. For $L>0$ the square $(f-L)^2\ge0$ gives

$$
\sum_t a(t)^2|\Gamma(t)|\,\Delta t
\ge 4b^2 L S^2|\bar\Gamma|.
$$

This argument needs neither a constant gradient nor a common sign. Use
[rubidium recoil](../paths/path_calculation.md) and the
[optical wavelength](../laboratory/third_setting.md). A difference of 90 photon
recoils corresponds to 0.530 m/s. Try 0.60 m/s as the speed cap. Allow $A=0.50$
m compared with the reported maximum of 0.54 m. The readings at the lowest and
highest launches give the following examples.

| $e$ in seconds | $\lvert\bar\Gamma\rvert$ in millionths per second squared | Upper bound on contrast |
| -------------: | --------------------------------------------------------: | ----------------------: |
|              0 |                                                     1.397 |     $3.61\times10^{-6}$ |
|              0 |                                                     2.335 |    $8.06\times10^{-10}$ |
|           0.10 |                                                     1.397 |     $1.55\times10^{-4}$ |
|           0.10 |                                                     2.335 |     $4.31\times10^{-7}$ |
|           0.20 |                                                     1.397 |               $0.00666$ |

These are sensitivity tests using rounded measurements. **Neither endpoint is a
measured bound on the gradient during the other experiment.** The geometry,
timing, response of the light pulses and surroundings enter the transfer. We
also assume the measured gradient comes from the pull in question. A spurious
phase proportional to the baseline would affect the inference.

We can state the required transfer without choosing a launch. For the same 0.50
m and 0.60 m/s, to put the contrast below $10^{-5}$ we need $|\bar\Gamma|$ above
1.284 millionths per second squared for $e=0$, or 1.834 millionths for $e=0.10$
s. This gives a way to use a more detailed model of the apparatus when one is
available.

## Count the controls

[Kovachy et al.](https://doi.org/10.1038/nature16155) plot the fraction of atoms
in one exit, $P_1$. In
[Extended Data Figure 2](https://www.nature.com/articles/nature16155/figures/7)
the last panel has 20 controls and 20 trials with interference. They give sample
standard deviations 0.0277 and 0.0844. For a uniformly wandering phase and an
independent background of unchanged variance, the excess variance would be
$C^2/8$. That gives 0.225 for the contrast from this subset. The authors give
about 0.28 from their analysis. The displayed trials are examples. We haven't
reproduced the fit over pulse settings.

We can check a much weaker statement without knowing the distribution of the
phase. **If independent records almost completely suppress interference, should
the controls look this much more tightly grouped?**

### A comparison to complete loss

Suppose each atom has a balanced final splitter. For an independent
path-preserving loss with complex factor $C_i e^{i\phi_i}$, include the angle
$\phi_i$ in the local readout basis. The two effects of the final measurement on
the incoming paths are then $(I\pm C_i X_i)/2$, where $X_i$ is the ideal
two-outcome observable in that basis. This follows by multiplying the
off-diagonal entries of the ideal effects by $C_i$.

Here is an equivalent probability calculation. Draw the ideal outcomes jointly,
allowing arbitrary correlations between them. Conditional on those signs, draw a
fresh uniform number for each atom. An atom with ideal sign $+1$ goes to the
first exit if the number is below $(1+C_i)/2$, one with sign $-1$ if it is below
$(1-C_i)/2$. This gives the product of the stated local effects even for a
correlated input. It requires the loss operations to act independently on the
atoms. A single phase disturbance common to the cloud does not satisfy this
condition.

Use the **same numbers** for a comparison with complete loss, threshold $1/2$.
At most a fraction $C/2$ of the exits change in expectation if every $C_i\le C$.
This holds at any positive atom count. It also holds for a normalized weighted
average with fixed nonnegative weights. We assume the detector reports this
fraction plus the same background noise in this comparison. A readout that
selects atoms by outcome would need a new model.

By Markov's inequality the probability that the fraction moves by more than
$\eta$ on any of the 40 shots is at most $40C/(2\eta)$. We allow this movement
in both sets. These comparison draws are a proof about probabilities. The Rule
needn't draw a real number to infinite precision.

### Ranks with errors in the plot

Assume that with complete loss the readings would be exchangeable after allowing
a constant offset in each group. That is, given the pooled values with those
offsets removed, every assignment of the 20 control labels is equally likely.
This includes the counting and apparatus noise.

Allow $\epsilon=0.005$ either way in reading a point and take $\eta=0.005$. On
the event of no larger movements, the actual controls in the complete loss
comparison can span at most their displayed range $R$ plus $2(\epsilon+\eta)$.
Any members of the second group falling between those controls must themselves
fit in a displayed interval of width

$$
R+4(\epsilon+\eta)=0.13522.
$$

Slide this interval anywhere along the 20 interference readings. It contains at
most 12 of them. This is why we can ignore even an unknown difference between
the two group offsets. The 20 controls have to fit within 32 consecutive ranks
of the pooled 40. Break ties independently.

For $m$ controls in $2m$ trials the number of assignments fitting in $k$
consecutive ranks is

$$
\binom{k}{m}+(2m-k)\binom{k-1}{m-1}.
$$

Either all are in the last $k$ ranks or the first is earlier, with the others in
the next $k-1$ ranks. For $k=32$ the fraction of assignments is 0.00983. With
$C\le3.61\times10^{-6}$ the union bound including the possible movements is
**less than 0.025**. Doubling the assumed pixel error increases the span to 33
and the combined bound to 0.037. With a 0.1 second offset and the low gradient
the original combined bound is about 0.63. That test is inconclusive.

These probabilities have a limited interpretation. We chose the comparison after
seeing the examples. Drift between the two blocks, a change in how atoms were
detected or selection of the trials for illustration could spoil
exchangeability.

## A smaller separation

[Asenbaum et al.](https://arxiv.org/pdf/2005.11624#page=2) describe about 70
percent contrast in discussing the eight-recoil sensitivity of their later
interferometer. For rubidium-87 scale the quoted 6.7 cm separation at twelve
recoils to eight. Use a triangle of half-duration 0.955 seconds and the gradient
measured near the same nominal launch height of 8.5 m in the earlier experiment.
With the centers aligned we get $C\le0.841$. This leaves the reported value
possible.

For comparison, assume **all four contrasts in each pair are equal**. The mean
bound then gives a loss of at least $\log(1+\sin(d/2))$ in $-\log C$ for an
exchange. The function is concave for $0\le d\le\pi$ so its chord gives at least
$(\log2)d/\pi$. This time we get $C\le0.496$. The stronger symmetry would be in
trouble if the two flights are comparable. The quoted contrast is a
representative value with no error supplied for this comparison.

```python
# Pixel row centers in Extended Data Figure 2 at 1200 pixels across.
def fraction(row):
    return (542 - np.array(row)) / (542 - 6.4)


control = fraction(
    [258, 269, 257, 271, 270, 255, 274, 230, 229, 259]
    + [235, 248, 266, 257, 280, 264, 279, 267, 269, 268]
)
rejoined = fraction(
    [202, 339, 296, 207, 278, 228, 228, 213, 316, 239]
    + [349, 241, 252, 306, 264, 230, 295, 239, 282, 325]
)
for group in [control, rejoined]:
    print(
        "average, range, sample deviation",
        group.mean(),
        np.ptp(group),
        group.std(ddof=1),
    )
noise, signal = control.std(ddof=1), rejoined.std(ddof=1)
print("uniform phase estimate", sqrt(8 * (signal**2 - noise**2)))


def span(m, k):
    return comb(k, m) + (2 * m - k) * comb(k - 1, m - 1)


for m in range(1, 8):
    for k in range(m, 2 * m + 1):
        assert span(m, k) == sum(
            p[-1] - p[0] + 1 <= k for p in combinations(range(2 * m), m)
        )


def compare(a, b, pixel=0.005, step=0.005):
    m = len(a)
    assert len(b) == m
    width = np.ptp(a) + 4 * (pixel + step)
    q = max(np.count_nonzero((x <= b) & (b <= x + width)) for x in b)
    return width, q, span(m, m + q) / comb(2 * m, m)


for pixel, step in [(0.005, 0.005), (0.01, 0.005), (0.005, 0.01), (0.005, 0.02)]:
    print(
        "allowances, width, most points, rank probability",
        pixel,
        step,
        *compare(control, rejoined, pixel, step),
    )

slope = 4.59135925890e-9 / (2 * pi)
print("recoil speed at n = 90", 90 * 2 * pi * slope / 780.24e-9)
short = 0.5
grad_y = np.array([31.8237, 40.3452, 73.2455, 106.1595, 110.2700])
grad = 1.2 + (grad_y - 15.3099) * 1.5 / (140.8275 - 15.3099)
print("gradient in millionths", grad)


def bound(sep, speed, offset, gradient, coeff=(3 - 2 * sqrt(2)) / pi):
    cover = max(0, sep / speed - offset - short)
    return exp(-coeff * speed**2 / slope * 4 * cover * short**2 * gradient * 1e-6)


for delay in [0, 0.1]:
    print("gradient needed", delay, log(1e-5) / log(bound(0.50, 0.6, delay, 1)))

for peak, off in [(0.54, 0), (0.50, 0), (0.50, 0.1), (0.50, 0.2)]:
    for measured in [grad[0], grad[-1]]:
        v = bound(peak, 0.6, off, measured)
        limit = min(1, compare(control, rejoined)[2] + 40 * v / 0.01)
        print(
            "peak, offset, gradient, contrast, combined", peak, off, measured, v, limit
        )

# The shorter separation in the dual isotope experiment.
v8 = 0.067 * (8 / 12) / 0.955
for k in [(3 - 2 * sqrt(2)) / pi, log(2) / pi]:
    print("8 recoils", bound(v8 * 0.955, v8, 0, grad[-1], k))
```

## Read the figures

These checks are optional. We used the half-meter experiment’s
[1200-pixel plot](https://media.springernature.com/lw1200/springer-static/image/art%3A10.1038%2Fnature16155/MediaObjects/41586_2015_Article_BFnature16155_Fig7_ESM.jpg)
and
[685-pixel plot](https://media.springernature.com/lw685/springer-static/image/art%3A10.1038%2Fnature16155/MediaObjects/41586_2015_Article_BFnature16155_Fig7_ESM.jpg).
On the larger plot the rows for $P_1=1$ and 0 are 6.4 and 542. Use the printed
trial positions and locate each dot with a disk of radius 3.75 pixels in the
green channel. Scale the disk on the smaller plot. The most either reading of a
point differs from the other is 0.0024. Both give 12 in the sliding interval.
Agreement of two renderings doesn't check the plotting of the original data.

Take `fig2.pdf` from the [2017 source](https://arxiv.org/src/1610.03832). Use
the five blue marker paths and the ticks at 1.2 and 2.7 in thousands of Eötvös.
$1\,\mathrm{E}=10^{-9}$ per second squared.

For a check on a single shot from the
[2020 source](https://arxiv.org/src/2005.11624), use `epfig1v14.pdf`. Call the
two port readings in one column $A P(1+a)$ and $B P(1-a)$ and in another
$A Q(1+b)$ and $B Q(1-b)$. This allows different collection efficiencies $A,B$
and arbitrary cloud profiles $P,Q$ common to the two ports. If $|a|,|b|\le C$,
divide the ratio of the two ports in the first column by the ratio in the
second. Then

$$
R=\frac{(1+a)(1-b)}{(1-a)(1+b)},\qquad
C\ge\frac{|\sqrt R-1|}{\sqrt R+1}.
$$

Use the top two ports and compare columns 41–47 with columns 20–26 and 62–68,
counting from zero. If darkness in the printed image is proportional to
population we get lower estimates 0.755 and 0.721. With the square root of
darkness they fall to 0.418 and 0.388. The actual transfer from fluorescence to
print is unknown. We don't use the image as a calibrated measurement.

Pass the paths to both JPEG files, the first PDF and the extracted PNG to the
same program. With the files in the current directory and Poppler installed, run

```sh
pdfimages -png epfig1v14.pdf shot
python3 "$work/messages.py" large.jpg small.jpg fig2.pdf shot-000.png
```

```python
def read_trials(file, checksum):
    from PIL import Image
    from scipy.signal import convolve

    assert sha256(Path(file).read_bytes()).hexdigest() == checksum
    green = np.array(Image.open(file).convert("RGB"), float)[:, :, 1]
    h, w = green.shape
    ink = np.where(green < 230, 255 - green, 0)
    dist = np.hypot(*np.meshgrid(np.arange(-6, 7), np.arange(-6, 7)))
    score = convolve(ink, (dist < 3.75 * w / 1200).astype(float), mode="same")
    rows = []
    for first, bottom, top in [(1, 205, 317), (22, 12, 539)]:
        trials = np.arange(first, first + 20)
        x = (935.8 + 5.715 * trials + 0.5) * w / 1200 - 0.5
        start, stop = round(bottom * h / 614), round(top * h / 614)
        y = score[start:stop, np.rint(x).astype(int)].argmax(axis=0) + start
        rows.append(fraction((y + 0.5) * 614 / h - 0.5))
    return np.array(rows)


def read_gradients(file):
    raw = Path(file).read_bytes()
    assert (
        sha256(raw).hexdigest()
        == "b49bdef5b04d0834949e7b92869055f41cc3dbd549b09a1d96aec728919e7d0d"
    )
    obj = raw.split(b"5 0 obj", 1)[1].split(b"stream", 1)[1].lstrip(b"\r\n")
    data = zlib.decompress(obj).decode("latin1")
    pattern = r"/CS11 cs 0\.0000 0\.0000 1\.0000 scn\s+([\d.]+) ([\d.]+) m"
    points = re.findall(pattern, data)
    assert "107.4835 15.3099 m" in data and "107.4835 140.8275 m" in data
    assert np.array_equal(grad_y, [float(y) for x, y in points])


def ports(file, power, half=3):
    from PIL import Image

    raw = np.array(Image.open(file).convert("L"), float)
    assert raw.shape == (61, 88)
    dark = (1 - raw / 255) ** power
    a, b = [rows.sum(axis=0) for rows in (dark[:16], dark[16:31])]

    def odds(center):
        select = slice(center - half, center + half + 1)
        return a[select].sum() / b[select].sum()

    for other in [23, 65]:
        r = sqrt(odds(44) / odds(other))
        yield abs(r - 1) / (r + 1)


if len(sys.argv) > 1:
    high = read_trials(
        sys.argv[1], "76c5754facda0f80b6ce2295cc517fca8d2533d67a96609912d812274dacaeca"
    )
    low = read_trials(
        sys.argv[2], "d96a0574f79e78704d27d8fd21e2800755e83323ae7ab139774f43edd6fb6e36"
    )
    assert np.array_equal(high, np.array([control, rejoined]))
    print("most change on resizing", abs(high - low).max(), compare(*low))
    read_gradients(sys.argv[3])
    for power in [0.5, 1, 2]:
        for half in [2, 3, 4]:
            print(
                "response power, half width, minimum contrasts",
                power,
                half,
                *ports(sys.argv[4], power, half),
            )
```
