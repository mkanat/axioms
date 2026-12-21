# From a fall to a finite Change

> **[Traditional physics and experiments](../README.md)** · Converting free fall
> into a finite step starts with prescribed dynamics for the cloud.

[Gravity](../../../README.md) ·
[What changes when it arrives?](../../topics/field.md)

[Two echoes](falling_cloud.md) ·
[Algebra and numerical checks](../checks/cloud.md)

## The smooth solution

Use $n$ for the mark count, interpolated for this calculation. Take the
[comparison of mechanisms](ten_velocities.md) with $A=1$, $Q=I$ and
$w=-v\hat r$, where $\hat r$ points outward. Write the squared interval as

$$
ds^2=-dn^2+(dR+v\,dn)^2+R^2 d\Omega^2,
\qquad m(n,R)=Rv^2/2.
$$

This is a choice of flat spatial slices for spherically symmetric dust with zero
orbital energy per layer above rest. It allows the density $\rho$ to vary. Use
the field law with zero background term. In the local falling frame the Einstein
tensor has entries

$$
G_{\hat 0\hat 0}=\frac{2m_R}{R^2},\qquad
G_{\hat r\hat r}=P=\frac{2(m_n-vm_R)}{R^2 v},\qquad
G_{\hat\theta\hat\theta}=G_{\hat\phi\hat\phi}=P+\frac R2 P_R
$$

and all cross terms vanish. Subscripts on $m,P$ denote partial derivatives. Use
this expression away from $R=0$ and $v=0$, taking regular limits where
available. The frame velocity $\partial_n-v\partial_R$ follows a geodesic. The
[symbolic check](../checks/cloud.md#all-the-field-equations) verifies these
claims from the metric.

Thus for pressureless matter

$$
m_R=4\pi\chi\rho R^2,\qquad m_n-vm_R=0.
$$

The second equation keeps $m$ fixed on a falling layer. The first assigns its
strength, with the same undetermined $\chi$ as in
[the source problem](../strength/source_strength.md). In an exterior vacuum
$m=M$ is constant. Choose the inward branch $v=\sqrt{2m/R}$. Integration along
the layer gives

$$
Y=R^{3/2},\qquad Y'=-3\sqrt{m/2},\qquad
X=Y^2=\frac92 m [F(m)-n]^2.
$$

Here $F(m)$ is the reading at which the layer would reach the center. As long as
layers remain ordered, $m$ itself can label them in a region of positive
density. This is the
[marginally bound dust solution](https://doi.org/10.1017/S1446181100012670). The
exact update on sampling it is a special case of the proposed smooth law.
Conversely, repeating a step at integer marks alone does not determine what
happens between them. Our light calculation uses the linear interpolation in
$Y$.

## A check before every step

Set $u=F(m)-n$. On each smooth part,

$$
X_m=\frac92 u\big(u+2mF'(m)\big),\qquad
\chi\rho=\frac{3}{4\pi X_m}.
$$

We need both $u$ and $u+2mF'(m)$ to be positive. Store a continuous piecewise
affine $F$ with rational breakpoints and coefficients on a finite interval
starting at zero. Test $u>0$ and $u+2mF'>0$ on each piece at both endpoints,
using the slope of that piece. Do this at the **end** of the proposed stride.
Both expressions are affine in $m$ there and decrease through the stride. This
checks every layer and all intermediate readings, including one-sided limits. At
the central label $X=0$ throughout, so apply the density formula by a limit.

For instance take $F=19/2-m$ for $0\le m\le 2$. The first vanishing of the
second factor occurs at the outer edge at $n=7/2$. We must stop after tick 3.
Looking only at $u$, we could have gone as far as tick 7 and let layers pass
through one another.

## The Change at the newest mark

The Observer need not start by taking a square root. Keep two numbers $X$ and
$W=-X'$ for each selected layer. For a stride of $h$ ticks use

$$
X_{\mathrm{next}}=X-hW+\frac92 m h^2,\qquad
W_{\mathrm{next}}=W-9mh.
$$

Here $h$ counts steps. The time ruler gap is already the unit. Use $h=1$ when a
new present is created. The pair $X=9mu^2/2$, $W=9mu$ goes into the same pair
with $u$ replaced by $u-h$. Two strides compose by addition. The quantity
$W^2-18mX$ stays zero, and the centered second difference of $X$ is $9mh^2$. If
only two successive volumes are supplied, the product $X_{n-1}X_n$ is a rational
square on this rational branch. One integer square root each on the reduced
numerator and denominator suffices to recover
$m=2(X_{n-1}+X_n-2\sqrt{X_{n-1}X_n})/9$.

Here is one way to realize an actual movement of a marker $P$ on a ray from $O$.
Choose its **bare distance in gaps** to record $X$. For a one-tick step put

$$
\lambda=\left(\frac{u-1}{u}\right)^2,\qquad
P_{\mathrm{next}}=(1-\lambda)O+\lambda P.
$$

For instance, the outer marker in Figure 1 starts at 110592 and moves to 107163,
then to 103788. To express the update in comparisons with the newest point $T$,
it must give

$$
TP_{\mathrm{next}}^2=(1-\lambda)TO^2+\lambda TP^2
                      -\lambda(1-\lambda)OP^2,\qquad
OP^2=2TO^2+2TP^2-4T(O,P)^2.
$$

This single distance test would leave the direction undecided. For $\lambda=p/q$
require the full vector equality by
[padded midpoint comparisons](../../../../gravity_from_similarity.md#92-how-to-compare-two-sums-of-steps).
Keep the old position as a Collection of fixed references or by its old rational
coefficient on a marked ray. Then impose $qP_{\mathrm{next}}=(q-p)O+pP$,
substituting that old expression and clearing denominators. Include $T$ with
equal weight in both lists.

Use finitely many selected labels. Keep endpoints outside the traversed
intervals, and auxiliary records off the rays. Inner markers move first. Until
the stopping test fails, each target is beyond the new inner markers and short
of any outer marker still waiting to move. Thus no Change requires coincident
individuals. One can use separate rays as well. As in
[the wave calculation](../waves/pulse_calculation.md#what-the-observer-can-do),
use two sets of auxiliary records, with the new mark triggering the first Change
and each completed Change triggering the next. The piecewise formula describes
the intermediate layers in the calculation. It creates no infinite collection of
Entities.

A rod reads $R=X^{1/3}$. A comparison with any rational $d\ge 0$ reduces to
comparing $X$ with $d^3$. For a local trial velocity $b$ of the volume marker in
the drawing $X\hat r$, resolve it parallel and perpendicular to the ray. Away
from the center the squared mechanism rate becomes

$$
D=1-X^{-4/3}\left(|b_\perp|^2+(b_\parallel+W)^2/9\right).
$$

Indeed $dR/dX=1/(3X^{2/3})$, while the transverse scale is $R/X$. Taking
$b_\parallel=-W$ with no transverse step gives the falling mechanism rate one.
The comparison with zero can again use cubes of nonnegative quantities. The
volume coordinate is a choice of representation. A Rule for a real rod would
still have to make its constituents give that reading.

## Could the marker itself be at the physical radius?

For the uniform example in Figure 1, $R_0=48$ and $R_1^3=107163$. This last
integer lies strictly between $47^3$ and $48^3$. Its cube root is irrational by
the rational root test. So is $R_1^2$, since otherwise dividing $R_1^3$ by it
would give a rational radius. Start with rational squared distances in units of
a retained gap. At every one-Entity Change or creation
[there is a history keeping them rational](../../axioms/constructions.md#why-one-change-always-has-a-rational-option).
A finite procedure required to succeed on every allowed history cannot force
that first physical position.

**What if the starting arrangement contains irrational distances?** A finite
seed might provide exactly the numbers for a specified finite run. There is a
stronger obstruction to one fixed seed providing an unlimited run. Take the
expanding version of the same dust solution. Start at $n=1$ with $M=6$ and
$R_n=3n^{2/3}$. Can one finite initial arrangement guarantee that distance at
every subsequent mark?

Use the field $L$ generated over the rationals by all squared distances in the
initial drawing, measured with the retained unit. Repeat the
[one-Change proof](../../axioms/constructions.md#why-one-change-always-has-a-rational-option)
over $L$. Linear elimination, the stationary equations at tangency and the
density argument still work. The field lies in the reals and contains all
rationals. We can therefore follow a history on which all squared distances stay
in $L$ at every finite stage.

At a prime reading $p$ we would need $R_p^2=9p\sqrt[3]p$. This puts $\sqrt[3]p$
in $L$ for **every prime**. Here is why that is impossible.

1. Pick a maximal algebraically independent subset $t$ of the finitely many
   generators of $L$. The remaining generators are algebraic over
   $\mathbb Q(t)$, so $L$ has finite degree over that field. Any finite
   extension $E$ of $\mathbb Q$ contained in $L$ satisfies
   $[E:\mathbb Q]\le [L:\mathbb Q(t)]$. Indeed the entries of $t$ stay
   algebraically independent over $E$ by transitivity of algebraicity. Clear
   denominators and compare coefficients to see that a rational basis of $E$
   stays independent over $\mathbb Q(t)$.
2. Adjoining real cube roots of $k$ distinct primes to the rationals gives
   degree $3^k$. To see this, keep the induction claim that an element of the
   field with nonzero rational cube is a rational number times a product of the
   cube roots to powers 0, 1 or 2. This holds initially. Unique prime
   factorization then excludes a cube root of the next prime $p$. Its cubic
   polynomial is irreducible since it has no root in the real field built so
   far.
3. Write $r=\sqrt[3]p$. An element of the new field is $A+Br+Cr^2$ with
   coefficients from the previous field. If it has nonzero rational cube,
   replacing $r$ by $\zeta r$ for a primitive complex cube root of unity
   multiplies the element by $1,\zeta$ or $\zeta^2$. The three powers of $r$
   stay independent over the previous field with $\zeta$ adjoined. Separate real
   and imaginary parts of any relation to check this. Thus only one of $A,B,C$
   can be nonzero. Its cube is rational, proving the induction claim.

The degrees cannot grow unboundedly inside $L$. This rules out the indicated
**literal distance** in an arbitrarily long expansion, even with a finite
irrational starting apparatus. It leaves open records read by mechanisms, finite
precision, a different dynamics and a finite lifetime. No infinity of labels is
required for the argument. For each proposed seed a contradiction occurs after
finitely many steps.

## When has the flash arrived?

Take $F$ constant. Then $\chi\rho=1/(6\pi u^2)$ and $v=2R/(3u)$. As in
[Kanai, Siino and Hosoya](https://doi.org/10.1143/PTP.125.1053), the boundary
falls freely into the vacuum geometry with strength $M$. For a flash emitted at
countdown $u_e$,

$$
\frac{d}{dn}\left(\frac{R_\gamma}{u^{2/3}}\right)=
\frac{\pm1}{u^{2/3}},\qquad
R_\gamma=3u^{2/3}(u_e^{1/3}-u^{1/3})
$$

on the first outward leg, using the plus sign. The mirror remains at
$R_s/u^{2/3}=3c$, $c^3=M/6$. Each leg takes the same decrease $c$ in the cube
root of the countdown. Reflections are immediate, even between marks.

For $\ell$ legs put $d=\ell^3 M/6$. At a mark $0<u\le u_e$ the arrival test is
just

$$
\boxed{(u_e-u-d)^3\ge 27u_e u d}.
$$

Set $A^3=u_e$, $B^3=u$, $C^3=d$ with nonnegative roots. The test asks if
$A\ge B+C$. Indeed

$$
A^3-B^3-C^3-3ABC=(A-B-C)(A^2+B^2+C^2+AB+AC-BC)
$$

and the second factor is positive. Cube both sides of $A^3-B^3-C^3\ge 3ABC$. A
contact exactly on a mark is included. There is no rounding of the actual
reflection to the reporting tick.

At first contact the countdown is $(u_e^{1/3}-c)^3$ if $u_e^{1/3}>c$. The
surface is then outside $2M$ exactly when this exceeds $4M/3=(2c)^3$. Hence
$u_e>9M/2$ is the escape test.

## How much does a whole tick hide?

Take the emission as mark zero. The first two reports 488 and 784 imply actual
arrivals $487<a\le488$ and $783<b\le784$. For each pair on this rectangle set
$d=2a-b$. Solving the echo quadratic gives

$$
K=\frac{d^2}{3(b+\sqrt{b^2-4d^2/3})},\qquad
x=1+\frac{d}{6K}.
$$

The bounds $190\le d\le193$ and $783\le b\le784$ give $x>4$. The third arrival
$t=3(b-a)+6K$ decreases with $a$ and increases with $b$. Writing $H=3x^2-6x+2>0$
and differentiating gives

$$
t_a=-3(3x^2-10x+6)/H,\qquad t_b=3(3x^2-8x+3)/H.
$$

At $(488,783)$ and $(487,784)$ we get 933.5767 and 937.9845, respectively. The
possible next whole-tick reports therefore run from 934 to 938. At these same
corners the values of $M$ are 6.0721 and 5.8731, ordered the other way. The
uncertainty in the predictions comes only from the two reporting intervals. The
model itself could be wrong.

## Where the repetition fails

**Change the release.** In a more general spherical dust solution, write
$R'^2=2m/R+E+\Lambda R^2/3$ with signed orbital energy parameter $E$ fixed for
each layer. The spatial geometry changes when $E\ne 0$. Differentiating on a
moving branch gives

$$
X''=9m+6ER+3\Lambda X,\qquad
Y''=\frac{3E}{4\sqrt R}+\frac34\Lambda Y.
$$

For $E=0$ and positive $\Lambda$, equally spaced samples obey
$Y_{n+1}+Y_{n-1}=2\cosh(\sqrt{3\Lambda/4})Y_n$ in tick units. Repetition of the
previous change fails. The observed
[expansion history](../cosmology/expansion.md) is already a warning against
using the simple cloud Rule as a general description of the universe.

**Give one layer a finite mass of its own.** A finite list of sample points in a
smooth cloud is different from a collection of massive, infinitely thin shells.
Take one round dust shell. Use the
[thin-shell junction condition](https://doi.org/10.1103/PhysRevD.66.084021) on
the ordinary exterior branch. Set $\Lambda=0$. Call the inner and outer vacuum
strengths $m$ and $M$, and the shell's proper mass in strength units $q>0$. A
dot uses a local mechanism moving with the shell. Write

$$
B=\sqrt{1-2m/R+\dot R^2},\qquad
B-\sqrt{1-2M/R+\dot R^2}=q/R.
$$

Solving gives

$$
M=m+qB-\frac{q^2}{2R}.
$$

The shell's own binding already appears. If we split $q=q_1+q_2$ in this
calculation at a common radius and velocity, the second piece starts with
$B-q_1/R$. The cross term then makes the sum agree exactly with the unsplit
answer. This checks the instantaneous accounting only.

Set $e=(M-m)/q$ and $D=m+M$. On the stated branch,

$$
\dot R^2=e^2-1+\frac D R+\frac{q^2}{4R^2},\qquad
\frac{d^2(R^3)}{ds^2}=6R(e^2-1)+\frac92D+\frac{3q^2}{4R}.
$$

Even $e=1$ leaves an extra $1/R$ term. The shell has its own simple countdown in
local readings $s$. Put $z=\sqrt{DR+q^2/4}$. Then

$$
J(R)=\frac{2}{3D^2}\left[z^3-\frac34q^2z+2(q/2)^3\right],
\quad
\frac{dJ}{dR}=\frac R z,\quad
\frac{dJ}{ds}=-1
$$

on the infalling $e=1$ branch. Only differences of $J$ are needed. Use them
where the assumed signs of the square roots hold. The local reading $s$ has yet
to be related to the common mark count in a universe of several such shells. The
simple volume update cannot do that work.
