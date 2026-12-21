# How could a turning pair lose motion?

> **[Traditional physics and experiments](../README.md)** · The relation between
> changes of shape and orbital loss draws on the quadrupole radiation law.

[Gravity](../../../README.md) ·
[Early models of orbital decay](../../topics/early_orbits.md) ·
[What failed](../overview.md#what-we-stopped-pursuing)

_Research notes, December 20, 2026_

[What we can measure](orbit_and_shape.md) ·
[How large could the original ruler be?](../strength/ruler_limit.md)

The leading effects below pass the Double Pulsar comparison. Extending just
these terms to a faster pair fails a [test with GW170817](two_doublings.md).

Rotate a pair through half a turn about its center. Along any fixed ruler the
**squared** separation of its two projections has returned to its starting
value. It repeats twice in every orbit. The separation itself could have been
constant throughout.

The [earlier Rule](../early_rules/recorded_positions.md) took motion out chiefly
when the separation changed. Here we try making the change in **direction**
count too.

## One proposed step

Take two isolated compact groups of $N_A$ and $N_B$ material Entities. Use the
[mean position](../../rules/inertia.md#what-if-the-members-move-differently) of
each. Suppose their internal motions can be neglected in computing the relative
step. Measure lengths in gaps $h$ on the time ruler and use a tick as the unit
of duration. Put

$$
N=N_A+N_B,\qquad M=N\frac{U}{h},\qquad
\eta=\frac{N_A N_B}{N^2}.
$$

$M$ is a length in gaps, with $U$ the
[original ruler](../../rules/original_ruler.md). Let $x$ point from A to B,
$r=|x|$, $v=x-x_{\mathrm{old}}$ and $v_\perp=v-(x\cdot v)x/r^2$. A table of the
squared projections in three dimensions, with the mean over directions removed,
is

$$
Q=xx^{\mathsf T}-\frac{r^2}{3}I.
$$

For any unit direction $d$, $d^{\mathsf T}Qd=(d\cdot x)^2-r^2/3$. We assume
three spatial dimensions here. They enter the calculation of the loss.

At each new present let the relative step change by

$$
\boxed{
x_{\mathrm{next}}-2x+x_{\mathrm{old}}
=-\frac{M}{r^3}(1+3|v_\perp|^2)x
-\frac{2}{5}\eta M (D^5 Q)x
}.
$$

The first term gives the advance. The second gives the loss. For a relative
change $b$ give A the change $-N_B b/N$ and B the change $N_A b/N$. The
count-weighted center continues its previous step.

$D$ is an arithmetic instruction. Differentiate the expression using $Dx=v$ and
$Dv=-Mx/r^3$ each time. Thus the second term uses the unperturbed orbit to
estimate the loss at the present position. It needs **no future readings**. This
is the leading [Burke–Thorne reaction](https://arxiv.org/pdf/1705.07934#page=3).
It is one choice of local motion giving the measured average loss.

This is a proposal for slow, widely separated bodies with many ticks per orbit.
We compute the leading advance and leading dissipation separately. Other
corrections to the motion can exceed the loss during a single tick. We are
making no prediction of the exact path at that accuracy.

## Why three?

During the inward part alone, the two successive relative positions sweep out a
triangle. Its double area $L=|x\times v|$ stays constant because the step change
is parallel to $x$. In particular $|v_\perp|=L/r$.

Suppose we held $L$ fixed and brought the two groups together from very far
away. The inverse-square pull alone would do work $M/r$ per unit of reduced
inertia. Try multiplying this by the squared length of the step across the
present line in the
[recorded drawing](../early_rules/recorded_positions.md#the-geometric-choice).
It has a component of one along the time ruler and a component of $L/r$
sideways.

$$
W(r,L)=\frac{M}{r}\left(1+\frac{L^2}{r^2}\right),\qquad
\left.\frac{\partial W}{\partial r}\right|_L
=-\frac{M}{r^2}\left(1+3\frac{L^2}{r^2}\right).
$$

We chose the work and conservation of area as physical hypotheses. The
derivative then fixes the three. In the smooth approximation, the radial energy
$\dot r^2/2+L^2/(2r^2)-W$ stays constant for this part. We have specified radial
work at fixed $L$. Varying a velocity-dependent potential in an action would
require a separate calculation.

Write $u=1/r$, $p=L^2/M$ and use primes for derivatives with respect to the
orbital angle $\phi$. Since $\dot\phi=L/r^2$, the radial equation gives

$$
u''+u=\frac{1}{p}+3Mu^2.
$$

Start with $u=(1+e\cos\phi)/p$. Substituting in $3Mu^2$ gives a term
$(6Me/p^2)\cos\phi$. It adds $(3Me/p^2)\phi\sin\phi$ to $u$, the first change
from replacing $\cos\phi$ by $\cos((1-3M/p)\phi)$. Hence the direction of
closest approach turns **forward**. With $a$ the semimajor axis,
$p\simeq a(1-e^2)$ and $\beta=2\pi a/P\simeq\sqrt{M/a}$,

$$
k\simeq\frac{3M}{p}\simeq\frac{3\beta^2}{1-e^2}.
$$

## Why a fifth derivative?

Consider a proposed outgoing signal. For a direction $d$ keep only the
distortion in the plane perpendicular to $d$. Remove the part that stretches the
whole plane equally. For a symmetric trace-free table $S$, this gives

$$
B=I-dd^{\mathsf T},\qquad
T_d S=BSB-\tfrac12 B\,\mathrm{tr}(BS).
$$

Use the sum of squares of all entries as the squared size. Averaging over all
directions equally gives

$$
\left\langle |T_d S|^2\right\rangle_d
=|S|^2-2\left\langle |Sd|^2\right\rangle_d
+\tfrac12\left\langle(d^{\mathsf T}Sd)^2\right\rangle_d
=\frac25 |S|^2.
$$

In axes diagonalizing $S$, the needed averages are $1/3$ for $d_i^2$, $1/5$ for
$d_i^4$ and $1/15$ for $d_i^2d_j^2$ with $i\ne j$. The first two follow because
a component of a uniform direction is uniform on $[-1,1]$. Squaring
$\sum d_i^2=1$ gives the third.

Now **assume** the outgoing power per unit of reduced inertia is $\eta M/2$
times this directional average for $S=D^3Q$. The two displacements from the
count-weighted center are $-N_B x/N$ and $N_A x/N$. Squaring their projections
and counting the members gives the factor $N_A(N_B/N)^2+N_B(N_A/N)^2=N_A N_B/N$.
Multiplying by $U/h$ gives $\eta M$. The choice of what propagates, the third
derivative, and the normalization of its energy are physical input from the
quadrupole law. The angular average alone cannot tell us how much energy goes
out.

To check the energy change, write $A:B$ for the sum of the products of
corresponding entries. Its loss term $b_{\mathrm{loss}}$ gives

$$
v\cdot b_{\mathrm{loss}}
=-\frac{\eta M}{5}D^5Q:DQ.
$$

Indeed $DQ$ contains $xv^{\mathsf T}+vx^{\mathsf T}$ and a trace term that drops
out. Average over the unperturbed closed orbit. Integrating by parts twice moves
two derivatives to the right. Thus

$$
\left\langle v\cdot b_{\mathrm{loss}}\right\rangle
=-\frac{\eta M}{5}\left\langle |D^3 Q|^2\right\rangle .
$$

The loss is an average. The reaction can give energy back during part of an
orbit. Energy balance permits more than one local step.

[The later calculation](../waves/wave_power.md#what-comes-back-to-the-orbit)
uses the leading power from the wave equation and accounts for the endpoint
terms on a single step. It retains the weak loss and leaves the higher
corrections open.

## From the step to a period

Direct differentiation gives $|D^3 Q|^2=8M^2(12|v|^2-11\dot r^2)/(3r^4)$. In the
unperturbed ellipse put $r=p/(1+e\cos\phi)$, $\dot r=\sqrt{M/p}\,e\sin\phi$ and
$|v_\perp|=\sqrt{M/p}(1+e\cos\phi)$. Weight the average by $dt=r^2\,d\phi/L$.
The angular part reduces to

$$
\frac{1}{2\pi}\int_0^{2\pi}
\left[(1+e\cos\phi)^4+
\frac{e^2}{12}\sin^2\phi(1+e\cos\phi)^2\right]d\phi
=1+\frac{73}{24}e^2+\frac{37}{96}e^4.
$$

Use $E=-M/(2a)$ and $P=2\pi\sqrt{a^3/M}$ at this order. Then
$\dot P=3Pa\dot E/M$, giving

$$
-\dot P\simeq\frac{192\pi}{5}\eta\beta^5
\frac{1+73e^2/24+37e^4/96}{(1-e^2)^{7/2}}.
$$

Eliminating $\beta$ with the advance gives the
[test using the two observed orbits](orbit_and_shape.md#the-equation-we-can-test).
Multiplying the correction to the inward pull by a positive factor $\alpha$ and
the loss by $\lambda$ would make that test sensitive only to
$\lambda/\alpha^{5/2}$. Agreement cannot establish either postulate separately.

## Three releases

Use the same pair at the same distance $r$ in gaps. Let the last step be
perpendicular to the present line, with length $s$. At rest the inward change is
$A=M/r^2$. At the sideways setting it is $A(1+3s^2)$. Let $B(s)$ be the change
along the last step, positive for a gain.

When $x\cdot v=0$, the reaction in the [proposed step](#one-proposed-step) is
entirely sideways. The expression for $(D^5Q)x$ below reduces to a multiple of
$v$. Substitution gives

$$
B(s)=\frac{16}{5}\frac{\eta M^2}{r^3}s(Ar-3s^2).
$$

The sign changes at $3s^2=Ar$. Choose $6s^2=Ar$. Then $B(s)>0$ and
$B(2s)=-4B(s)$. These equalities still hold if we measure all the lengths in a
different unit. The prediction tests the specific choice of local reaction. The
average power alone would leave the sign at one reading open.

For an example with exact finite comparisons, take two individual Entities,
$U/h=3/128$, $r=128$ and $s=1/128$ in gaps. Then $M=3/64$ and $A=3/1048576$. All
inputs in the three preparations fall on subdivision endpoints in the
construction below. The sideways gain $B(s)$ is only $27/(5\cdot 2^{52})$ of a
gap.

[SidewaysStep.lean](../../checks/SidewaysStep.lean) verifies the work derivative
and the three-release identities given the proposed formulas.

## Can the Observer carry out the step?

The smooth equation describes a drawing. The
[finite-decision result](../../axioms/finite_decisions.md) rules out taking its
exact smooth fraction on an arbitrary interval at rest under the conditions
there. Here is one finite approximation for a separated pair.

1. Count $m=\lceil r\rceil$ gaps. For each of $U/h$, $r$, $|v|^2$ and
   $x\cdot v$, check for zero and keep the sign. Bracket the positive magnitude
   between consecutive powers of two by doubling or halving. Divide that
   interval into $m$ equal parts and use the lower endpoint of the part
   containing the magnitude, including its left endpoint. Each nonzero input has
   relative error at most $1/m$.
2. These are comparisons to rationals. For the dot product use
   $4x\cdot v=|x+v|^2-|x-v|^2$. To compare a difference of squared lengths to
   rational $b$ in gap units, append perpendicular time components $(b-1)/2$ to
   the first and $(b+1)/2$ to the second and compare lengths. Their added
   squares differ by $-b$. The
   [sum construction](../../../../gravity_from_similarity.md#92-how-to-compare-two-sums-of-steps)
   represents the two rational vectors from a common base after clearing
   denominators and padding both lists equally.
3. Compute the coefficients on the **actual** $x$ and $v$ with rational
   arithmetic. For example write $z=M/r^3$, $s=x\cdot v/r^2$, $w=|v|^2/r^2$.
   Then $Dz=-3sz$, $Ds=w-z-2s^2$, $Dw=-2s(z+w)$ and

$$
(D^5Q)x=zr^2\left[
\left(100s^3-72sw-\frac83sz\right)x+
\left(24w-8z-60s^2\right)v\right].
$$

Use $|v_\perp|^2=r^2(w-s^2)$, replacing a negative rounding residue by zero. The
resulting step is a rational combination of the records. Split it by the count
ratio and
[move one Entity at a time](../../../../gravity_from_similarity.md#93-how-to-move-one-body-at-a-time)
when the destinations are distinct.

Using $m$ subdivisions is one choice. The comparison above tests the many-tick
smooth limit. The error bound is for the inputs at one tick. We have no proof of
long-term tracking for every rounded trajectory.

### Does rounding change the turn?

It can. In a [numerical trial](../../checks/rounded_orbit.py) start two equal
groups at closest approach on a reference ellipse with $e=0.2$, $U/h=0.001$ and
$a=N$ in gaps. Increasing the total count and the orbit size together keeps
$M/a$ fixed. Compare each rounded orbit with a second run using unrounded
coefficients at the same tick interval.

| Total count | Ticks per orbit, approximately | Extra turn, smooth | Extra turn, rounded |
| ----------: | -----------------------------: | -----------------: | ------------------: |
|          64 |                         12,645 |           0.003150 |            0.008224 |
|         640 |                        126,451 |           0.003150 |            0.004517 |
|       6,400 |                      1,264,509 |           0.003150 |            0.003278 |
|      64,000 |                     12,645,090 |           0.003150 |            0.003145 |

The two estimates differ by about 0.16% in the last trial. These are artificial
pairs. Both runs use floating-point arithmetic and interpolate the next closest
approach from the radial motion. The table tests one revolution and one choice
of how to round.

[Check the step and orbital averages](../../checks/orbit_and_shape.py) ·
[Sources](../verification.md#the-turn-and-shrinkage-of-an-orbit)
