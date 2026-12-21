# Can a new attraction raise one line and lower another?

> **[Traditional physics and experiments](../README.md)** · This comparison
> assumes a quantum Hamiltonian and a specified class of extra interactions.

[Gravity](../../../README.md) ·
[Laboratory measurements](../../topics/laboratory.md)

[Neutrons above a mirror](two_neutron_mirrors.md) ·
[Measurements and calculations](neutron_scans.md)

Suppose the surface of the mirror pulls on the neutron. Give that extra pull any
range. Make it very strong close to the surface and very weak far away. Give it
several peaks at different heights if you like.

There is a restriction on what we can explain this way. In a linear background
potential above a perfectly reflecting plane, **to first order in the additional
attraction, every transition frequency goes up**. There is a further restriction
on the amounts. The increase in going from level 1 to level 7 must be at least
as many hertz as the increase in going from 1 to 6. The difference is the
increase in going from 6 to 7.

A repulsion reverses the inequalities. The statements apply to the gaps of the
undriven system. The position of a minimum in a measured count rate can behave
quite differently.

## Which neutron spends more of its time above a shelf?

Put a mark at any height above the mirror. In each stationary state ask for the
probability of finding the neutron above that mark. Call this $S_n$ for state
$n$.

![Probabilities of being above a chosen height in three neutron levels](../../figures/above_the_shelf.svg)

The local probability densities cross one another repeatedly. The integrated
probabilities stay in order. For **every** height $x>0$,

$$
S_1(x)<S_2(x)<S_3(x)<\cdots.
$$

For the moment take this result for granted. Measure height in the unit $\ell$
of the [neutron calculation](neutron_scans.md), potential per unit inertia in
$g\ell$, and added downward acceleration in $g$. Call the added potential $W$.
Then $W'(x)$ is the added downward acceleration.

Think of building $W$ out of little upward steps. A step at $x$ contributes to
the energy of a state in proportion to how much of the state lies above $x$. In
formulas, the first derivative of energy level $n$ on turning on $\epsilon W$ at
$\epsilon=0$ is

$$
\langle W\rangle_n=W(0)+\int_0^\infty W'(x)S_n(x)\,dx.
$$

Differentiate the eigenvalue equation and take its inner product with the
original normalized state to get the expectation on the left. Integration of the
steps gives the right side. For a transition $p\to q$, $p<q$, subtract the two
equations. The constant drops out. The kernel multiplying $W'$ is positive
everywhere above the mirror.

For a uniform unit increment the slope of the potential goes from 1 to
$1+\epsilon$. Every gap scales as $(1+\epsilon)^{2/3}$. Consequently the
fractional frequency change to first order is **two thirds of a weighted average
of the extra fractional pull**. This holds at any pair of levels. For instance,
if $|W'|\le L$, a single common perturbation gives

$$
|\delta\nu_{17}-\delta\nu_{16}|=|\delta\nu_{67}|
\le \frac{2L}{3}\nu_{67}
$$

at first order. The relevant frequency in this bound is about 148 Hz, even
though both measured lines are near 1,000 Hz.

## Why the probabilities stay in order

Write $Y(t)=\operatorname{Ai}(-t)$ and let $a_n$ be its successive zeros,
starting at the first positive one. The state at height $x$ is proportional to
$Y(a_n-x)$. Define

$$
F(t)=Y'(t)^2+tY(t)^2=\int_{-\infty}^t Y(s)^2\,ds,\qquad
h(t)=\frac{F'(t)}{F(t)}.
$$

The identity follows from $Y''=-tY$ and decay at the left end. Thus
$S_n(x)=F(a_n-x)/F(a_n)$. To compare neighbors set $d=a_{n+1}-a_n$. We need to
show that a window of width $d$ has more area under $h$ when moved to the left
of its starting position,

$$
\int_t^{t+d} h(s)\,ds>\int_{a_n}^{a_{n+1}}h(s)\,ds
\quad(t<a_n).
$$

Exponentiating gives exactly the desired comparison between the two ratios of
$F$.

**Start at a zero.** Move the same distance $r>0$ in the same direction
$\eta=+1$ or $-1$ from two different zeros $a<b$. Until the next zero, choose
the signs of $U_a(r)=\pm Y(a+\eta r)$ and $U_b(r)$ so both are positive. Write
$m_i=U_i'/U_i$. Then

$$
m_i'=-(i+\eta r)-m_i^2=-1/h(i+\eta r)<0
\qquad(i=a,b).
$$

The derivative of $U_a'U_b-U_aU_b'$ is $(b-a)U_aU_b$. Integrating from the
common starting point gives

$$
m_a-m_b=(b-a)I,\qquad
I=\frac{\int_0^r U_a(s)U_b(s)\,ds}{U_a(r)U_b(r)}>0.
$$

The solution starting at $a$ cannot reach its next zero first. Its logarithmic
derivative would go to minus infinity while still greater than the other one. A
simultaneous zero contradicts the positive integral. In particular successive
zero spacings strictly decrease.

Since $m_a+m_b$ decreases strictly, integrating $(U_aU_b)'=(m_a+m_b)U_aU_b$
gives $(m_a(r)+m_b(r))I<1$. It follows that

$$
\frac1{h(b+\eta r)}-\frac1{h(a+\eta r)}
=(b-a)\{1-(m_a+m_b)I\}>0.
$$

So the value of $h$ at the same displacement from the **earlier** zero is
larger.

**A window containing a zero.** For $t<a_n$ there is at most one zero in this
window, since the earlier spacings are larger. Call it $a_j$. Compare the part
to its right with the same length starting at $a_n$. Compare the part to its
left with the same length going left from $a_{n+1}$. These two comparison pieces
cover the original window exactly once. We have just proved both inequalities.
At least one is strict over a positive length, including when the zero is at an
endpoint.

**A window containing no zero.** Its integral can have no interior minimum as
the window slides. At a stationary position the values of $h$ at the endpoints
are equal and positive. Between zeros put $m=Y'/Y$. Then $m'=-1/h$ and
$h'=2mh-h^2$. The second derivative of the window integral at that point is

$$
2h(t)\{m(t+d)-m(t)\}<0.
$$

At the far left the window integral tends to infinity. Indeed for $t<0$, $Y$ is
positive and increasing, $m(t)>\sqrt{-t}$ by $F>0$, and integrating
$(Y^2)'=2mY^2$ gives $h(t)\ge 2m(t)$. So it suffices to compare the positions
where an endpoint reaches a zero. This completes the proof for adjacent levels
and hence for all pairs.

## How small is small?

The derivative test has a finite counterpart. Suppose the extra force is
downward everywhere and bounded by $L$ times the original pull. The following
bounds include changes in the wavefunctions. For comparison, the last column
considers a force everywhere upward with the same bound.

| Maximum additional pull | Largest allowed drop of $1\to7$ | Largest allowed rise of $1\to6$ for an upward force |
| ----------------------- | ------------------------------: | --------------------------------------------------: |
| 0.5%                    |                        0.008 Hz |                                            0.008 Hz |
| 1%                      |                        0.033 Hz |                                            0.030 Hz |
| 2%                      |                        0.143 Hz |                                            0.126 Hz |

These are upper bounds rounded outwards. They allow some movement in the wrong
direction because we have bounded the errors of two separate energy estimates.
The calculation gives no example where it happens.

Here is how to get the bounds. Set $W(0)=0$. Use a comparison linear potential
of slope $s=1+c$, halfway between the extremal allowed slopes. For attraction
$c=L/2$, for repulsion $c=-L/2$. Rescale to its own Airy units. The operator in
those units is

$$
H=-\partial_x^2+x+V(x),\qquad
l\le V'\le u,\qquad l=-\frac{L}{2s},\quad u=\frac{L}{2s}.
$$

In this paragraph $x$ uses the new length unit. The eigenvalues $b_i$ are
bracketed by $(1+l)^{2/3}a_i$ and $(1+u)^{2/3}a_i$ by the variational principle.
In the unperturbed state $i$ the mean $r_i$ of $H$ lies between $(1+2l/3)a_i$
and $(1+2u/3)a_i$. Its variance is at most

$$
B_i=\max(l^2,u^2)\,\frac{4a_i^2}{45}.
$$

To see this, take two independent heights and use half the mean square of the
difference of their potentials. The slope bound reduces this to the variance of
height. The Airy moments are $\langle x\rangle=2a_i/3$ and
$\langle x^2\rangle=8a_i^2/15$. For a normalized real state $f$ they follow by
multiplying $f''=(x-a_i)f$ by $x^k f'$ and by $x^{k-1} f$ and integrating by
parts for $k=1,2$.

Let $\beta$ be the lower bracket for $b_{i+1}$ and $\alpha$ the upper bracket
for $b_{i-1}$. Whenever the denominators below are positive,

$$
r_i-\frac{B_i}{\beta-(1+2u/3)a_i}
\le b_i\le
r_i+\frac{B_i}{(1+2l/3)a_i-\alpha}.
$$

For $i=1$ use $b_1\le r_1$. For the lower bound take the expectation of
$(H-b_i)(H-\beta)$, which is nonnegative on the spectrum. For the upper bound
use $\alpha$ in place of $\beta$.

Subtract these bounds for the two levels. Use the ordered probabilities to bound
$r_q-r_p$ from below by $(1+2l/3)(a_q-a_p)$ for attraction and from above by
$(1+2u/3)(a_q-a_p)$ for repulsion. Convert back by multiplying by
$s^{2/3}g\ell/(2\pi h_*)$ in hertz. Subtract the original frequency. The
[calculation](../checks/neutron_scans.md) gives the table. A
[Lean check](https://github.com/mkanat/axioms/blob/main/physics/gravity/notes/checks/OrderedLevels.lean)
covers the algebraic inequalities. The differential equations and spectral
arguments above are assumptions of that check.

## What this rules out

Under these assumptions, a new weak attraction near the mirror is a bad way to
explain a downward shift of order a hertz. Making it a repulsion creates the
reverse problem for the earlier upward shift. There is no need to select or fit
a range for the new force to reach this conclusion.

The measurements are of transmitted counts under drive. To apply a bound to the
apparatus we still need a reliable inference from those counts to the undriven
energy gaps. A change to the reflecting boundary, a force that changes sign, a
velocity-dependent interaction or a different Rule for combining amplitudes
would require its own test.
