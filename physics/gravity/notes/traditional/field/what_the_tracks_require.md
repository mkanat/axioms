# What the tracks require

> **[Traditional physics and experiments](../README.md)** · Constraints on the
> field use the assumed motion of probes and the smooth description of their
> tracks.

[Gravity](../../../README.md) ·
[What changes when it arrives?](../../topics/field.md)

[One collision](one_collision.md) · [Checks](../checks/collision.md)

Use the leading weak response and look very far from a localized encounter. We
need the bodies to be coasting before and after it. We can allow a short period
of complicated motion in between. For the first calculation there are just two
massive tracks on each side. Any extra contribution during the encounter dies
away at both ends of the received signal.

Take the large-distance limit at fixed arrival delay $u=t-r$ first. Then compare
early and late $u$. Otherwise a body coasting for long enough could come right
up to the detector.

## The stretch we need

Put the receiver at $r\boldsymbol n$ with $|\boldsymbol n|=1$. Write
$h_{ij}=H_{ij}(u,\boldsymbol n)/r+O(r^{-2})$ for the change in the spatial
entries of the step comparison. To leading order a spatial derivative acting on
the signal is $-n_i\partial_u$. Thus
[twice the sum of the three discrepancies](small_squares.md#which-part-of-the-signal-can-change-the-sum)
is

$$
\partial_i\partial_j h_{ij}-\Delta h_{ii}
=-\frac1r\partial_u^2[(\delta_{ij}-n_i n_j)H_{ij}]+O(r^{-2}).
$$

The bracket is the sum on the two transverse axes. To first order the fractional
length changes have an extra common factor $1/(2r)$. At this order a change of
labels adds terms with an index along $\boldsymbol n$ to the varying spatial
signal. The transverse sum kills those terms.

Our vacuum Rule requires the second derivative to vanish. A linear function that
settles to constants at either end has the **same** constant at both ends. This
also works for an ideal sharp turn if we take derivatives of the jump as
distributions. Equality of the endpoints is necessary. It alone would let a
temporary excursion through, so is a weaker requirement than the full Rule.

## Evaluate one end

For each track let $s=|\boldsymbol v|^2<1$, $x=\boldsymbol n\cdot\boldsymbol v$,
$g_v=1/\sqrt{1-s}$ and $e=M g_v$. Here $s$ denotes squared speed. In
[six readings](../propagation/six_readings.md) it denoted the spare square of a
trial.

Evaluate the change on a purely spatial unit trial $\boldsymbol w$ in our
laboratory. In the source drawing the squared duration is
$g_v^2(\boldsymbol v\cdot\boldsymbol w)^2$. The squared distance is one more.
The
[distance to the coasting line](../propagation/moving_pull.md#what-arrives-from-a-moving-source)
is $g_v r(1-x)+O(1)$. Substitution in the proposed reduction gives

$$
H_{ij}=\frac{2e}{1-x}
\left[(1+\lambda)v_i v_j+\lambda(1-s)\delta_{ij}\right].
$$

No identification of $M$ with inertial mass has been used. Half the transverse
sum is $eF_\lambda$, where

$$
\begin{aligned}
F_\lambda(s,x)
&=\frac{(1+\lambda)(s-x^2)+2\lambda(1-s)}{1-x}\\
&=(1+\lambda)(1+x)+(\lambda-1)\frac{1-s}{1-x}.
\end{aligned}
$$

Keep the trace here. Projecting it out by hand would lose the entire test. The
last section gives a check using the shear that survives.

## Four views

Let the incoming velocities be nonzero and opposite in direction. Let the
outgoing velocities lie on a different line. In the plane perpendicular to the
outgoing line the two outgoing $x$'s are both zero. Choose one axis in this
plane along the projection of the incoming line, the other perpendicular to it.
Take views whose first components are $t/2$ for $t=-1,0,1,2$. Complete each to a
unit vector along the other axis.

For the incoming tracks we have $x_1=at,\ x_2=bt$, with $a$ positive and $b$
negative. The incoming minus outgoing half-sum must have the form

$$
A+Bt+\frac C{1-at}+\frac D{1-bt}=0,\qquad
C=e_1(\lambda_1-1)(1-s_1),\quad
D=e_2(\lambda_2-1)(1-s_2).
$$

Multiply by the two denominators. Neither vanishes in the four views. A
polynomial of degree at most three vanishing four times is identically zero.
Evaluate the **polynomial** at $1/a$ and $1/b$. We get $C(1-b/a)=0$ and
$D(1-a/b)=0$. Those evaluations are just algebra. They needn't be physical
directions.

Each strength is nonzero and each speed is below one. Therefore
$\lambda_1=\lambda_2=1$. Exchange the two pairs of tracks to get the same
statement on the way out when both outgoing velocities are nonzero and opposite
in direction. A view perpendicular to both lines can be shared.
[Lean verifies the algebra](../../checks/Collision.lean).

If the lines coincide, this choice of views tells us nothing. A body that cannot
participate in a suitable encounter would need a separate argument. Using the
result for another encounter assumes the response on a track belongs to the body
in that state, independently of what it will collide with.

## Which bodies can we compare?

For the whole square, $F_1=2(1+x)$. In **any** encounter with all tracks of this
kind, equality of the two sums for opposite views on each of three axes gives

$$
\sum_{\mathrm{out}} M_i U_i=\sum_{\mathrm{in}} M_i U_i,\qquad
U_i=g_i(1,\boldsymbol v_i).
$$

At a point where straight tracks meet, attach to each track the flux
$M_i U_i^a U_i^b$ integrated along it per unit of its rest duration, with a
delta function locating each event. Its divergence is a point term. To see this,
apply the divergence to a smooth test function of compact support. The factor
$U_i^a\partial_a$ differentiates along the line. Integrating the negative of
that derivative gives the starting value minus the ending value. At the meeting
the coefficient is precisely the outgoing sum minus the incoming one.

Thus this flux is conserved through such a meeting. The earlier
[calculation for conserved sources](small_squares.md) now applies to the tracks.
It supplies a check in the other direction. This reasoning does not construct
the stress in a wall or the energy in gravity itself.

Now take two stable bodies whose own rest strengths and inertias are unchanged
in an elastic collision. Suppose ordinary momentum measurements also give
balance with inertias $m_i$. Take a component for which the changes $X,Y$ in the
two $U$'s are nonzero. We have

$$
M_1 X+M_2 Y=0,\qquad m_1 X+m_2 Y=0.
$$

Eliminating $X,Y$ gives $M_1/m_1=M_2/m_2$. The second balance is independent
physical input. At low speed ordinary inertial measurements suffice by taking
the leading nonzero changes. Each comparison joins two bodies. All members of a
connected set then share **one** conversion $\chi$ with $M_i=\chi m_i$.

There is a related issue about the **response** of a falling body. Suppose
acceleration at release from rest is $k_i$ times the gradient of the partner's
potential. In an isolated slow pair with no other momentum transfer at this
order, balance requires $m_1k_1 M_2=m_2k_2 M_1$. The result above makes the
$k_i$ equal too. Our
[local repeat Rule](the_whole_step.md#where-does-the-body-go) uses $k_i=1$. The
separate [free-fall test](https://arxiv.org/abs/2209.15487) compares responses
to the same source.

## Other ways out

Let a track approach signal speed with finite $e$. Away from the direction of
travel the same calculation at $\lambda=1$ still gives $2e(1+x)$ for the half
sum. **If** this prescription extends to light, a resting Collection sending two
equal flashes in opposite directions, each of strength $e_\gamma$, must lose
$2e_\gamma$ of rest strength. For a single flash the recoil term also matters.
The coasting rest drawing used above doesn't exist for a flash. This extension
requires a new hypothesis.

If additional outgoing tracks go unrecorded, it is the sum over **all** tracks
that has to balance. In particular, radiation whose energy is appreciable at the
order being calculated needs its own account. We have ignored gravitational
self-interaction throughout.

## Check the part that can remain

Project the difference in $H_{ij}$ into the two transverse directions and
subtract half that plane's trace on each diagonal. With $M_i=\chi m_i$ we obtain
the permanent shear

$$
\Delta h^{\mathrm{TT}}_{ij}
=\frac{4\chi}{r}\left[
\Delta\sum_k\frac{m_k g_k v_{ki}v_{kj}}
{1-\boldsymbol n\cdot\boldsymbol v_k}
\right]^{\mathrm{TT}}.
$$

This is the ordinary linear memory formula in
[Favata's review](https://arxiv.org/abs/1003.3486). In the example, set $M_1=5$
and $M_2=9$ in a common length unit and look from above. The incoming sum of
$e v^2$ is $48/13$, along the horizontal axis. The outgoing sum has the same
size along the vertical one. The two changes in $h$ are $-192/(13r)$ and
$+192/(13r)$. The trace is zero although the picture changes.

The connection to earlier physics goes beyond the final formula.
[Weinberg in 1964](https://doi.org/10.1103/PhysRev.135.B1049) derived a
universality result using assumptions about scattering amplitudes and a massless
spin-two particle. Here the starting hypotheses are classical coasting responses
and an empty-space rule for physical rulers. The shared idea is to ask which
assignments to individual bodies are consistent when their contributions meet.

[Reproduce the calculations](../checks/collision.md) ·
[Sources](../verification.md#one-collision)
