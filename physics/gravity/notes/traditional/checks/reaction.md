# Balance on one step of an orbit

> **[Traditional physics and experiments](../README.md)** · The wave and orbital
> equations are physical inputs. A separate construction theorem tests whether
> the requested step can be forced.

[Motion and interpretation](../waves/wave_power.md#what-comes-back-to-the-orbit)
· [Numerical Rule](../../checks/radiating.py) ·
[Algebra](../../checks/Reaction.lean) ·
[Sources](../verification.md#loss-over-a-resolved-turn)

Here are the assumptions specific to this calculation.

- Use the
  [weak inverse square](../strength/source_strength.md#how-the-source-enters-the-new-rule)
  for the conservative orbit of two bodies. Keep just the leading radiative
  correction. Use one tick and one signal gap as the units of the drawing.
- Use the
  [whole pair](../strength/bound_sources.md#an-answer-using-three-size-readings)
  to define the change of shape. In the slow-motion approximation keep the two
  rest energies at their positions in the second moment. Stresses matter to
  momentum transfer. The choice of how to approximate the time derivatives of
  the whole moment is a further proposal.
- Apply the
  [weak quadrupole power](../waves/wave_power.md#from-a-source-to-those-two-changes)
  to third differences of that moment. Work per unit of reduced inertia.
  $M=M_1+M_2$, $g=M_1M_2/(5M)$ and $M_i=\chi b_i$. We neglect later reflections
  or incoming waves.

To count powers of the reaction, multiply $g$ alone by a bookkeeping variable
$\epsilon$ with $M$ fixed. Retain the coefficient linear in $\epsilon$. Set
$\epsilon=1$ at the end. This separates the accuracy of the motion Rule from
rounding and from omitted corrections to the gravitational field.

## Why use these five coefficients?

Take one entry of the quadrupole $Q_j=x_j x_j^{\mathsf T}-|x_j|^2 I/3$ and its
change $U_j=Q_{j+1}-Q_j$. Write $\delta U_j=U_{j+1}-2U_j+U_{j-1}$. If
$S=\delta U$ is what enters the power, require the work of a linear response $T$
to give

$$
\sum_j U_j T_j = \sum_j S_j^2
$$

for **every** finite string of increments, extended by zeros. This is stronger
than checking actual orbits. Assume the same coefficients on every step and a
fixed finite list of lags, $T_j=\sum_k c_k U_{j+k}$.

A single unit increment produces $1,-2,1$ in $S$. Its squared sum is six, so
$c_0=6$. Two unit increments give the following tests.

| Separation | Nonzero pattern including intervening zeros | Squared sum | $c_k+c_{-k}$ |
| ---------- | ------------------------------------------- | ----------: | -----------: |
| 1          | $1,-1,-1,1$                                 |           4 |         $-8$ |
| 2          | $1,-2,2,-2,1$                               |          14 |          $2$ |
| 3 or more  | Two separate copies                         |          12 |          $0$ |

Choose the response to reverse when the trial motion is reversed. Since $U$
already reverses sign, this means $c_k=c_{-k}$. The result is

$$
T_j=U_{j-2}-4U_{j-1}+6U_j-4U_{j+1}+U_{j+2}
=\delta S_j.
$$

Allowing an antisymmetric part leaves its coefficients undetermined by the total
work. There is a reason to avoid the particular choice using only the present
and past increments. The tests would make that response
$6U_j-8U_{j-1}+2U_{j-2}$. On a linear ramp of slope $d$ it gives $4d$. Even a
freely coasting pair has a quadratic $Q$ and a linear $U$. We want zero response
there. This rules out that restricted use of past increments. Other nonlinear
Rules and other assignments of the power are possible.

In the construction we use the symmetric list on **trial** positions computed
from the present. A collision with a third body during one of the trial steps
would invalidate the two-body approximation. No actual incoming information from
a later mark enters.

## Two balances

Let $x,v$ be the present separation and relative velocity, and $y,w$ the next.
Set $r=|x|$, $s=|y|$. The midpoint relation $y-x=(v+w)/2$ gives the change of
kinetic energy by taking the product of $y-x$ with $w-v$. The conservative term
cancels the change of $-M/r$. By symmetry and trace removal the additional work
is

$$
-g(y-x)^{\mathsf T}T_j(x+y)
=-g\,(Q(y)-Q(x)):T_j .
$$

$T_j$ uses the trial positions. Replacing $Q(y)-Q(x)$ in this product by $U_j$
costs second order in the reaction. For the same reason one can use the next
trial position to evaluate a boundary term that already includes $g$. The
conservative update is reversible on the short branch. Starting there shifts the
trial list by one.

For any bilinear pairing $B$ put

$$
D_j(A,S)=B(A_{j-1},S_j)-B(A_j,S_{j-1}).
$$

Expansion gives an exact identity,

$$
B(A_j,\delta S_j)
=B(\delta A_j,S_j)+D_{j+1}(A,S)-D_j(A,S).
$$

Taking $B$ to sum products of corresponding entries and $A=U$ gives the energy
formula in the note. In particular the sign of $gD_j$ is fixed once we've chosen
to **add** the nearby contribution to the mechanical energy. In the smooth
calculation the same sign follows from

$$
Q':Q^{(5)}=|Q'''|^2+\frac{d}{dt}
\left(Q':Q^{(4)}-Q'':Q'''\right).
$$

For angular momentum let $L=x\times v$ and
$B(A,S)_i=\sum_{j,k,l}\varepsilon_{ijk} A_{jl} S_{kl}$. In particular
$B(Q(x),S)=x\times(Sx)$ for symmetric $S$. The change of $L$ is the cross
product of the midpoint position with $w-v$. The other midpoint product vanishes
because the displacement is parallel to the mean velocity. Use
$R_j=Q((x_j+x_{j+1})/2)$ on the trial orbit. The same identity yields

$$
\Delta L=-2g B(R_j,T_j)+O(\epsilon^2),\qquad
\boxed{\Delta\left[L+2g D_j(R,S)\right]
=-2g B(\delta R_j,S_j)+O(\epsilon^2).}
$$

The midpoint of the positions has to be taken **before** squaring for this
torque calculation. The right side tends to the usual quadrupole angular
momentum loss when the orbit is slow. Its interpretation at finite step size
comes from the proposed reaction. The
[independent wave calculation](#use-the-shapes-at-both-ends) below gives a
different torque at finite step size.

[Reaction.lean](../../checks/Reaction.lean) checks the component identities for
work and torque, the bilinear difference, the sign of the correction, the
coefficient tests and parts of the smooth calculation. It does not verify the
physical assumptions or the approximation by trial motion. From
`space/lean/ReasonSpace` run

```sh
lake env lean ../../../physics/gravity/notes/checks/Reaction.lean
```

## Use only five length readings

[The code](../../checks/radiating.py) uses the same outward rounding as
[the moving receiver](../../checks/receiver.py). It compares
$|x|,|v|,|x+v|,M_1,M_2$ with rational multiples of a gap. We are assuming the
two positive strengths are available as lengths. For the first three readings
use the actual separation and the step ready to repeat.

Work throughout with pairs of coefficients on $x,v$. Squaring the first three
lengths gives all three products, including $2x\cdot v=|x+v|^2-|x|^2-|v|^2$.
Apply $Q(z)$ to $b$ by $z(z\cdot b)-|z|^2 b/3$. This requires only those
products. The third eigenvalue normal to this plane is minus the trace of the
two-by-two table. For two symmetric spatial operators $A,B$, contract by taking
the trace of their product, **including the product of the two normal
eigenvalues**. The two-by-two tables in the chosen basis needn't look symmetric.

For radial motion the coefficient map onto the physical line has a kernel. On
the kernel $Q(z)$ acts as $-|z|^2/3$, the correct eigenvalue for a second
transverse direction. The same trace rule still works. A determinant of two
coefficient pairs gives the multiplier of $x\times v$ in their cross product.
For radial motion the physical cross product vanishes.

### Solve one trial

Use the following calculation five times with $H=0$ to obtain the other five
trial positions. On the actual step use $H=gT_0/2$. Always use the current
inputs to that step for $x,v,r$. Put

$$
a=\frac{M}{2r^3},\qquad p=\frac{|v|}{r},\qquad
\beta=|H|_{\mathrm{F}},
$$

where the last norm is the square root of the sum of squared entries in
orthonormal axes. For $q=s/r$, moving the unknown $y$ to the left in the step
equation gives

$$
L(q)=\left(1+\frac{a}{q(1+q)}\right)I+H,\qquad
y(q)=L(q)^{-1}(2x+v)-x,\qquad q=\frac{|y(q)|}{r}.
$$

We only need the root near one. Here are sufficient computational bounds for
that branch, chosen for a simple proof,

$$
a<1/64,\qquad p<1/8,\qquad\beta<1/8 .
$$

On $[1/2,3/2]$, $L$ has smallest eigenvalue at least $1-\beta$. Hence

$$
\frac{|y(q)-x|}{r}
\le p+\frac{(4a/3+\beta)(2+p)}{1-\beta}<1/2.
$$

So the new ratio stays inside the interval. The magnitude of the derivative of
$1/[q(1+q)]$ is at most $32/9$. The Lipschitz constant for the new ratio is at
most

$$
\frac{32a(2+p)}{9(1-\beta)^2}<1/6.
$$

This proves uniqueness in this interval. Reversing an unperturbed step returns
the same branch when both directions satisfy the bounds. With $H=0$ the
displacement bound above is below one third, so the inverse ratio is in
$[1/2,3/2]$ too.

If the midpoint trial ratio $q$ maps to $f$, the exact root differs from $f$ by
at most $|f-q|/5$. Intersect the previous bracket with this new one. The code
rounds outwards on a mesh of spacing $2^{-n}$. A strict shrink removes at least
one mesh unit. On the first pass without a shrink keep the bracket and proceed.
As the mesh and input widths tend to zero these final widths also tend to zero.
In exact arithmetic the new radius is at most $7/30$ of the old radius before
intersection. Rounding adds errors tending to zero because the denominators are
bounded away from zero.

### When to stop

We distinguish **where a solver works** from a physical restriction on the Rule.
The code guarantees a decision inside half the three bounds on every trial and
the actual step, with $r>0$ and $|v|<1$ initially. To avoid an undecidable
equality test at a cutoff, accept an upper estimate strictly below the full
bound, or else report an unsupported input if a lower estimate already exceeds
half. Refine otherwise. The bounds overlap deliberately. An unsupported input
makes no physical prediction.

Let $R$ be the smallest power of two at least as large as both one and the
initial separation. Keep the
[earlier absolute precision prescription](../propagation/twice_the_track.md#finish-in-finitely-many-decisions)
and tighten it for a very weak orbit. Use an error target

$$
\frac{\min(1,32g M^3/R^5)}{(1+R)^3}.
$$

The second numerator is the leading power per reduced inertia of a circular
orbit at radius $R$. With just the denominator it was easy to get a good
position and lose the entire radiation signal in rounding. This precision choice
is part of the numerical procedure. It gives no guarantee of relative accuracy
at a zero of a quantity.

Start at one bit after the binary point and double the bit count as needed. Use
lower bounds for positive quantities in the numerator. For a velocity change
$b x+c v$, half of $(1+R)$ times the width of $b$ plus half the width of $c$
bounds the vector error. Use $1+R$ to bound the length of $x\times v$ too.
Refine until the half-width bounds on both changes of momentum, both nearby
quantities and the outgoing energy all meet the target. Every accepted answer is
a midpoint of rational bounds. On the sufficient region there are just six
solves and their widths tend to zero, so this takes finitely many comparisons.
The physical source of the inputs and the precision choice are separate
assumptions.

## Use the shapes at both ends

We can check the choice made in [the first torque calculation](#two-balances).
Restore the same units as there, including the division by reduced inertia. Use
$A_{j+1}=\delta Q_j$ and $A_{j+2}=\delta Q_{j+1}$. The
[outgoing record](wave_records.md#what-angular-momentum-leaves) gives the
angular momentum $2g B(A_{j+1},A_{j+2})$ to go with the energy $g|S_j|^2$ for
$S_j=A_{j+2}-A_{j+1}$. Put

$$
R_j=\frac{Q_j+Q_{j+1}}{2},\qquad
B(\delta R_j,S_j)
=B\left(\frac{A_{j+1}+A_{j+2}}{2},A_{j+2}-A_{j+1}\right)
=B(A_{j+1},A_{j+2}).
$$

The boundary identity under [two balances](#two-balances) still applies. The
required torque for one step with $W=gT_j$ is now $-x\times(Wx)-y\times(Wy)$.
The old step used $-(x+y)\times W(x+y)/2$.

For a circle with angle $\alpha$ per step, use the two axes along and across the
middle radius. At either end the squared lengths in these directions are
proportional to $\cos^2(\alpha/2)$ and $\sin^2(\alpha/2)$. Their difference is
proportional to $\cos\alpha$. The squared midpoint gives $\cos^2(\alpha/2)$ and
zero instead. The common part of the planar table cancels in the skew product.
Thus the ratio of the angular momentum in the wave to the old prediction is
$1-\tan^2(\alpha/2)$.

### Derive a two-body step

Use the plane of $x,v$. For radial motion take any plane through that line. The
trial motion below stays on the line in this case. In the plane put

$$
h=\operatorname{tr}_{\mathrm{plane}} W,\qquad D=W-\tfrac12 hI,
\qquad D^2=d^2 I.
$$

Here $d^2$ is half the trace of $D^2$ in the plane. The last identity follows by
squaring the symmetric two-by-two table with zero trace.

Try a reciprocal linear relation for fixed radii and fixed $W$,

$$
v=a y-C x,\qquad w=C y-a x.
$$

This is a new choice. It gives the reverse step on interchanging the endpoints
and reversing velocities at fixed $W$. The actual radiation Rule distinguishes
the two directions. Require the identities to hold for all directions of the two
endpoints and all small symmetric test tables in the plane.

The angular momentum change is $y\times(Cy)+x\times(Cx)$. So $C+W$ must take
every direction to itself up to a scalar. Indeed we can choose the endpoints
parallel in any direction. Hence $C=cI-D$.

Let $\kappa=2M/[rs(r+s)]$. The increase of $-M/r$ equals $\kappa(s^2-r^2)/2$. In
the kinetic energy change the mixed terms cancel because $C$ is symmetric. Add
the potential energy change to obtain

$$
\Delta E=\frac{c^2+d^2-a^2+\kappa}{2}(s^2-r^2)
-c\,(y\cdot Dy-x\cdot Dx).
$$

We require $\Delta E=x\cdot Wx-y\cdot Wy$. Matching the part that depends on
direction forces $c=1$ for $D\ne0$. For unequal radii the remaining term fixes
$a^2$. Use continuity at zero anisotropy and equal radii, and take the positive
branch connected to coasting. The result is

$$
\boxed{a^2=1+\kappa+h+d^2,\qquad
a y=x+v-Dx,\qquad w=y-Dy-a x.}
$$

This gives the two required changes exactly **for the supplied table**. With no
wave the step conserves energy and angular momentum. For a circle of radius $r$
and $|v|^2=M/r$ we get $s=r$ and $\tan\alpha=|v|/r$. The old step had
$2\tan(\alpha/2)=|v|/r$. Both become the same at leading order.

Use this step with $W=0$ for all five auxiliary moves. Take their $T_j$ and use
$W=gT_j$ on the real step. The predictions for the two outgoing quantities and
the two nearby quantities still refer to a **trial** list. Replacing successive
trials by the actual positions in terms already containing $g$ still costs
second order in the reaction. This repairs the order of squaring in the leading
torque. It doesn't solve the higher-order problem.

### Find the new radius

Use the same five lengths as
[the original calculation](#use-only-five-length-readings). Set $q=s/r$.
Squaring the position equation gives

$$
(1+h+d^2)q^2+\frac{2M}{r^3}\frac{q}{1+q}
=\frac{|x+v-Dx|^2}{r^2}.
$$

For positive right side and $1+h+d^2>0$ this is strictly increasing on the left
from zero without bound. There is just one positive root. For instance with
$|v|/r<1/8$ and the full table norm $|W|<1/8$, the trace has magnitude less than
$\sqrt{2}/8$ and $|Dx|\le |W|r$. Both conditions follow.

The function `two_ends` in [radiating.py](../../checks/radiating.py) brackets
this root with integer bisection after clearing the positive denominator. Use
upper estimates of the left coefficients and a lower estimate of the right side
for the lower root, then reverse the choices for the upper. Refining the mesh
makes both roots approach the same answer. The same
[stopping test](#when-to-stop) applies, now also bounding a separate position
correction to $x+v$. The smallness checks retain the earlier bounds, this time
testing the norm of $W$ itself.

[TwoEnds.lean](../../checks/TwoEnds.lean) checks the work and angular identities
for a fixed table, the increasing radius comparison and the following algebra
for the turn. It also checks the first imaginary moment and the adjacent-pulse
identity. Use the same directory as for `Reaction.lean`.

```sh
lake env lean ../../../physics/gravity/notes/checks/TwoEnds.lean
```

## What happens to the eccentricity?

In the smooth limit let the orbital size be $a$, eccentricity $e$ and
$p=a(1-e^2)$. Here $a,p$ are orbital elements, replacing the solver variables.
Let $\phi$ be angle from closest approach, $u$ the radial speed, $v$ the
transverse speed and $L$ the magnitude of the angular momentum per reduced
inertia. On the unperturbed ellipse

$$
r=\frac{p}{1+e\cos\phi},\qquad L=\sqrt{Mp},\qquad
u=\sqrt{M/p}\,e\sin\phi,\qquad v=L/r.
$$

In instantaneous radial and transverse axes, differentiating $Q$ gives $Q''$
equal to twice the trace-free part of the velocity square minus twice $M/r$
times the trace-free radial projection. In the same axes $Q'''$ is $-2M/r^2$
times the trace-free part of the table with first row $(u,2v,0)$, first column
its transpose and other entries zero. Thus

$$
|Q'''|^2=\frac{8M^2}{3r^4}(u^2+12v^2),\qquad
B(Q'',Q''')_{\perp}=\frac{4Mv}{r^2}(2v^2+2M/r-u^2)
$$

where the last subscript points along the angular momentum. The nearby terms
repeat. Weight both fluxes by $dt=r^2d\phi/L$ and use the uniform angular
averages $1/2$ and $3/8$ for the second and fourth powers of cosine. With
$k=32gM^2/[a^4(1-e^2)^{7/2}]$ the two mean losses give

$$
F(e)=1+\tfrac{73}{24}e^2+\tfrac{37}{96}e^4,\quad
\frac{\dot P}{P}=-3k F(e),\qquad
\frac{\dot L}{L}=-k(1-e^2)(1+7e^2/8).
$$

Here $P$ is the period. We used $E=-M/(2a)$ and $P\propto a^{3/2}$.
Differentiate $L^2=Ma(1-e^2)$ and eliminate $k$,

$$
\boxed{\dot e=
\frac{19 e}{18}\frac{(1-e^2)(1+121 e^2/304)}{F(e)}
\frac{\dot P}{P}.}
$$

For comparison, holding $L$ fixed at the same $\dot P$ would give
$\dot e=(1-e^2)\dot P/(3eP)$ for $e>0$. This changes the predictions in the
[table](../waves/wave_power.md#what-do-the-pulsars-distinguish) to
$-5.32\times10^{-16}$ and $-2.87\times10^{-17}$ per second. The observed
eccentricity changes include timing effects beyond the model, especially
[aberration](../verification.md#loss-over-a-resolved-turn). We use the published
period corrections and approximate the fitted eccentricity by its leading
orbital value. These are conditional comparisons at the precision of the
eccentricity fits. The period changes are used as inputs.

## How far does the ellipse turn in one step?

Set $W=0$. Put the motion in a plane with $L>0$ the magnitude of $x\times v$,
and let $J$ rotate a vector forward by a right angle. Use the eccentricity
vector

$$
e=-LJv/M-x/r .
$$

Its squared length is $1+2EL^2/M^2$, so the new step preserves its length. Its
direction can still change. Let $\alpha$ be the angle between the radii and use
coordinates halfway between the two directions, $x=r(c,-d)$ and $y=s(c,d)$ with
$c,d$ the cosine and sine of $\alpha/2$. The step gives $L=2arscd$.

Write $e'$ for the next vector and $k=(r+s)L/M$, $j=(s-r)L/M$. From
$w+v=(a+1)(y-x)$ and $w-v=-(a-1)(x+y)$,

$$
\begin{aligned}
e'+e&=((a+1)kd-2c,-(a+1)jc),\\
e'-e&=(-(a-1)jd,(a-1)kc-2d).
\end{aligned}
$$

Since $k(a^2-1)=4acd$, the difference is $-(a-1)d/[(a+1)c]$ times the rotated
sum. For nonzero eccentricity this fixes the extra turn $\Delta\varpi$ of the
ellipse,

$$
\boxed{\tan(\Delta\varpi/2)=-\frac{a-1}{a+1}\tan(\alpha/2).}
$$

It is **backward** on every short step.

To estimate the effect restore the tick duration $\tau$ in seconds. In this
paragraph use distances in light-seconds and $M$ in the same units. Then $a^2-1$
has leading term $M\tau^2/r^3$ and the angle stepped is $L\tau/r^2$ to first
order. Thus the extra turn in radians per step starts at $-ML\tau^3/(4r^5)$. For
one circuit use $dt=r^2\,df/L$ with true anomaly $f$, and
$r=b(1-e^2)/(1+e\cos f)$ with semimajor axis $b$ and eccentricity magnitude $e$.
Write $\nu=2\pi/P=\sqrt{M/b^3}$. Integration gives

$$
\text{extra turns per orbit}\ \simeq
-\frac{\nu^2\tau^2}{4}\frac{1+3e^2/2}{(1-e^2)^3}.
$$

The code below checks the signed turn by following the vector and by adding the
separate angles. Use the
[Double Pulsar](../early_orbits/orbit_and_shape.md#two-more-checks) numbers to
estimate its size. For 8,835 steps per unperturbed period, about one second per
step, the direct sum gives $-0.16965$ arcseconds. For exactly one second the
leading estimate is $-0.16967$ arcseconds.

This is a comparison of scales. We are allowing the leading forward term from
the earlier gravity calculation and asking what would happen if the finite step
added this much to it. No timing fit here includes both. The identification of
the fitted period with a Kepler period also has corrections. Use the period,
projected sizes and eccentricity at leading order only.

## One turn that cannot be written

The [bracket calculation](#find-the-new-radius) can make a numerical error
small. Here is why we can't just ask for the exact position.

At rest with $r=1$ and $M=1/256$, the **conservative** trial radius solves
$128q^3+128q^2-127q-128=0$. It is about 0.99804688. A rational root in lowest
terms has denominator dividing 128. Reduction modulo three would give a root
there, and none of $0,1,2$ works. The trial itself is only a calculation.

We can test an **actual step including the reaction** too. Keep the same
strength shared equally and start with $x=(1,0)$ and $v=(0,t)$, $t=1/16$. The
conservative trials turn through $\alpha$ with $\tan\alpha=t$ on the unit
circle. Write $b=1+t^2$. The changing part of the planar shape has first row
$(\cos(2j\alpha),\sin(2j\alpha))/2$ and zero trace. Each centered second
difference multiplies this part by $-4t^2/b$. Its first increment has first row
$(-t^2,t)/b$. Thus $W=gT_0$ has zero trace and

$$
W = l\begin{pmatrix}-t&1\\1&t\end{pmatrix},
\qquad l=\frac{16g t^5}{b^3}=\frac1{339491860}.
$$

The square of $x+v-Wx$ is $(1+tl)^2+(t-l)^2=b(1+l^2)$. This agrees with the left
side of the [radius test](#find-the-new-radius) at $q=1$. So $s=1$. But

$$
x\cdot y=\frac{1+tl}{a},\qquad
a^2=b(1+l^2)=\frac{115254723006259601}{114806261049036800}.
$$

Modulo seven the fraction on the right is six. The squares are zero, one, two
and four. Clearing the denominator in the equation for a rational $a$ would
force both numerator and denominator of $a$ to be divisible by seven.

Start with rational squared distances and keep $x$ available. The
[one-Entity argument](../../axioms/constructions.md#why-one-change-always-has-a-rational-option)
leaves a possible history with every squared distance rational, including those
of Collections. But $2x\cdot y=|x|^2+|y|^2-|x-y|^2$ would then be rational. So
no finite instruction can guarantee the exact $y$ on every such history. This
doesn't rely on observing a tiny error in the circle.

## Why the halving stops

Assume the five conservative trial moves are defined with positive radii,
$M_1,M_2>0$. Put

$$
P=g\left(|S_{-1}|^2+|S_0|^2+|S_1|^2\right).
$$

Here is a useful fact about the trials. **Even the first two terms cannot vanish
together.** It covers a purely radial orbit too.

Number the first five positions $0$ through $4$ just in this proof. If both
third differences of their shapes vanish, every entry of $Q$ has constant second
difference. Use an axis perpendicular to the orbit. Its diagonal entry is
$-r_j^2/3$, so $r_j^2$ has constant second difference too.

The conservative position equation at any one of the middle three positions
gives, in the two directions,

$$
r_{j\pm1}^2=r_j^2\pm2x_j\cdot v_j+2E+\frac{2M}{r_j+r_{j\pm1}}.
$$

To see this, square $a y=x+v$, put $|v|^2=2E+2M/r$, and cancel. Add the two
directions. Since $E$ is conserved, comparing neighboring second differences
cancels the shared link and gives

$$
r_0+r_1=r_2+r_3,\qquad r_1+r_2=r_3+r_4.
$$

Thus $r_2-r_0$ and $r_4-r_2$ both equal $r_1-r_3$. On squaring the radii,
$r_3^2-r_1^2$ is the average of $r_2^2-r_0^2$ and $r_4^2-r_2^2$ since the
squares are quadratic in the index. It would have the opposite sign to both. All
three differences vanish, so the quadratic is constant.

On that circle $a^2=1+M/r^3>1$. The sum of the two neighboring vectors is
$2x_j/a$. Dot the forward equation with $x_j$ and use the constancy of the radii
in the two directions to get $x_j\cdot x_{j+1}=r^2/a$. Put $z=1/a^2$. Project on
the direction of $x_1$, square and divide by $r^2$. At the first four positions
this gives

$$
z,\quad 1,\quad z,\quad (2z-1)^2.
$$

Removing the common trace term doesn't affect the third difference. It is
$4(1-z)^2>0$, a contradiction. This also rules out a constant-radius radial
exception.

### Which counts do we use?

Use the five [squared readings](#use-only-five-length-readings) with the
[rational preparation](../../axioms/rational_questions.md#what-if-the-observer-made-the-whole-arrangement).
Their rational values can be recovered by actual comparisons. Form the four
coefficients of $y,w$ on $x,v$ from the two-ends equation. Use the given
coefficient calculation even if $x,v$ are dependent. Set

$$
D_*^2=|x|^2+|v|^2+2|x\cdot v|,\qquad
n=\min\{j\ge0:2^j P^2\ge D_*\},\qquad N=2^n .
$$

For each coefficient $f$ take the nearest integer to $Nf$, towards zero in a
tie. The counts for $y$ give $i,j$ in $(i x+j v)/N$. Do the same for $w$. Both
are exact rational sums of actual differences. The longest diagonal of the
parallelogram with sides $x,v$ has length $D_*$. Either vector therefore has
error at most

$$
\frac{D_*}{2N}\le\frac{P^2}{2}.
$$

This is a worst case over both signs of both coefficient errors. Opposite
corners attain the full diameter. With the bookkeeping multiplier $\epsilon$ on
$g$, $P$ scales as $\epsilon$. At a fixed regular state the writing errors are
thus second order. So are the resulting changes in energy and angular momentum.
The exact algebraic balances at fixed $W$ apply **before** writing. The argument
about the order of the error applies over a fixed finite number of regular
steps. It gives no uniform estimate over an inspiral.

All the tests are on real algebraic numbers. In addition to the
[arithmetic of isolated roots](../paths/finite_phases.md#can-several-paths-interfere),
we need the positive root of the radius cubic. Clear denominators and multiply
the polynomial over the conjugates of its coefficients, discarding leading zeros
first. One can simply take all combinations of roots of the individual
coefficient polynomials, using a monic cubic. This gives a rational polynomial
by symmetry. Remove repeated factors. Isolate its real roots and use the
increasing radius comparison to select the desired one. Rational cuts that are
exact roots can be recognized by substitution with algebraic arithmetic. So the
count comparisons end even at equality. The Observer only calculates with the
counts obtained from the present. No trial position has to exist as a separate
Entity.

For example, take equal inertias and a center at rest. Use the center plus and
minus half the new separation for the two readings. Keep the ready steps as
displacements from those positions in a second pair of readings. Use
[fresh records or the spare writing positions](../../rules/the_last_two.md#where-do-x-and-y-come-from)
so the inputs remain available until the writing is finished. These are rational
affine combinations, preserving the rational preparation. Rational inertia
ratios work the same way by dividing the line in inverse proportion. We haven't
derived those ratios or the source strengths. The zero-strength free pair can
just coast. We haven't given an extension of this prescription to a massless
probe falling in a massive field.

[TwoEnds.lean](../../checks/TwoEnds.lean) checks the modular test and several
identities used for the five radii, the squared projections and the worst corner
of a coefficient cell.

## Reproduce the calculations

Use Python 3.13 and mpmath 1.3.0. Place
[radiating.py](../../checks/radiating.py) and
[receiver.py](../../checks/receiver.py) in the working directory. Run the blocks
in order for each of the two choices. From a checkout with the dependencies
installed,

````sh
cd physics/gravity/notes/checks
for choice in 0 1; do
  awk '/^```python$/ {p=1; next} /^```$/ {p=0} p' ../traditional/checks/reaction.md | BOTH_ENDS=$choice python3 -
done
````

With `BOTH_ENDS=0` use the earlier midpoint step, which gives the numbers in the
original figure. With `BOTH_ENDS=1` use the revised step. Both keep the same
inward and transverse velocity changes to the displayed precision in the large
example. Their finite changes in position can differ.

### Compare two ways of moving

The second calculation uses three-dimensional positions and a fixed point
iteration on the position itself. It never solves the scalar radius equation.
There are 45 test cases, including radial motion and release from rest. The
largest discrepancy in their outputs was below $10^{-73}$. We requested extra
bits on the small drawings.

For a much larger drawing take $r=10^{44}$, $M=4\times10^{38}$, equal bodies and
transverse speed $1/500$. With the ordinary stopping rule the calculation used
2,048 bits after the binary point. The inward and transverse components of the
velocity change were $-4\times10^{-50}$ and $-2.048\times10^{-63}$ to the
displayed precision. The predicted outward energy was $4.096\times10^{-66}$ per
unit of reduced inertia. This is a numerical test of scale. It supplies no
absolute physical calibration.

```python
# In the same directory as radiating.py and receiver.py.
from fractions import Fraction as F
from random import Random
from mpmath import mp
from os import environ
from radiating import update, two_ends

both = environ.get("BOTH_ENDS", "0") == "1"
print("Using mean squared shapes" if both else "Using the midpoint position")


def compare(x, v, m, n):
    arr = [
        sum(F(a) ** 2 for a in r)
        for r in (x, v, [a + b for a, b in zip(x, v)], (m,), (n,))
    ]

    def ask(i, q):
        a = arr[i] - q * q
        return (a > 0) - (a < 0)

    return ask


def number(a):
    return mp.mpf(a.numerator) / a.denominator


def cross(x, y):
    return mp.matrix(
        [
            x[(i + 1) % 3] * y[(i + 2) % 3] - x[(i + 2) % 3] * y[(i + 1) % 3]
            for i in range(3)
        ]
    )


def wedge(p, q):
    m = p * q.T
    return mp.matrix([m[1, 2] - m[2, 1], m[2, 0] - m[0, 2], m[0, 1] - m[1, 0]])


def product(p, q):
    return sum((p * q)[i, i] for i in range(3))


def measured(x, v, M, g):
    # Compare using a three-dimensional fixed point for y, the position.
    def move(x, v, t):
        r = mp.norm(x)
        y = x + v
        for _ in range(360):
            s = mp.norm(y)
            z = x + v - (M / (r * s * (r + s)) * mp.eye(3) + t) * (x + y) / 2
            if mp.norm(z - y) < mp.eps ** mp.mpf("0.94") * r:
                return z, 2 * (z - x) - v
            y = z
        raise ArithmeticError

    # Independent solution by iteration in three-dimensional space.
    L = cross(x, v)
    if mp.norm(L) < mp.eps**0.5:
        i = min(range(3), key=lambda j: abs(x[j]))
        L = cross(x, mp.eye(3)[:, i])
    normal = L / mp.norm(L)
    plane = mp.eye(3) - normal * normal.T

    def new_move(x, v, t):
        r = mp.norm(x)
        trace = product(t, plane)
        D = t - trace / 2 * plane
        d2 = product(D * D, plane) / 2
        y = x + v
        for _ in range(360):
            s = mp.norm(y)
            a = mp.sqrt(1 + 2 * M / (r * s * (r + s)) + trace + d2)
            z = (x + v - D * x) / a
            if mp.norm(z - y) < mp.eps ** mp.mpf("0.94") * r:
                return z, z - D * z - a * x
            y = z
        raise ArithmeticError

    if both:
        move = new_move

    def q(x):
        return x * x.T - mp.fdot(x, x) * mp.eye(3) / 3

    positions = {0: x}
    for direction, n in [(-1, 2), (1, 3)]:
        y, w = x, direction * v
        for j in range(1, n + 1):
            y, w = move(y, w, mp.zeros(3))
            positions[direction * j] = y
    shape = {j: q(y) for j, y in positions.items()}
    midpoint = {j: q((positions[j] + positions[j + 1]) / 2) for j in (-1, 0, 1)}
    if both:
        midpoint = {j: (shape[j] + shape[j + 1]) / 2 for j in (-1, 0, 1)}
    wave = {
        j: shape[j + 2] - 3 * shape[j + 1] + 3 * shape[j] - shape[j - 1]
        for j in (-1, 0, 1)
    }
    t = sum(c * shape[j] for j, c in zip(range(-2, 4), (-1, 5, -10, 10, -5, 1)))
    y, w = move(x, v, g * t)
    L = wave[0]
    energy = g * product(L, L)
    store = g * (
        product(shape[0] - shape[-1], L) - product(shape[1] - shape[0], wave[-1])
    )
    angular = 2 * g * wedge(midpoint[1] - 2 * midpoint[0] + midpoint[-1], L)
    if both:
        pulses = [shape[j - 1] - 2 * shape[j] + shape[j + 1] for j in (0, 1)]
        angular = 2 * g * wedge(*pulses)
    bound = 2 * g * (wedge(midpoint[-1], L) - wedge(midpoint[0], wave[-1]))
    return y, w, energy, store, angular, bound


def compare_motion(x, v, a, b, bits):
    ask = compare(x, v, a, b)
    if both:
        result = two_ends(ask, minimum_bits=bits)
        read = result.balance
    else:
        read = update(ask, minimum_bits=bits)
    X = mp.matrix(list(map(number, x)))
    V = mp.matrix(list(map(number, v)))
    dv = number(read.change_x) * X + number(read.change_v) * V
    move = number(result.move_x) * X + number(result.move_v) * V if both else dv / 2
    y, w, e, c, l, k = measured(X, V, number(a + b), number(a * b / (5 * (a + b))))
    area = cross(X, V)
    diff = max(
        mp.norm(Y)
        for Y in [
            y - X - V - move,
            w - V - dv,
            l - number(read.angular) * area,
            k - number(read.angular_nearby) * area,
        ]
    )
    return max(diff, abs(e - number(read.outward)), abs(c - number(read.nearby))), read


mp.dps = 116
rng = Random(554)
errors = []
for j in range(45):
    x = [F(rng.randrange(-150, 150), 9) for _ in range(3)]
    x[j % 3] = F(3 + j % 9)
    v = [F(rng.randrange(-16, 17), 200) for _ in range(3)]
    if j % 9 == 0:
        v = [F(0)] * 3
    if j % 9 == 1:
        v = [u / 300 for u in x]
    a, b = F(1 + j % 4, 19), F(1 + j % 7, 37)
    error, read = compare_motion(x, v, a, b, 192)
    errors.append(error)
    assert error < mp.mpf("1e-43")
print("tests, largest discrepancy", len(errors), mp.nstr(max(errors), 4))

mp.dps = 530
r = 10**44
M = 4 * 10**38
error, read = compare_motion([r, 0, 0], [F(0), F(1, 500), 0], F(M, 2), F(M, 2), 1)
print(read.bits, mp.nstr(error, 3))
for value in read[:-1]:
    print(mp.nstr(number(value), 16))
assert error < (1 + 2 * r) ** -3
```

### Vary the reaction

Keep $M=1/5$ fixed and let $f$ be the first body's fraction of it. The ratio of
the reaction coefficient to its equal-body value is $4f(1-f)$. Compare the three
changes, including the nearby term recalculated at the **actual** next mark.
Divide the sum by the outward contribution.

|      $f$ |     Energy residual | Angular momentum residual |
| -------: | ------------------: | ------------------------: |
|    $1/2$ | $3.07\times10^{-4}$ |       $2.24\times10^{-4}$ |
|   $1/40$ | $3.00\times10^{-5}$ |       $2.18\times10^{-5}$ |
|  $1/400$ | $3.07\times10^{-6}$ |       $2.23\times10^{-6}$ |
| $1/4000$ | $3.07\times10^{-7}$ |       $2.24\times10^{-7}$ |

These are consistent with a second-order discrepancy divided by a first-order
loss. The last test is a radial encounter with zero angular momentum.

```python
# Continue the reference calculation.
mp.dps = 115


def corrections(X, V, M, f, bits):
    ask = compare(X, V, M * f, M * (1 - f))
    if both:
        step = two_ends(ask, minimum_bits=bits)
        return step.balance, step.move_x, step.move_v
    old = update(ask, minimum_bits=bits)
    return old, old.change_x / 2, old.change_v / 2


def local(x, v, M, f):
    def before(X, V):
        a = corrections(X, V, M, f, 192)
        e = mp.fsum(number(c) ** 2 / 2 for c in V) - number(M) / mp.sqrt(
            sum(number(c) ** 2 for c in X)
        )
        l = number(X[0] * V[1] - X[1] * V[0])
        return e, l, a

    energy, L, (t, r, s) = before(x, v)
    dv = [t.change_x * a + t.change_v * b for a, b in zip(x, v)]
    y = [a + b + r * a + s * b for a, b in zip(x, v)]
    w = [b + c for b, c in zip(v, dv)]
    new, l, (u, _, _) = before(y, w)
    lost = number(t.outward)
    close = number(u.nearby - t.nearby)
    ang = number(t.angular) * L
    near = number(u.angular_nearby) * l - number(t.angular_nearby) * L
    return (
        lost,
        new - energy,
        close,
        (lost + new - energy + close) / lost,
        ang,
        l - L,
        near,
        (ang + l - L + near) / ang if ang else 0,
    )


for fraction in (F(1, 2), F(1, 40), F(1, 400), F(1, 4000)):
    vals = local([F(10), F(0)], [F(1, 12), F(1, 10)], F(1, 5), fraction)
    response = float(4 * fraction * (1 - fraction))
    assert 3.0e-4 * response < vals[3] < 3.2e-4 * response
    assert 2.1e-4 * response < vals[7] < 2.4e-4 * response
    print(fraction, " ".join(mp.nstr(v, 6) for v in vals))
print(
    "radial",
    " ".join(
        mp.nstr(v, 9) for v in local([F(10), F(0)], [F(1, 10), F(0)], F(1, 5), F(1, 2))
    ),
)
```

### Follow the pair

The [drawing](../waves/wave_power.md#what-comes-back-to-the-orbit) uses two
equal bodies with $M=1/50$. Start them $16/5$ gaps apart with a transverse
relative step of $1/10$ at closest approach. The initial Kepler ellipse has
eccentricity $3/5$, semimajor axis eight and period $320\pi$ marks. Take 1,006
steps. Round each new state to multiples of $2^{-128}$ to limit the size of the
test inputs and request extra precision on each step.

The plotted points are columns two through four of `series` multiplied by
$10^{10}$, from step 35 through step 85 inclusive. Step zero is the first one.
The mechanical energy increases on 784 steps. In total it changes by
$-8.1972\times10^{-8}$, the nearby term by $+8.2136\times10^{-10}$ and the
outgoing energy by $+8.1151\times10^{-8}$. The residual is about four parts in
ten million of the outward energy. The sum over this interval retains both
boundary terms. It is slightly longer than one unperturbed orbit.

The revised step still gives 784 increases. The outgoing energy is
$8.1073\times10^{-8}$, the outgoing angular momentum $4.0658\times10^{-6}$. The
respective errors in the sums of the three contributions are about
$3.85\times10^{-7}$ and $2.13\times10^{-7}$ of those amounts. Neither is an
estimate of the accuracy of the physical model.

```python
# Continue the reference calculation.
from math import fsum

mp.dps = 80
x = [F(16, 5), F(0)]
v = [F(0), F(1, 10)]
M = F(1, 50)


def round_state(q):
    return F(round(q * 2**128), 2**128)


def state(x, v):
    t = corrections(x, v, M, F(1, 2), 192)
    radius = mp.sqrt(sum(number(a) ** 2 for a in x))
    energy = sum(number(a) ** 2 for a in v) / 2 - number(M) / radius
    angular = number(x[0] * v[1] - x[1] * v[0])
    return t, radius, energy, angular


def advance(x, v, t, r, s):
    dv = [t.change_x * a + t.change_v * b for a, b in zip(x, v)]
    return (
        [round_state(a + b + r * a + s * b) for a, b in zip(x, v)],
        [round_state(b + c) for b, c in zip(v, dv)],
    )


(t, p, q), r, e, l = state(x, v)
series = []
for mark in range(1006):
    x, v = advance(x, v, t, p, q)
    (u, p, q), s, f, k = state(x, v)
    series.append(
        tuple(
            map(
                float,
                (
                    r,
                    f - e,
                    number(u.nearby - t.nearby),
                    number(t.outward),
                    k - l,
                    k * number(u.angular_nearby) - l * number(t.angular_nearby),
                    l * number(t.angular),
                ),
            )
        )
    )
    t, r, e, l = u, s, f, k
for index in (1, 4):
    vals = [fsum(row[j] for row in series) for j in range(index, index + 3)]
    assert abs(fsum(vals) / vals[2]) < 4e-7
    print(vals, fsum(vals) / vals[2])
assert sum(y[1] > 0 for y in series) == 784
assert all(y[3] > 0 for y in series)
print("rise", sum(y[1] > 0 for y in series), "of", len(series))
print(
    "changes",
    [i for i in range(1, len(series)) if (series[i][1] > 0) != (series[i - 1][1] > 0)],
)
print("largest absolute residual", max(abs(fsum(row[1:4])) for row in series))
for i in (0, 10, 20, 30, 40, 50, 65, 80, 100, 150, 200, 400, 502, 1005):
    print(i, series[i][:4])
```

### Compare with the orbital averages

First evaluate the predictions for the two pulsars. Then test the finite
outgoing quantities at 96 starting positions on each artificial ellipse,
weighted by the Kepler time element. Use the measured eccentricities with an
illustrative $M/a=1/400$ and equal masses. We have not fitted arrival times. For
the larger eccentricity the fractional power differences for $a=8,80,800,8000$
were about $-1.3$ times $10^{-3},10^{-5},10^{-7},10^{-9}$ respectively. The
angular momentum differences were about seven tenths as large. This tests the
slow limit separately from accumulating a trajectory.

For the revised step the corresponding differences in power are about $-2.2$
times the same powers of ten and in angular momentum about $-1.67$ times those
powers.

```python
# Continue using compare and update.
from math import cos, sin, tau, sqrt, fsum


def prediction(period, e, shrink):
    shape = 1 + 73 * e * e / 24 + 37 * e**4 / 96
    ratio = 19 / 18 * (1 - e * e) * (1 + 121 * e * e / 304) / shape
    drift = e * ratio * shrink / (86400 * period)
    same_area = (1 - e * e) * shrink / (3 * e * 86400 * period)
    print(drift, drift / e, same_area)


prediction(0.1022515592973, 0.087777023, -1.247782e-12)
prediction(0.322997448918, 0.6171340, -2.398e-12)


def average(a, e):
    mass = F(a, 400)
    g = mass / 20
    p = a * (1 - e**2)
    force = float(mass) / p
    L = sqrt(float(mass) * p)
    orbit = tau * a * 20
    energy = []
    torque = []
    count = 96
    for i in range(count):
        t = tau * i / count
        r = p / (1 + e * cos(t))
        x = [F(r), F(0)]
        v = [F(sqrt(force) * e * sin(t)), F(L / r)]
        ans = corrections(x, v, mass, F(1, 2), 1)[0]
        dt = r * r / L / orbit * tau / count
        energy.append(dt * float(ans.outward))
        torque.append(dt * float(ans.angular))
    k = 32 * float(g) * float(mass) ** 2 / (a**4 * (1 - e * e) ** 3.5)
    power = k / 400 * (1 + 73 * e * e / 24 + 37 * e**4 / 96)
    loss = k * (1 - e * e) * (1 + 7 * e * e / 8)
    assert abs(fsum(energy) / power - 1) < (0.15 if both else 0.09) / a**2
    assert abs(fsum(torque) / loss - 1) < (0.15 if both else 0.09) / a**2
    print(a, e, fsum(energy) / power - 1, fsum(torque) / loss - 1)


for ecc in [0.087777023, 0.6171340]:
    for radius in [8, 80, 800, 8000]:
        average(radius, ecc)
```

### Check the backward turn

Use ordinary Cartesian coordinates on the conservative orbit for this separate
calculation. At 32,768 steps per nominal period the leading estimate agrees with
the accumulated turn to better than one part in a million at both
eccentricities. The estimate uses the
[same tick convention](../strength/source_strength.md#an-attempt-to-set-the-coefficient-to-one)
as the strength calculation.

```python
from math import atan2, hypot, sqrt, fsum, tau


def backward(n, e):
    # Unit semimajor axis. n steps per unperturbed period.
    nu = tau / n
    M = nu**2
    x, y = 1 - e, 0
    v, w = 0, nu * sqrt((1 + e) / (1 - e))
    answer = []
    for _ in range(n):
        r = hypot(x, y)
        d = hypot(x + v, y + w)
        s = d
        for _ in range(12):
            b = 2 * M / (r * s * (r + s))
            a = sqrt(1 + b)
            s = d / a
        X, Y = (x + v) / a, (y + w) / a
        u = b / (a + 1)
        # Use a-1 from the squared rate to avoid cancellation.
        V, W = v - u * (x + X), w - u * (y + Y)
        sine = x * Y - y * X
        cosine = x * X + y * Y
        answer.append(-2 * atan2(u * sine, (a + 1) * (r * s + cosine)))
        x, y, v, w = X, Y, V, W
    L = x * w - y * v
    radius = hypot(x, y)
    angle = atan2(-v * L / M - y / radius, w * L / M - x / radius)
    assert abs(angle - fsum(answer)) < 3e-11
    return fsum(answer) / tau


def leading(nu, e):
    return -((nu / 2) ** 2) * (1 + 1.5 * e**2) / (1 - e**2) ** 3


for ecc in [0.087777023, 0.617134]:
    for n in [128, 512, 2048, 8192, 32768]:
        z = backward(n, ecc)
        print(ecc, n, z, z / leading(tau / n, ecc) - 1)

period = 0.1022515592973 * 86400
nu = tau / period
e = 0.087777023
q = 1.0714


def forward(q):
    return 1296000 * 3 * (nu * 1.415028603 * (1 + q) / 0.999936) ** 2 / (1 - e**2)


print(
    "turn, ratio error, measured",
    forward(q),
    forward(q + 0.0011) - forward(q),
    0.1022515592973 * 16.899323 * 3600 / 365.25,
)
for h in [1, 0.3, 0.1, 5.391247e-44]:
    print(h, 1296000 * leading(nu * h, e))
print("direct at 1 second", 1296000 * backward(round(period), e))
```

### Follow the written positions

We can verify the assigned counts directly. In
[radiating.py](../../checks/radiating.py) `certify_shares` takes rational
squares in the order $|x|^2,|v|^2,|x+v|^2,M_1^2,M_2^2$. It returns the counts
only if the brackets determine them uniquely at the requested computing
precision. An inconclusive test returns `None`. The program doesn't implement
the algebraic fallback for exact ties. All the decisions below succeeded with
rational enclosures.

In the circular example we have $P=6tl$. We obtain $n=60$ and

$$
\widehat y=\frac{1150676280673073065\,x+1150676226230713961\,v}{2^{60}}.
$$

Now use the [same eccentric pair](#follow-the-pair) for 1,006 steps. Keep
**every** written position and velocity as rational numbers. The number of
halvings ranges from 58 to 84. The total is 77,562. Finite can still be very
expensive. The reporting code uses 55 decimal digits. None of those decimal
readings go back into the motion.

Reconstruct the outgoing and nearby amounts from the **actual** sequence. Step
two is the first to have both preceding positions, and step 1,003 the last with
three following positions. Sum all 1,002 balances including the nearby term at
each boundary. Divide the residual by the total outgoing amount. Also add up the
absolute values of the individual residuals before dividing.

| Quantity         |               Outgoing |      Signed fraction | Absolute sum as a fraction |
| ---------------- | ---------------------: | -------------------: | -------------------------: |
| Energy           | $7.62083\times10^{-8}$ | $-3.76\times10^{-7}$ |        $4.35\times10^{-5}$ |
| Angular momentum | $3.86333\times10^{-6}$ | $-2.72\times10^{-7}$ |        $3.14\times10^{-5}$ |

These errors include replacing the actual motion by conservative trials in the
reaction. The comparison with an observation comes separately below.

```python
from fractions import Fraction as F
from mpmath import mp
from radiating import certify_shares


def positions(N, bits):
    # Both pairs of components use a single integer denominator.
    x, v, d = (32, 0), (0, 1), 10
    c = F(1, 10000)
    for j in range(N + 1):
        X, V = ([mp.mpf(i) / d for i in z] for z in (x, v))
        if j == N:
            yield X, V, None
            return

        def length2(z):
            return F(z[0] ** 2 + z[1] ** 2, d * d)

        u = (x[0] + v[0], x[1] + v[1])
        step = certify_shares((length2(x), length2(v), length2(u), c, c), bits=bits)
        assert step is not None
        yield X, V, step

        def pair(a, b):
            return tuple(a * i + b * k for i, k in zip(x, v))

        x, v = pair(step.yx, step.yv), pair(step.wx, step.wv)
        d <<= step.depth


def dot(x, y):
    return sum(a * b for a, b in zip(x, y))


def skew(a, b):
    return (a[0] - a[1]) * b[2] - a[2] * (b[0] - b[1])


def product(a, b):
    return dot(a, b) + a[2] * b[2]


def examine(trajectory):
    g = mp.mpf(1) / 1000
    E, L, Q = [], [], []
    for x, v, _ in trajectory:
        r2 = dot(x, x)
        E.append(dot(v, v) / 2 - 1 / (50 * mp.sqrt(r2)))
        L.append(x[0] * v[1] - x[1] * v[0])
        Q.append(
            mp.matrix([x[0] ** 2 - r2 / 3, x[1] ** 2 - r2 / 3, x[0] * x[1], -r2 / 3])
        )
    n = len(Q) - 1
    U = [Q[i + 1] - Q[i] for i in range(n)]
    R = [(Q[i + 1] + Q[i]) / 2 for i in range(n)]
    A = {i: U[i] - U[i - 1] for i in range(1, n)}
    S = {i: A[i + 1] - A[i] for i in range(1, n - 1)}
    J = range(2, n - 1)
    C = {i: g * (product(U[i - 1], S[i]) - product(U[i], S[i - 1])) for i in J}
    H = {i: 2 * g * (skew(R[i - 1], S[i]) - skew(R[i], S[i - 1])) for i in J}
    for field, near, power in (
        (E, C, lambda i: g * product(S[i], S[i])),
        (L, H, lambda i: 2 * g * skew(A[i], A[i + 1])),
    ):
        a, b = 2, n - 2
        residuals = [
            field[i + 1] - field[i] + near[i + 1] - near[i] + power(i)
            for i in range(a, b)
        ]
        out = mp.fsum(power(i) for i in range(a, b))
        print(
            "steps",
            b - a,
            *(
                mp.nstr(z, 10)
                for z in (
                    field[b] - field[a],
                    near[b] - near[a],
                    out,
                    mp.fsum(residuals) / out,
                    mp.fsum(abs(y) for y in residuals) / out,
                )
            ),
        )
    return Q


mp.dps = 55
for v in (F(0), F(1, 16)):
    sq = (F(1), v * v, 1 + v * v, F(1, 512) ** 2, F(1, 512) ** 2)
    print(certify_shares(sq, bits=256))
traj = list(positions(1006, 256))
depths = [z.depth for x, v, z in traj if z]
print("depth", min(depths), max(depths), sum(depths))
Q = examine(traj)
```

### Compare the size with a measurement

For the [Double Pulsar](../early_orbits/orbit_and_shape.md#two-more-checks) take
one step from closest approach on the fitted ellipse, treated as a leading
Kepler orbit. The period change inferred from timing, after the corrections
including the estimated mass loss, has fractional uncertainty about
$6.3\times10^{-5}$. Compare the energy cost of writing just this step with the
**mean** orbital loss per tick inferred from that change.

Use the period $P$ in seconds, tick duration $\tau$ in seconds, orbital size $a$
in light-seconds and $\beta=2\pi a/P$. In this estimate $P$ replaces the three
wave contributions above. At fixed total strength, $\beta^2$ varies as
$P^{-2/3}$. Differentiating the energy $-\beta^2/2$ gives a mean loss
$\beta^2 |\dot P|\tau/(3P)$.

Each writing error is bounded by $f=(r+1)/(2N)$ for speed below one. Check that
both resulting speeds are below one and both separations exceed $r/2$. Then the
kinetic energy changes by at most $f$ between the ideal and written answers. The
potential changes by at most $4Mf/r^2$. Use the central inputs below as exact
fractions for the count test, including the truncated value of $\pi$.

| Tick duration in seconds | Halvings | Bound on energy error divided by mean loss |
| ------------------------ | -------: | -----------------------------------------: |
| 1                        |      141 |                        $3.3\times10^{-21}$ |
| $5.391247\times10^{-44}$ |      573 |                        $7.3\times10^{-65}$ |

These are scales for the writing error at one orbital phase. They don't bound
the error of the [motion equation](#how-far-does-the-ellipse-turn-in-one-step),
compare a timing fit over many years or distinguish tick durations.

```python
from fractions import Fraction as F
from radiating import certify_shares

P = F("0.1022515592973") * 86400
e = F("0.087777023")
q = F("1.0714")
a = F("1.415028603") * (1 + q) / F("0.999936")
beta = 2 * F("3.14159265358979323846") * a / P
loss = F("1.247782e-12")
for tick in (F(1), F("5.391247e-44")):
    M = beta**2 * a / tick
    A = M / (1 + q)
    r = a * (1 - e) / tick
    v2 = beta**2 * (1 + e) / (1 - e)
    sq = (r * r, v2, r * r + v2, (q * A) ** 2, A**2)
    c = certify_shares(sq, bits=2048 if tick < 1 else 512)
    assert c
    D = 2**c.depth
    f = (r + 1) / (2 * D)
    Y = (c.yx**2 * r * r + c.yv**2 * v2) / D**2
    W = (c.wx**2 * r * r + c.wv**2 * v2) / D**2
    assert Y > (r / 2 + f) ** 2 and W < (1 - f) ** 2
    bnd = f * (1 + 4 * M / r**2)
    secular = beta**2 * tick * loss / (3 * P)
    print(float(tick), c.depth, float(f), float(bnd / secular))
```
