# From a transverse change to a light signal

> **[Traditional physics and experiments](../README.md)** · Transverse motion is
> translated into an observable signal using a light propagation model.

[Gravity](../../../README.md) · [Gravitational waves](../../topics/waves.md)

[The two flashes](wave_at_a_mark.md) · [Exact examples](../checks/pulses.md)

## One empty-space Rule in finite steps

In the [general comparison](../field/ten_velocities.md) set $A=1$ and $w=0$.
Split the drawing into a transverse pair $x$ and a longitudinal position $z$.
Let the response across the beam depend on the position of a traveling front,
$u=n-z$. Use $v=n+z$ here as a second coordinate. One gap per tick is the
reference speed of light. Write

$$
g(dX,dX)=-dn^2+dz^2+dx^{\mathsf T}Q(u)dx,\qquad Q=P^{\mathsf T}P.
$$

Use this form only on a region where $P$ is nonsingular. It describes a
[plane wave in Rosen coordinates](https://arxiv.org/abs/1502.03658), with
$-du\,dv$ for the first two terms in our normalization. Freely moving probes
initially at rest keep their drawing positions. One check is that every
connection coefficient with two lower $n$ indices vanishes in the first set of
coordinates. Local material comparisons of a transverse separation $x$ give the
squared length $|Px|^2$.

Choose the axes of that local report without a rotation, so $P^{\mathsf T}P'$ is
symmetric. Primes here refer to $u$. Equivalently $S=P'P^{-1}$ is symmetric. The
only connections in $(u,v,x)$ that can be nonzero, apart from symmetry, are

$$
\Gamma^i_{uj}=\tfrac12(Q^{-1}Q')_{ij}=(P^{-1}P')_{ij},
\qquad
\Gamma^v_{ij}=Q'_{ij}.
$$

The first of these also explains the rotation choice. The columns of $P^{-1}$
give transverse axes transported without turning along the resting probe. Put
$B=P^{-1}P'$. The only possible Ricci component is

$$
R_{uu}=-\operatorname{tr}(B'+B^2)
=-\operatorname{tr}(P''P^{-1}).
$$

Take the vacuum equation with zero background term. Consider continuous $P$ that
is affine from mark to mark. Its step on leaving front $j$ differs from its
arriving step by $K_jP_j$. Thus

$$
P_{j+1}-2P_j+P_{j-1}=K_j P_j.
$$

The jump in $S$ is $K_j$. Between fronts the symmetry condition persists since
$(P^{\mathsf T}P')'=P'^{\mathsf T}P'$. At each front it persists exactly when
$K_j$ is symmetric. The curvature integrated through the jump is
$-\operatorname{tr} K_j$. So **these and only these** jumps work within this
ansatz,

$$
K_j=\begin{pmatrix} a_j&b_j\\b_j&-a_j\end{pmatrix}.
$$

The finite equation can stand alone. The connection calculation explains why it
also gives exact, weak solutions of the smooth vacuum equation. Products at the
impulse are well defined here. The metric and its inverse are continuous, $B$
has finite one-sided limits and only its first derivative has an impulse. See
[Lecke, Steinbauer and Švarc](https://arxiv.org/abs/1310.1322) on continuous
geodesic velocities in these coordinates and
[Steinbauer](https://arxiv.org/abs/1811.10940) on the interpretation of the
stationary probes.

There is a distinction from a finite volume test. After one tick from rest,
$\det(I+K)=1-a^2-b^2$. The sum of the two changes of step per initial length is
zero. The finite change of area includes a product of those changes. Testing the
vacuum equation by requiring **unchanged area** would reject even this exact
solution.

## Why we can't put the cloud back at rest

During a straight interval of length $d$, starting with $S$ just after the
front, $P_1=(I+dS)P_0$. Stop before any focus. This requires $1+ds>0$ for each
eigenvalue $s$ of $S$, or equivalently $P_0^{\mathsf T}P_1$ positive definite.
Checking just the signs of the determinants at the two ends could miss two zero
crossings.

At the far end $S$ becomes $S(I+dS)^{-1}$. The change of its trace is

$$
-\sum_s \frac{d s^2}{1+ds}.
$$

It is strictly negative for $d>0$ unless $S=0$. Every vacuum jump preserves this
trace. Thus a cloud initially at rest, subjected to any nonzero jump followed by
a positive interval, cannot go back to rest in this chart. This is the
plane-wave case of focusing by shear. The conclusion is about the relative
motion reported by the transported rulers. The drawing labels are stationary
throughout.

## When can a flash get there?

Consider $u_1>u_0$. For a light ray $dv/du=x'^{\mathsf T}Q x'$. For a slower
signal the left side is larger. Fix the transverse endpoints and put

$$
J=\int_{u_0}^{u_1} Q^{-1}\,du,\qquad p=J^{-1}\Delta x.
$$

Integrate the nonnegative square $(x'-Q^{-1}p)^{\mathsf T}Q(x'-Q^{-1}p)$. It
proves

$$
\boxed{\Delta v\ \ge\ \Delta x^{\mathsf T}J^{-1}\Delta x.}
$$

The earliest boundary is attained by $x'=Q^{-1}p$, the geodesic with conserved
transverse momentum. This agrees with
[Harte's two-point formula](https://arxiv.org/abs/1502.03658). At fixed
endpoints and equal $z$, the left side increases with the reception mark while
the right side decreases. A strict inequality means a signal could already have
arrived. A detector can latch the first arrival.

How do we evaluate the integral without a continuum of readings? On a single
affine interval $P(u_0+t)=(I+tS)P_0$. Since $S$ is symmetric, the derivative of
$t(I+tS)^{-1}$ is $(I+tS)^{-2}$. Therefore

$$
\boxed{J_{\mathrm{interval}}=d(P_0^{\mathsf T}P_1)^{-1}.}
$$

Just add these matrices over the intervening intervals. This proves the
**exact** finite test. Splitting an interval anywhere inside it gives the same
sum. Another way to see the addition law is to minimize the sum of the two
quadratic costs over the common point between two intervals. The minimizer
splits $\Delta x$ into $J_1p$ and $J_2p$ with $p=(J_1+J_2)^{-1}\Delta x$. Thus
even the intermediate transverse crossings at marked $u$ can be calculated by
rational operations on rational data.

## The two lamps

Use the same $z$ for lamps and receiver, so a flight of duration $T$ has
$\Delta u=\Delta v=T$. Put $P=I$ at release. For a single front $K$ at release,
$P(T)=I+TK$ and $\Delta x=-Le$ with $|e|=1$. The arrival condition is

$$
T^2=L^2(1+Tk),\qquad k=e^{\mathsf T}Ke.
$$

The perpendicular unit direction gives $-k$, even when $e$ is not a principal
direction. This gives [the product and difference](wave_at_a_mark.md#why-nine).
If the first arm is a principal direction and the lamp emits at $u=v=0$, the
returning ray has

$$
x(u)=Le\frac{1-u/T}{1+ku},\qquad
v(u)=\left(\frac{T}{L}\right)^2\frac{u}{1+ku}.
$$

At release $dz/du=((T/L)^2-1)/2$. This gives the reason for broadcasting the
reply.

Now put the front $d$ ticks **after** release, with $0\le d<L$. Use principal
directions. Before the front the integral contributes $d$ along either arm.
Afterwards it contributes $(T-d)/(1+k(T-d))$. Thus

$$
T^2-L^2=k(T-d)(L^2-Td).
$$

Both arrivals have $T>d$ and $Td<L^2$. For the latter, if $k$ is positive the
equality excludes $Td\ge L^2$. If $k$ is negative the arm has contracted, so
$T<L$. Eliminate $k$ between the two equations. The result is

$$
(UV-L^2)\big[(U-d)(L^2-Vd)+(V-d)(L^2-Ud)\big]=0.
$$

The second factor is positive. The [Lean check](../../checks/WaveAtAMark.lean)
verifies the polynomial implication. The
[two-front examples](../checks/pulses.md) rule out extending the product to
general histories.

## Reconstructing a wave from the flights

A single flash goes out at $z=0$ at mark zero. How far has it got in the same
plane after $j$ ticks? Look along the three drawing directions $(1,0)$, $(0,1)$
and $(1,1)$. Measure the boundary point $re$ along each direction $e$, without
normalizing the diagonal. Each result gives

$$
e^{\mathsf T}J_j^{-1}e=j/r^2.
$$

The first two give the diagonal entries. Subtract their sum from the third and
halve to get the off-diagonal entry. Invert to get $J_j$. Set $J_0=0$. Start
with $P_0=I$ and zero arriving step. For one-tick intervals compute

$$
C_j=(J_{j+1}-J_j)^{-1},\quad
P_{j+1}=P_j^{-\mathsf T}C_j,\quad
K_j=(P_{j+1}-2P_j+P_{j-1})P_j^{-1}.
$$

Each $C_j$ must be positive definite. The inferred $K_j$ must be symmetric and
traceless. Symmetry follows automatically here from symmetric $C_j$ and the
initial condition. **Trace zero is a further test**. The construction also
predicts the boundary along every fourth direction.

This inverse calculation assumes ideal knowledge of the three squared boundary
positions at every mark. A finite row of receivers gives brackets. One can
propagate those brackets with bounds on the inverses when the matrices are well
conditioned. Close to a focus the inference can be very sensitive. The
three-detector test of [an actual merger](three_receivers.md) is a different
experiment.

## What the Observer can do

Take a finite part of the apparatus, a finite observation period and rational
initial data. We propose a specific finite representation.

1. Give each number its own open interval along a reference line with two fixed
   endpoint labels. Use disjoint intervals away from the apparatus and clock.
   Put $f=(1+r/(1+|r|))/2$. Store $r$ at the fraction $f$ along whichever half
   of the interval is in use. This is always strictly inside that half. Use the
   other half on the next write to this marker. The encoding is just
   bookkeeping. Any injective rational encoding with finite read and write
   procedures would do.
2. For a proposed rational position $p/q$ between $A$ and $B$, test
   $qX=(q-p)A+pB$ by
   [padded midpoint comparisons](../../../../gravity_from_similarity.md#92-how-to-compare-two-sums-of-steps).
   Enumerate signed integer numerators and positive denominators in order of
   increasing total absolute size until the test succeeds. A rational record
   made this way is found in finitely many questions. Requiring the same
   equality writes a marker by a single Change. No other marker can occupy its
   destination. Even when we write the same value again, the marker switches
   which endpoint it favors. That particular change of Similarity can trigger
   the write to the next marker. Integer arithmetic can use repeated counts.
3. Use the new [time mark](../../rules/gravity_and_the_present.md) to trigger
   the update. Keep the old records while updating a second set one Entity at a
   time. A front with data $a,b$ advances one reference gap in the $z$ direction
   per mark. Only the finite portion of the incoming train needed for the run
   has to be supplied. Read the arriving front, compute the next pair of arrows
   and update the sum $J$ for any pending flash. The last interval added at mark
   $j$ ends at $j$. For each designated receiver test the inequality and record
   the first yes.
4. All the comparisons can use the reference lines and positions defined
   relative to the newest mark. Add a copy of $T$ to both padded lists of each
   equality before completing the padding. It cancels in the equality and
   connects those questions to the current mark. A distance between two labels
   is recoverable by $AB^2=2TA^2+2TB^2-4T(A,B)^2$ with $T$ the newest mark. The
   two finite record sets may be interchanged only after all the new entries are
   ready.

This is a construction of the **sampled response**. It does not purport to move
a photon Entity through arbitrarily specified real positions at each tick. An
arrival between marks gives a bracket. Even at an exact arrival we have
postulated the registration Rule. The trigger, the role of the record labels and
the finite computing steps within a tick are physical assumptions. The same
issue arises for the [earlier constructions](../../axioms/finite_decisions.md).
We have no finite update here for arbitrary gravitational sources or for
intersecting beams.

[Exact checks](../checks/pulses.md) · [Three receivers](three_receivers.md) ·
[Sources](../verification.md#plane-waves-and-flashes)
