# Empty space at every mark

> **[Traditional physics and experiments](../README.md)** · This tests an
> empty-space condition on a moving field with specified phase and propagation
> laws.

[Gravity](../../../README.md) ·
[What changes when it arrives?](../../topics/field.md)

[One moving step](../../rules/one_moving_step.md) ·
[The spatial pattern](../propagation/twice_the_track.md)

Can the same Rule that carries the change keep the
[three little squares](small_squares.md) balanced in empty space? Try to require
this at the marks themselves.

Start with a body that moves in a straight line. For the moment we won't assume
how the size of its contribution changes with its speed. We won't even need to
put a working timepiece on it.

## One coasting body

The [layers](../propagation/twice_the_track.md#draw-the-answer) of a long
straight history fit together. Well behind the first front their common density,
multiplied by $4\pi$, is

$$
Y=\frac1{\sqrt{w_\parallel^2+c|\boldsymbol w_\perp|^2}},
\qquad c=1-|\boldsymbol v|^2.
$$

Here $\boldsymbol w$ is separation from the body's current position, resolved
along and across its velocity $\boldsymbol v$. Use the signal speed as one.

We need to say what this response changes in the spatial measurements. Assume
the body has no preferred direction of its own and each component uses this same
pattern. For the symmetric array $h_{ij}$ giving the change of **squared**
lengths, the most general weights with symmetry around the line of motion are

$$
h_{ij}=(A\delta_{ij}+B v_i v_j)Y.
$$

There are just two weights because the two transverse directions are alike. Here
$A,B$ are coefficients of the spatial comparison, independent of position. The
two end patterns in the preceding note are already fixed.

Twice the sum of the small-square discrepancies is
$L=\partial_i\partial_j h_{ij}-\nabla^2 h_{ii}$, to first order. Substitute.

$$
L=B(\boldsymbol v\cdot\nabla)^2Y-(2A+B|\boldsymbol v|^2)\nabla^2Y .
$$

Off the body, $(\boldsymbol v\cdot\nabla)^2Y=\nabla^2Y$. To check, stretch both
transverse coordinates by $\sqrt c$. Then $Y$ is an ordinary reciprocal radius
and its three second derivatives in the stretched drawing sum to zero. On the
line of motion at distance $d>0$ we have $\nabla^2Y=2|\boldsymbol v|^2/d^3$. For
**any nonzero speed**, cancellation in empty space now requires

$$
\boxed{2A=B(1-|\boldsymbol v|^2).}
$$

This is already enough to choose the [whole square](two_squares.md). In the
earlier notation the two weights from a trial $t'^2+\lambda|\boldsymbol x'|^2$
in the body's drawing are $A=2e\lambda c$, $B=2e(1+\lambda)$ with $e=M/\sqrt c$.
Substitution gives $2\lambda=1+\lambda$. A stationary source alone, examined
only in its own drawing, would miss this test.

From here we can take a different route. Leave $B=4e$ **unknown** as a function
of speed and material. The four is a convention for naming it. At zero speed use
the continuous isotropic extension $A=2e$. The result is

$$
\boxed{h_{ij}=2e(c\delta_{ij}+2v_i v_j)Y.}
$$

The next argument uses only this spatial result. No energy or momentum
conservation has been assumed.

## The two ends of a step

Take one segment from the origin to $\boldsymbol v$, begun $m$ marks ago. Use
the same spatial coefficients on its layer. Let $H_m$ be the pattern _before_
multiplying by $4\pi$, tested on $\exp(\boldsymbol k\cdot\boldsymbol x)$ as in
[the preceding calculation](../propagation/twice_the_track.md#draw-the-answer).
On this test each spatial derivative contributes $-k_i$ by integration by parts.
Put $a=\boldsymbol k\cdot\boldsymbol v$ and $q=|\boldsymbol k|$.

Under the test, the contribution of the whole layer to $L/(16\pi)$ is

$$
\begin{aligned}
e(a^2-q^2) H_m
&=e\left[e^a(C_{m-1}+aK_{m-1})-(C_m+aK_m)\right].
\end{aligned}
$$

The equality is the formula for $H_m$ with the sign reversed. It says something
very simple. **Only the two ends survive.** Each end contributes a sphere with
the age and position of that end. The factor $e^a$ moves the second sphere from
the origin to the finish. The signs are opposite.

At a shared endpoint of age $j$ use coordinates centered there. Add the finishes
of all tracks arriving at the point and subtract the starts of all tracks
leaving. The result from that join is

$$
C_j\,\delta e+K_j\,\boldsymbol k\cdot\delta\boldsymbol p ,
$$

where $\delta e$ is the sum of incoming $e$ minus the sum of outgoing $e$, and
$\delta\boldsymbol p$ is the corresponding difference for $e\boldsymbol v$.

## Could a bad join go unnoticed?

Suppose the join is isolated. No other disturbance compensates for it and the
sphere it sends out passes through empty space. We apply the vacuum Rule even to
a sharp front by testing it against smooth spatial weights. The two patterns
$K_j$ and $C_j$ are supported on the sphere and include a radial derivative in
the case of $C_j$. An ordinary pointwise test away from the front would overlook
them.

- Add up the result on that sphere. At $\boldsymbol k=0$ we get $\delta e$.
- Weight by each spatial position in turn. The three first powers together give
  $j\,\delta\boldsymbol p$, since $C_j$ has no first power and $K_j$ starts with
  $j$.

For any positive age these tests require

$$
\boxed{\delta e=0,\qquad\delta\boldsymbol p=0.}
$$

Conversely those two equalities cancel the entire contribution at **every**
subsequent mark, for all the powers at once. This is the same balance we found
from [the distant views of a collision](one_collision.md).

At the present end $C_0=1$ and $K_0=0$. We are left just with $e$ at the body's
actual position. Thus for the spatial comparison the result is

$$
\boxed{L_n=16\pi\sum_i e_i\,\delta_{\boldsymbol x_i(n)}.}
$$

This last $\delta$ denotes a unit point mass. The equation presumes balanced
past joins and compatible initial data. Simply starting a source from nothing
would leave an extra expanding sphere. We can also compare two histories that
agree up to a collision, so that all earlier contributions subtract out.

## What have we used?

We used straight recorded steps, adding weak contributions, the
[doubling test](../propagation/twice_the_track.md), one common pattern with
coefficients depending only on a body's state, and cancellation of the spatial
discrepancies throughout empty space. We used no differential equation in time.
We did take spatial derivatives in the drawing and require the cancellation
through a wavefront. A finite set of actual square measurements would test only
part of that requirement.

This gives a particular answer to the problem of keeping constraints true when
advancing a calculation by steps. See
[Di Bartolo, Gambini and Pullin](https://arxiv.org/abs/gr-qc/0404052) and
[Meier](https://arxiv.org/abs/astro-ph/0312052) for other treatments of that
problem. Our argument covers the linear spatial constraint for these tracks. It
doesn't supply a nonlinear update for interacting fields.

[How does $e$ change with speed?](fast_source.md) ·
[Balanced and unbalanced checks](../checks/track.md)

## Four pairs of ends

[Two collisions](one_collision.md#what-happens-between-two-collisions) ·
[The earlier receiver calculation](../propagation/twice_the_track.md#move-the-receiver)
· [Finite procedure](../checks/track.md#four-pairs-of-ends)

Let two groups of bodies stay apart. Inside each group the bodies can turn,
collide or split. Use the unperturbed tracks, with a finite number of straight
pieces. Calculate only the effect of one group on the other, to first order in
the strengths.

A difficulty with
[the coasting answer](../propagation/twice_the_track.md#both-bodies-move) is
that it compares the two bodies at one mark. After a turn the body on the other
side might still be receiving the old motion. Instead **compare the ends of the
pieces**.

For one piece $a$ in the first group and one piece $b$ in the second, let
subscripts 0 and 1 mean start and finish. Stop the records at the present. For
any answer $F$ about a pair of ends write

$$
[F]=F(a_1,b_1)-F(a_1,b_0)-F(a_0,b_1)+F(a_0,b_0).
$$

Use the motions of the two pieces at **all four** comparisons. If a straight
piece is split into two, the new terms at the join cancel. If the motion changes
at the join, the terms can differ.

### One pair of ends

Write $T$ for the date of the first end minus that of the second, $X$ for the
same difference of positions. Let $v,w$ be the two motions per tick, both slower
than the signal. Use the following shorthand for sums and differences of squares
in the drawing,

$$
Z=(T,X),\quad V=(1,v),\quad W=(1,w),\qquad
(t,x)\cdot(l,y)=tl-x\cdot y .
$$

We use the positive time sign here. Products of spatial vectors alone are
ordinary dot products. Put

$$
\begin{aligned}
s&=V\cdot V,\quad c=W\cdot W,\quad q=V\cdot W,\quad
Y=-Z\cdot Z,\\
a&=V\cdot Z,\quad b=W\cdot Z,\quad
r=\sqrt{sY+a^2},\quad h=\sqrt{cY+b^2},\\
C&=\chi b_1 b_2 (2q^2-sc)/\sqrt{sc}.
\end{aligned}
$$

Here $b_1,b_2$ are the two rest energies in phase units. For $Y>0$ neither end
can have received news of the other. In that case use the energy and momentum

$$
\boxed{
R=\frac C{qY+ab+rh}\left(
\frac{Y V+a Z}{r}+\frac{Y W+b Z}{h}
\right).
}
$$

Use $R=0$ for $Y<0$. On a front take the reading just after arrival, also zero.
We keep the groups out of contact and exclude a collision exactly on the other
collision's front. For two bodies already coasting at setup we can use the two
present ends alone for that part of the answer. For
[changes from a reference run](one_collision.md#what-happens-between-two-collisions)
only the changed pieces are needed.

Why this fraction? We want its rate of change to account for the two pulls. For
example the phase coming from the second line in the first body's calculation is
$C/h$ per tick when present. Indeed $h^2=c|X-Tw|^2+
[w\cdot(X-Tw)]^2$. Try a quantity with these three projections for $Y>0$,

$$
V\cdot R=C/h,\qquad W\cdot R=C/r,\qquad Z\cdot R=0 .
$$

The last condition has a picture. In any direction $n$ in which news from both
ends reaches a very distant receiver at the same date, $T=n\cdot X$. Thus
$(1,n)$ has zero product with $Z$. We
[calculate the sum over those directions](../waves/wave_power.md#when-two-turns-send-out-waves)
independently below.

Use just $V,W,Z$ for the answer. To get the zero projection form $Y V+a Z$ and
$Y W+b Z$. Their products with $V$ are $r^2$ and $qY+ab$. With $W$ they give
$qY+ab$ and $h^2$. Divide by $r$ and $h$ respectively and add. The other two
projections now fix the common factor. The denominator is positive since
$rh>|ab|$. These projections specify at most one answer in this span. A
difference would be perpendicular to itself and to $V$. Since $|v|<1$ this
requires it to vanish. No division by a relative velocity is needed.

### Why only the earlier step can act

Advance the first end along its trial. In the part with $Y>0$, $r$ stays
constant. Differentiating the three projections gives

$$
\dot R=C\frac{cZ-bW}{h^3}
=(\partial_T,-\nabla_X)(C/h).
$$

For instance the projection on $Z$ is $-C/h$ because $\dot Z=V$. The derivative
stays in the same span. On approaching an arrival with $T=|X|>0$ the left limit
is

$$
R=\frac{C(1,n)}{b(1-v\cdot n)},\qquad n=X/|X|.
$$

Dropping this term at arrival gives the derivative of the switch too.
Equivalently differentiate $(C/h)$ times the indicator of $Y>0$, with the
gradient taken at fixed date. The formula on the other side follows by
exchanging ends.

Now keep the second piece fixed in the past. Its two ends have the **same** $h$
wherever we use their common motion. The difference of the two indicators is one
just when the starting front has arrived and the finishing front hasn't. Thus
for the first body the derivative of the difference of the two $R$ readings is
$(\partial_t,-\nabla)A$ where $A$ is the arriving phase per tick, including the
switches. This explains why a nonzero individual term for two separated ends
can't transmit an early change.

Use $p=e v$, $e=b_1/\sqrt s$ and $D=\partial_v A$ at fixed position.
[The receiver equations](../propagation/twice_the_track.md#the-two-phase-rates)
give

$$
\frac{d}{dt}(e+v\cdot D-A,\ p+D)=(-\partial_t A,\nabla A).
$$

The two derivatives cancel. For one completed source piece and one later
receiving step the change on the body side is **$-[R]$**. For two histories add
$[R]$ once per pair of pieces across the groups. Each moving present end
accounts for what its body receives. At a turn require the sums of the displayed
body quantities to agree on entry and exit, with the external comparison
included. This is a condition on the collision Rule. The pieces that start there
initially have zero length, hence zero rectangular sum.

This establishes balance for the terms shared by the groups. It excludes
interactions within each group, including a body's response to its own change.
It uses the recorded paths. No step that begins after the present enters the
calculation.

### One phase gives both changes

Use $\lambda=q/\sqrt{sc}$. For $Y>0$ put

$$
z=\frac{a\sqrt c+b\sqrt s}{r\sqrt c+h\sqrt s}.
$$

For $Y\le0$ use the sign of $T$. With the
[triangle series](../propagation/twice_the_track.md#use-the-same-triangle)
$F(k)=\sum_{i\ge0}k^i/(2i+1)$, set

$$
\Phi=2\chi b_1 b_2\frac{2\lambda^2-1}{\lambda+1}
z F\left(\frac{\lambda-1}{\lambda+1}z^2\right).
$$

The argument is strictly below one. The expression is continuous at the front.
Its derivative $(\partial_T,-\nabla_X)\Phi$ is $R$ away from the front. To check
this for $Y>0$, use

$$
\theta=\mathrm{arsinh}\frac{a}{\sqrt{sY}}+
\mathrm{arsinh}\frac{b}{\sqrt{cY}},\quad z=\tanh(\theta/2).
$$

Differentiating gives $\Phi_\theta=CY/(qY+ab+rh)$ and
$(\partial_T,-\nabla_X)\theta=(V+aZ/Y)/r+(W+bZ/Y)/h$. On the other side $\Phi$
is independent of the end positions and dates. Take the one-sided reading after
arrival for $R$.

For a completed source and a later trial with starting position $P$, the first
projection gives $d\Phi/dt=C/h$ on the side with $Y>0$. Subtract the two source
ends as before. **The extra phase on the trial is $I=[\Phi]$.** For a trial of
one tick let $U=I_3-vv^{\mathsf T}$, with $I_3$ the spatial identity. The
corrections to the step ready to repeat and to the distance traveled are

$$
\boxed{\begin{aligned}
\Delta v&=\frac{U}{e}\left(\nabla_P I+D(0)-D(1)\right),\\
\Delta x&=\frac{U}{e}\left(\nabla_P I-\partial_v I+D(0)\right).
\end{aligned}}
$$

To see why, write the phase as a sum along $P+yv$. Differentiating with respect
to $v$ gives the integral of $D+y\nabla A$. The subtraction in $\Delta x$
weights the spatial push by $1-y$, exactly as in
[the original calculation](../propagation/twice_the_track.md#use-the-same-triangle).
When an endpoint lies on a switch, evaluate derivatives of the individual ends
with the same after-arrival convention. A new front at the last mark can change
the motion and leave the traveled distance unchanged.

### What about turning?

There is a similar answer for the other six balances. Put $X_a=(t_a,x_a)$ for
the first end and use the antisymmetric product
$(H\wedge J)^{ij}=H^iJ^j-H^jJ^i$. For each pair of ends also take

$$
N=X_a\wedge R+V\wedge\partial^V\Phi
=X_b\wedge R-W\wedge\partial^W\Phi .
$$

The derivatives here have their spatial entries negated. Temporarily allow the
time entries of $V,W$ to vary as well in all the products defining $\Phi$. The
two expressions agree because $\Phi$ depends only on the products of $Z,V,W$.
The three antisymmetric derivatives acting together give zero. Use $[N]$ with
the same signs. Its spatial entries give the turning contribution and its
space-time entries give the first moment of energy minus date times momentum.

For example differentiating along the first piece gives
$X_a\wedge\dot R+V\wedge\partial^V(C/h)$ on the side with $Y>0$. The $V\wedge R$
from moving $X_a$ cancels against the one from differentiating $V\cdot R$ with
respect to $V$. When the second end is subtracted, the second term becomes
$V\wedge\partial^V A$. Homogeneity of $A$ in $V$ gives
$-\partial^V A=(v\cdot D-A,D)$, exactly the body correction. Thus $[N]$ cancels
the change of the corresponding body moments. At a common collision position the
body balance already required suffices.

### What the Observer has to do

Only the two step lengths, four distances between their ends and their dates are
needed. The products are shorthand for subtractions of squares. The
[finite code](../../checks/four_ends.py) asks which ends have arrived, including
ties. It brackets the six lengths, rounds arithmetic outward and uses the
[same precision Rule](../propagation/twice_the_track.md#finish-in-finitely-many-decisions)
as before. It evaluates expressions for the derivatives, without taking a limit
of trial changes.

[The checks](../checks/track.md#four-pairs-of-ends) include the limiting motion
of light and explain the error bounds. The exact balances above are statements
about the smooth first correction. Independently rounded readings need only
agree within their combined errors. The two-collision test uses floating
arithmetic for the totals.

This construction uses the [weak response](../propagation/six_readings.md), the
free repetition Rule and the common conversion $\chi$. It doesn't fix that
conversion.
[Earlier work on trajectory formulas](../verification.md#balance-through-a-turn)
uses other assumptions about which tracks enter the calculation.
