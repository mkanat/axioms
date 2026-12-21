# Double the track

> **[Traditional physics and experiments](../README.md)** · The calculation
> extends a spatial response model to moving sources, light and interactions
> between bodies.

[Gravity](../../../README.md) ·
[Which Change reaches us?](../../topics/propagation.md)

[One moving step](../../rules/one_moving_step.md) ·
[Move the receiver](#move-the-receiver) · [Both bodies move](#both-bodies-move)
· [Checks](../checks/track.md)

We will derive the moving layer in three parts. The argument is for one
component at a time. We haven't decided how strong the source is, or which
components change.

## Keep the positions

Use a pattern $h_n$ of readings in three spatial directions, with a quiet past.
Test it against $\exp(\boldsymbol k\cdot\boldsymbol x)$. We can think of this as
keeping a list of powers along the ruler $\boldsymbol k$, with the $j$th power
divided by $j!$. Adding two displacements multiplies their exponentials. So
combining two translated patterns multiplies their lists as power series.

Write $q=|\boldsymbol k|$ and

$$
C_m=\cosh(mq),\qquad K_m=\frac{\sinh(mq)}q,\qquad C=C_1 .
$$

At $q=0$ take $K_m=m$. These are the
[free midpoint and change of step](../../rules/carrying_a_change.md#a-finite-list-of-readings-that-describes-the-whole-pattern)
tested on the exponential. The average of the exponential on a sphere of radius
$m$ is $\sinh(mq)/(mq)$ since its projection on a diameter is uniform.
Multiplying by $m$ gives $K_m$. Differentiating the spatial radius in this
formula gives $C_m$. Our update is

$$
h_{n+1}=2C h_n-h_{n-1}+\text{input at }n.
$$

Consider a segment of displacement $\boldsymbol v$, with $|\boldsymbol v|<1$.
Let $a=\boldsymbol k\cdot\boldsymbol v$ and $z=\exp(a)$. The segment contributes
an unknown pattern $F(\boldsymbol k)$ about its start to the update there and
$B(\boldsymbol k)$ about its finish to the following update. Those are the only
direct inputs. We assume they have bounded spatial range and add independently
for successive segments. Their totals add to one by choice of unit for this
component at this velocity.

The first reading for a unit segment from the origin is $F$. Now take **two**
consecutive such segments. The three updates receive $F$, $z(B+F)$ and $z^2B$.
The next has no input. Thus

$$
\begin{aligned}
h_1&=F,\\
h_2&=2CF+z(B+F),\\
h_3&=2Ch_2-h_1+z^2B,\\
h_4&=2Ch_3-h_2.
\end{aligned}
$$

Subtract $2C_2 h_2$ from $h_4$ and use $C_2=2C^2-1$. We are left with
$2Cz^2B+z(B+F)$.

## Require the two experiments to agree

In the doubled experiment ask for four times the one-segment response with each
displacement doubled at corresponding marks. Doubling a displacement replaces
$\boldsymbol k$ by $2\boldsymbol k$. Comparing the first reading and then the
second gives

$$
\boxed{
\begin{aligned}
4F(2\boldsymbol k)&=2CF+z(F+B),\\
4B(2\boldsymbol k)&=2CB+z^{-1}(F+B).
\end{aligned}}
$$

In the second line we divided by $z^2$ to refer both patterns to the finish.
Later even readings obey the free recurrence with $C_2$. These two tests
therefore suffice. We didn't impose a reversal of the arrow of time.

As in
[the simple calculation](../../rules/one_moving_step.md#how-much-comes-from-the-start),
at zero both totals are $1/2$. Choose any ruler and compare terms of degree
$j>0$ along it. All products involving lower powers are already known. The
matrix multiplying the new coefficients is

$$
\begin{pmatrix}r-3&-1\\-1&r-3\end{pmatrix},
\qquad r=4\cdot2^j.
$$

Its determinant is $(r-4)(r-2)>0$. For example, at the first power the two right
sides are $a$ and $-a$. The answers are $a/6$ and $-a/6$.

This proves uniqueness at all degrees. For bounded finite signed measures,
agreement on directional powers gives agreement on polynomials, hence on all
continuous tests on the common compact support. The multiplication of lists and
the free recurrence also work on derivatives of compact patterns by applying the
derivatives to the test.

There is a convenient closed form. Put $Q=q^2-a^2$. Then

$$
\boxed{QF=C+aK_1-z,\qquad QB=C-aK_1-z^{-1}.}
$$

To check it, double the arguments. $Q$ becomes $4Q$, $z$ becomes $z^2$ and $K_1$
becomes $C K_1$. Substitute in the two tests above. The terms containing $Cz$ in
the first cancel, leaving $2C^2-1+2aC K_1-z^2$. The second works with $a$
reversed.

There is no division problem at zero. The term of degree $j$ in $F$ is

$$
\boxed{
F_j=\frac{1}{(j+2)!}\sum_{i=0}^{\lfloor j/2\rfloor}
a^{j-2i}q^{2i}.
}
$$

Multiplication by $Q$ cancels successive terms. For $B_j$ multiply $F_j$ by
$(-1)^j$. In particular a stationary segment gives $F+B=2(C-1)/q^2$, the
[held input](../../rules/how_the_change_spreads.md#a-steady-input) on this test.

## Draw the answer

The following construction proves existence. A convenient way to add the
spherical patterns is to index them by a **spatial fraction** $s$ from zero to
one. Scale the displacement $\boldsymbol v$ by $s$. About the resulting center
take the sphere of radius $m-s$ with total share $(m-s)\,ds$. This is an
integral for finding the spatial pattern of a whole-mark reading. The only mark
in its result is the integer $m\ge1$.

Its test on the exponential is

$$
H_m=\int_0^1 e^{sa}K_{m-s}\,ds .
$$

To see which inputs it uses, write $P_j=C_j+aK_j$. Direct differentiation gives
$\frac{d}{ds}(e^{sa}P_{m-s})=-Q e^{sa}K_{m-s}$. Hence

$$
\boxed{QH_m=P_m-zP_{m-1}.}
$$

At $m=1$ this gives $F$. At $m=2$ it gives $2CF+zB$. From then on each $P$
follows the free recurrence. This verifies the answer from the two end patterns.
We could have calculated every coefficient of $H_m$ by the recurrence without
using fractional labels. $B$ itself is the reflected first pattern, so both
inputs exist as bounded-range measures.

The spheres nest strictly because increasing $s$ by any amount shrinks the
radius by more than the center moves. They cover the layer

$$
|\boldsymbol x|<m,\qquad
|\boldsymbol x-\boldsymbol v|>m-1
$$

exactly once, leaving out its boundaries. Write
$\boldsymbol x=s\boldsymbol v+(m-s)\boldsymbol n$ with $|\boldsymbol n|=1$. The
layer's thickness along its normal per unit $s$ is
$1-\boldsymbol n\cdot\boldsymbol v$. Divide the share by the swept volume. The
density in the layer is

$$
\frac{1}{4\pi\Delta},\qquad
\Delta=(m-s)(1-\boldsymbol n\cdot\boldsymbol v).
$$

To eliminate even the spatial fraction put $p=m-\boldsymbol x\cdot\boldsymbol v$
and $c=1-|\boldsymbol v|^2$. Then

$$
\boxed{\Delta^2=p^2-c(m^2-|\boldsymbol x|^2).}
$$

These are just the endpoints in [six readings](six_readings.md), with
$\Delta=\sqrt c\,R$. This calculation recovers the
[continuous arrival factor](moving_pull.md#what-arrives-from-a-moving-source)
from the doubling test. No measurement of an intermediate position was used. The
densities do not decide values exactly **on** the boundaries. The next argument
uses weighted integrals that are independent of choices on those surfaces.

## How a receiver adds the changes

For the
[stationary pair](../../rules/one_moving_step.md#a-reading-at-a-mark-or-a-change-during-a-step)
take the shares $w_j(r)$ to have finite support at each scale. Let $E_n$ average
a function of the lag $J$ in the experiment enlarged by $N=2^n$. We ask for
three properties.

1. Nonnegative shares with sum one.
2. Invariance under combining two source steps and two receiver steps.
   Equivalently $E_n f=E_{n+1} g$ where $g(2j)=f(j)$ and
   $g(2j+1)=(f(j)+f(j+1))/2$.
3. $E_n|J/N-r|\to0$. On large scales there is a definite travel distance per
   mark. We use it as our unit. This is where the travel Rule enters.

Start with the function that reads one at lag $i$ and zero elsewhere. One
doubling inserts the mean of each neighboring pair. Every doubling just
resamples the same piecewise linear function on a finer grid. At scale $N$ the
value at $J$ is therefore

$$
H_i(J/N),\qquad H_i(y)=\max(0,1-|y-i|).
$$

The original share is exactly $E_n H_i(J/N)$ for **every** $n$. As $H_i$ changes
by at most the change of its argument,

$$
|w_i(r)-H_i(r)|\le E_n |J/N-r|\to0.
$$

The only possible answer is $w_i(r)=H_i(r)$. Conversely these shares sum to one.
Directly distributing each fine lag to its two neighbors on the larger grid
gives the required doubling identity. Only lags within one tick of the expected
delay occur.

[Arrival.lean](../../checks/Arrival.lean) proves uniqueness. It uses a positive
normalized linear average at each scale. The proof can consider arbitrarily many
doublings. To carry out the Rule at a given mark we use the two adjacent lags
and their shares. For rational squared distances these shares are algebraic. A
[physical readout](../present/halfway.md) still needs its own finite comparison.

## Two moving steps

Let both the source and the receiver move. We want the weak phase that the
source step $AB$ contributes **to the receiver** on $PZ$. Work with completed
records or a trial with specified endpoints. We need records for every source
step that can contribute. Some receiver steps meet changes from several source
steps.

Take the [six readings](six_readings.md#take-six-readings) $a,b,c,m,n,s$ with
$c>0$, $s\ge0$. In particular $c=[AB]$ is a square here. Both steps last one
mark in our original drawing. Let $d$ be the number of marks from $A$ to $P$.
Ignore $d<0$. For a fraction $y$ of the receiver step, the squares relative to
$A$ and $B$ are

$$
a(y)=a+(m-a-s)y+sy^2,\qquad
b(y)=b+(n-b-s)y+sy^2.
$$

**Find the part that counts.** Take the first $y$ in $[0,1]$ with $d+y\ge0$ and
$a(y)\ge0$. Call it $y_0$. Do the same for $d+y\ge1$ and $b(y)\ge0$ to get
$y_1$. Use one for a missing arrival. A signal gains on the receiver or keeps up
with it, so once reached it stays reached. Each endpoint takes at most a
quadratic comparison. A zero width gives zero contribution.

**Find the distances.** Put

$$
p=(a-b+c)/2,\quad q=(m-n-a+b)/2,\quad
Q(y)=(p+qy)^2-c\,a(y),\quad w=\sqrt{q^2-cs}.
$$

In the source's drawing the date of the moving receiver relative to $A$ is
$(p+qy)/\sqrt c$. Thus $\sqrt Q$ is its distance to the source multiplied by
$\sqrt c$. And $w$ is the length of its whole spatial step multiplied by the
same factor. Keep clear of the source. Put $r_i=\sqrt{Q(y_i)}$ and
$L=w(y_1-y_0)$.

**Add the phase.** Use energies $e_A,e_P$ in the original drawing, in radians
per tick. For matter with
[rest phase rates](../strength/source_strength.md#an-attempt-to-set-the-coefficient-to-one)
$b_A,b_P$ take $b_A=e_A\sqrt c$ and $b_P=e_P\sqrt s$. Our answer is

$$
\boxed{\delta\phi=\chi e_A e_P (2q^2-cs)
\begin{cases}
\displaystyle \frac{1}{w}\log\frac{r_0+r_1+L}{r_0+r_1-L}& w>0,\\
\displaystyle \frac{y_1-y_0}{r_0}& w=0 .
\end{cases}}
$$

When both stay put $w=0$, $q=c=s=1$. The overlap is the share $w_d(r)$ above.
When they coast together the distance in the source's drawing also stays
constant. A light receiver can use $s=0$ at fixed $e_P$. This is the limit for a
**phase response** at fixed energy, equivalently the extra light travel times
the light frequency in radian units. We haven't assigned a rest frame to the
light.

## What did we add to get it?

At one location expand the proposed phase $-b_P\sqrt{D}$ to first order in
$M_A=\chi b_A$ using the
[allowance $D$](six_readings.md#what-would-the-source-say). For $s>0$ the
increase per step is

$$
\frac{b_P M_A}{\sqrt s}\frac{2q^2/c-s}{\sqrt{Q(y)/c}}
=\frac{\chi e_A e_P(2q^2-cs)}{\sqrt{Q(y)}}.
$$

Now require that the total first-order response stays the same on doubling both
tracks, all distances and their dates together, keeping energies and velocities
fixed. In a drawing enlarged by $N=2^n$ we add $N$ receiver steps. A step wholly
in the arriving layer uses the last expression divided by $N$ up to an error
uniformly $o(1/N)$. This local agreement is a further assumption. Take each step
crossing a boundary to cost at most a constant times $1/N$. There are at most
two such steps. We exclude impulses on a boundary and a light receiver that
stays on a front for a whole interval.

The sum then tends to the integral of that expression from $y_0$ to $y_1$. By
the doubling Rule we had its value in the first drawing. The
[triangle calculation](../stars/pulse_shape.md#one-triangle) evaluates the
integral of $1/\sqrt Q$ with just the three sides. Indeed for
$y=(1-f)y_0+f y_1$,

$$
Q(y)=(1-f)r_0^2+fr_1^2-f(1-f)L^2.
$$

[Arrival.lean](../../checks/Arrival.lean) checks this identity. It lets us
multiply the triangle factors when we join pieces. For $w=0$ use the constant
distance directly. The limit is part of the argument for the formula. The Rule
would only have to form its
[finite expression](../paths/finite_phases.md#when-the-phase-contains-a-logarithm).

This is a one-way response. Adding the reverse calculation as a second phase of
the same pair would already count a static interaction twice. A real turn or
switch requires the rest of the apparatus to balance the source.

## Move the receiver

We now ask
[where the receiver goes](moving_pull.md#what-changes-on-the-very-next-mark).
The phase of a trip and the change in its motion can be calculated together.
We'll first find the smooth answers, then give a finite Rule.

Take $d\ge1$. Keep the six readings from above. Use spatial vectors in the
original drawing, with the signal gap as unit,

$$
\boldsymbol v=B-A,\qquad \boldsymbol w=Z-P,\qquad
X=P-A-d\boldsymbol v,\qquad u=\boldsymbol w-\boldsymbol v .
$$

Here $X$ starts on the extended source line. We can use the extension even if
the source has since turned. The trial displacement $\boldsymbol w$ is the
motion ready to repeat at $P$. It can differ from the displacement that brought
us here. We use the original trial throughout the calculation and keep only
terms of first order in the strengths.

Set $T=(m-a-s)/2$. Then $c=1-|\boldsymbol v|^2$, $s=1-|\boldsymbol w|^2$ and
$q=1-\boldsymbol v\cdot\boldsymbol w$. The distance in the source's drawing
takes two useful forms,

$$
\begin{aligned}
X_y&=X+yu,\qquad H=I+\boldsymbol v\boldsymbol v^{\mathsf T}/c,\\
R(y)^2&=(p+qy)^2/c-a(y)=X_y^{\mathsf T}H X_y .
\end{aligned}
$$

**When to count a change.** Take the reading just after an arrival. Skip the
source step if $m<0$ or $b\ge0$. Otherwise use the overlap $[y_0,y_1]$ above.
Count the starting front if $a<0$ and the ending front if $n\ge0$. Thus a front
at zero has already been counted. A front at one is counted now, **even for zero
overlap**. We assume isolated crossings, away from the source. We exclude a
light trial riding a front for a whole interval.

Use completed source records covering the trial. For instance if every source is
now more than two gaps away and moves less than a gap per tick, no step
beginning now can reach the trial. All records must be available from
[the present](../../topics/present.md). The calculation doesn't supply missing
history.

### From the phase to the two changes

Write $l=(1,\boldsymbol w)$, $U=(1,\boldsymbol v)/\sqrt c$, with the time entry
negative when lowering an index. The
[whole-step response](../field/the_whole_step.md#carry-the-contributions-here)
has $h_{ab}/M=2(2U_a U_b+\eta_{ab})/R$ inside the arriving layer and zero
outside. Use two quantities there,

$$
\alpha=\frac{h(l,l)}{2M}=\frac E R,\quad
E=\frac{2q^2}{c}-s,\qquad
C_i=\frac{h_{ia}l^a+w_i h_{0a}l^a}{M}
=\frac{4q}{cR}u_i .
$$

Both vanish outside. The extra phase above is $M e_P\int_0^1\alpha\,dy$.

Use the
[free repetition Rule](../field/the_whole_step.md#where-does-the-body-go). To
keep the date increasing at unit rate subtract $\boldsymbol w$ times the time
component of the four-acceleration from its spatial part. Substitution gives the
acceleration per unit strength,

$$
\frac{\boldsymbol a}{M}=
(\nabla+\boldsymbol w\partial_t)\alpha-\frac{dC}{dy}.
$$

Here $\nabla$ changes the receiver position and $\partial_t$ its date, keeping
the trial velocity fixed. Integrate once with weight one for $\boldsymbol K$,
once with weight $1-y$ for $\boldsymbol L$. The last derivative gives
$C(0)-C(1)$ and $C(0)-\int_0^1 C\,dy$ respectively. The gradient has two parts.

1. **Within the layer** its value is $-E G X_y/R^3$, where
   $G=I-u\boldsymbol v^{\mathsf T}/c$. We have $G X_y=X+((p+qy)/c-d)u$ and
   $Gu=qu/c$.
2. **At a crossing** we also change the boundary of the layer. Call the front
   $j=0$ for $A$, $j=1$ for $B$. Let $N$ be the unit vector from that endpoint
   to the arrival position. Increase the response from zero to its value over a
   narrow range of $t-\text{distance}$ and shrink that range. The gradient
   operator gives $\boldsymbol w-N$, while the rate through the range is
   $1-N\cdot\boldsymbol w$. Reversing the switch reverses the sign. The
   resulting term for $\boldsymbol K$ is

$$
J_j=\frac{(1-2j)E}{R_j}
\frac{\boldsymbol w-N}{1-N\cdot\boldsymbol w}
=\frac{(1-2j)E}{R_j}
\frac{(d-j)u-X}{T-jq+sy_j},\qquad R_j=R(y_j).
$$

The last denominator is $(d-j+y_j)(1-N\cdot\boldsymbol w)>0$. Use $J_j=0$ if
that front doesn't cross. A sharp switch and its response are a further physical
proposal. There is no impulse in the phase itself. At the common endpoint of two
straight pieces with the same strength and motion, the two $J$ terms cancel. The
terms from $C$ give the change of the combined reading too.

### Use the same triangle

Put $\ell=y_1-y_0$, $S=R_0+R_1$ and

$$
z=\frac{\ell^2(q^2/c-s)}{S^2},\qquad
F(z)=\sum_{k=0}^\infty\frac{z^k}{2k+1},\qquad
I_0=\int_{y_0}^{y_1}\frac{dy}{R(y)}=\frac{2\ell}{S}F(z).
$$

Here $z$ is the squared third side divided by the squared sum of the other two.
It is less than one on trips that miss the source. Expanding the earlier
logarithm gives $F$ and avoids dividing by the relative speed. At zero $F=1$ and
$F'=1/3$.

To get the weighted gradients let the endpoints $X_{y_0},X_{y_1}$ vary
independently, keeping $H$ and the limits fixed. Differentiating with respect to
the first endpoint weights the integrand's gradient by $(y_1-y)/\ell$, and the
second by $(y-y_0)/\ell$. With $A_f=2\ell/[S^2(1-z)]$,

$$
-H^{-1}\nabla_{X_{y_0}}I_0=
A_f\frac{X_{y_0}}{R_0}
+\frac{4\ell}{S^3}F'(z)(X_{y_1}-X_{y_0}).
$$

Use $F+2zF'=1/(1-z)$ for the first term. Exchange endpoints for the gradient at
the other end. The two terms involving $F'$ cancel on adding the gradients. With
weights $1-y_0$ and $1-y_1$ they leave an extra factor $\ell$. Apply $G$ and put

$$
V_j=-\frac{E A_f}{R_j}G X_{y_j}+J_j,\qquad
B_f=4\left(\frac{\ell}{S}\right)^3\frac q c F'(z).
$$

The three answers per unit strength are

$$
\boxed{\begin{aligned}
\boldsymbol K&=V_0+V_1+C(0)-C(1),\\
\boldsymbol L&=(1-y_0)V_0+(1-y_1)V_1+C(0)
-\left(\frac{4q}{c}I_0+E B_f\right)u,\\
\int_0^1\alpha\,dy&=E I_0 .
\end{aligned}}
$$

Use $C(0)=4qu/(cR_0)$ only if the layer was already present, $C(1)=4qu/(cR_1)$
only if it is still present. At zero overlap take the displayed formulas
directly. Only $\boldsymbol K$ can change.

### Check with light

For $|\boldsymbol w|=1$ we have $\boldsymbol w\cdot C=2\alpha$ and
$\boldsymbol w\cdot(\nabla+\boldsymbol w\partial_t)\alpha=d\alpha/dy$. Thus

$$
\boldsymbol w\cdot\boldsymbol K=\alpha(0)-\alpha(1),\qquad
\boldsymbol w\cdot\boldsymbol L=\alpha(0)-E I_0.
$$

Starting with the speed correction $-M\alpha(0)$ from $D=0$, the shortfall in
distance is $M E I_0$. The arrival calculation agrees with the phase
calculation.

For the [turn at right angles](moving_pull.md#now-let-the-source-turn), view the
turn from above. At arrival $N=\boldsymbol e_z$ and $R=r/\sqrt c$. The incoming
sum of $e v_x^2$ is $(5/4)(3/5)^2+(39/20)(5/13)^2=48/65$ in units of the first
body's strength. The outgoing sum is zero. For light along $x$ the change of the
summed $\alpha$ in these units is $-96/(65r)$. The summed $C$ changes by twice
this along $x$. Combine the front and $C$ terms to get the table. Light along
$y$ exchanges the sums. For a probe at rest both changes vanish by the energy
and momentum balances.

### Finish in finitely many decisions

We propose the following precision Rule for these three answers. As in the
[stationary example](../present/finite_pull.md#what-decisions-did-the-observer-make),
use one more signal gap as a comparison. Take the inverse-square pull at age
$d+1$ and divide by $d+1$ once more. This gives an **absolute** tolerance
$1/(d+1)^3$ per unit strength. There is no fitted error parameter. Choosing this
accuracy and this rounding procedure is additional to the axioms.

1. Use length comparisons to settle which fronts count, including ties. Try
   $n=1,2,4,8,\ldots$ binary places. Bracket the six lengths and both crossings
   by bisection, comparing with multiples of $2^{-n}$. The four distances
   between the two tracks are at most $d+3$ since the first front has reached
   $Z$. A comparison at a rational fraction of the trip is a
   [comparison of lists](../../rules/the_last_two.md#ask-about-the-two-readings-we-have).
2. Round each interval calculation outward on the same grid. Bracket square
   roots by squaring integers. Keep through term $k=n$ in $F$ and its
   derivative. The positive remainders are bounded above by
   $z^{n+1}/[(2n+3)(1-z)]$ and $z^n/[2(1-z)]$. Try more places if any
   denominator could be zero.
3. Both vectors have the form $a_* X+b_* u$. For each accept when the widths of
   the two coefficient intervals satisfy

$$
(d+1)\,\mathrm{width}(a_*)+\mathrm{width}(b_*)\le\frac1{(d+1)^3}.
$$

Require half the width for each of $E I_0$ and $\alpha(0)$ to be at most the
same tolerance. Use the midpoints at the first stage that passes all the tests.
Since $|X|\le2(d+1)$ and $|u|\le2$, the vector errors meet the bound. This is an
absolute error even at a cancellation. There is no guarantee about the
difference between readings on nearly identical trips.

For a fixed allowed trip the denominators are positive. Eventually the upper
bound on $z$ stays below some fixed number less than one. In forming the
successive powers, multiplication by that number contracts the previous width.
The other contributions to a power's width are bounded by a constant times the
width of $z$ plus the mesh size. The finitely many operations leading to $z$
give width $O(2^{-n})$ here. Even summing $n$ terms with factors up to $n$ gives
vanishing rounding error. Both series tails vanish too. Every trial finishes,
although there's no fixed upper limit on how many questions we may need.

Given rational strengths in signal gaps, each resulting position is a rational
sum of existing positions with coefficients adding to one. Keep the present pair
$P,P+\boldsymbol w$ while
[writing](../../rules/the_last_two.md#where-do-x-and-y-come-from)
$P',P'+\boldsymbol w'$ into a second pair of slots. Swap their roles on the next
mark. We can also keep the first-order corrections separately from the original
motion, as in the
[radio calculation](../checks/moving_pull.md#how-much-can-rounding-change-a-ray).

This is a finite response to given records in a weak field. We haven't proved
that feeding the corrected step back into the next trial will keep light on its
limiting speed, or that a mutually gravitating system will conserve momentum. In
particular the
[instantaneous paired Rule](../present/finite_pull.md#write-the-next-positions)
had a cancellation between two bodies that we can't assume here.

### Repeat the calculation for a light ray

There is one way to go a long way with the weak Rule. Keep the trial ray **and**
the corrections to its position and step. For a unit direction $\boldsymbol w$
the trial repeats $\boldsymbol w$. The corrections start at $\delta X_0=0$ and
$\delta v_0=-\boldsymbol w\sum M\alpha(0)$, taking no initial transverse
correction. On every mark use the trial ray to choose the records and work out
the next contributions,

$$
\begin{aligned}
\delta X_{j+1}&=\delta X_j+\delta v_j+\sum M\boldsymbol L_j,\\
\delta v_{j+1}&=\delta v_j+\sum M\boldsymbol K_j .
\end{aligned}
$$

The two physical readings in this proposal are the trial position plus
$\delta X$ and the trial motion plus $\delta v$. The sums can still be kept as
signed lists. A corrected step that looks longer than one gap in these labels is
never put into the length test for an undisturbed ray.

From the two longitudinal identities, at each mark the velocity correction along
the ray is minus the sum of $M\alpha$ there. After any number of steps the total
distance lost along the ray equals the accumulated phase delay divided by the
phase rate, in the smooth first-order calculation.

What about rounding? Let $e_*$ bound the initial velocity error, and $e_j$ bound
each new error on step $j$. After $N$ steps velocity error is at most
$e_*+\sum e_j$. Position error is at most $N$ times that, since each change of
step is carried through every subsequent displacement. Directly adding the phase
delays costs only $\sum e_j$ in distance units. See the
[finite-flight proof](../../checks/Receive.lean) and
[twelve examples](../checks/track.md#carry-a-light-step-through-a-whole-flight).

This gives a check on a long flight like
[the path past Jupiter](../checks/moving_pull.md#could-the-finite-rule-make-a-visible-difference).
It controls rounding on the given trial. The approximation to the physical path
can still fail, for example if a small deflection makes the ray hit a second
body.

[Run the examples](../checks/track.md#move-the-receiver) ·
[Algebra and error bounds](../../checks/Receive.lean)

[What survives at a join?](../field/empty_at_every_mark.md) ·
[Check the coefficients](../checks/track.md)

## Light as a source

We let light be the receiver. Now let it be the source. The moving body's rest
strength $M$ vanishes as its speed reaches one. Hold its strength in this
drawing $M/\sqrt c=\chi e$ fixed, where $e$ is its energy in phase units. Here
$c=1-|\boldsymbol v|^2$ as above. We propose to continue the response to $c=0$.
This is an assumption about light.

Replace the source distance $R$ by

$$
H=\sqrt c\,R=\sqrt{(p+qy)^2-c\,a(y)} .
$$

Per unit of $\chi e$, the two field readings inside the layer are $(2q^2-cs)/H$
and $4qu/H$. At unit speed $H=p+qy$ on the reached interval. Use the same six
distances, crossing tests, $u=\boldsymbol w-\boldsymbol v$ and
$q=1-\boldsymbol v\cdot\boldsymbol w$. Require $H>0$ on that closed interval. We
leave a direct encounter with the source ray open.

### Two ends suffice for the change of step

Inside the layer, $(\nabla+\boldsymbol w\partial_t)H=u$. This gives a useful
cancellation. With $B(y)=2qu/H(y)$,

$$
(\nabla+\boldsymbol w\partial_t)\frac{2q^2}{H}
=\frac{-2q^2u}{H^2}=\frac{dB}{dy},\qquad C=2B .
$$

Evaluate the following vector at each end $j=0,1$ of the overlap. Use the first
line when a front crosses and the second when the receiving step simply cuts the
interval. Write $H_j=H(y_j)$.

$$
D_j=(-1)^j
\begin{cases}
\displaystyle\frac{2q^2}{H_j}
\frac{(d-j)u-X}{T-jq+sy_j}-B(y_j) & \text{at a front},\\[6pt]
B(y_j) & \text{at a cut}.
\end{cases}
$$

The front term comes from changing the crossing position as
[before](#from-the-phase-to-the-two-changes). The derivative of $B$ gives
$B(y_1)-B(y_0)$. At a cut the endpoint contribution from $C$ reverses the sign.
Weighting by the remaining travel gives a further
$-\int B\,dy=-2u\log(H_1/H_0)$. Thus per unit of $\chi e$,

$$
\boxed{\begin{aligned}
\boldsymbol K&=D_0+D_1,\\
\boldsymbol L&=(1-y_0)D_0+(1-y_1)D_1-2u\log(H_1/H_0),\\
\text{delay}&=2q\log(H_1/H_0).
\end{aligned}}
$$

Add successive pieces of a straight ray. At any shared end the two front terms
cancel, including their remaining-distance weights. The logarithms add. The
ordinary cut terms carry the current reading from one receiver step to the next.
If the receiver is also light and the two rays travel in the same direction,
$q=0$ and all three changes vanish.

The [finite calculation](../../checks/receiver.py) uses
$H_1/H_0=1+q(y_1-y_0)/H_0$. Take square roots until the upper bound for this
ratio is at most two. For the reduced ratio $b$, put $z=(b-1)/(b+1)$ and use
$2zF(z^2)$ from [the triangle](#use-the-same-triangle). Double the log once for
each root. Since $0\le z\le1/3$, the series tails shrink even for an original
ratio in the billions. At sufficiently fine precision all positive denominators
are separated from zero. Use the
[same error tests](#finish-in-finitely-many-decisions) per unit of $\chi e$. The
exact formulas describe the target. Separate roundings of adjacent steps can
still leave a small residual.

### Compare with the star left behind

Put the emission at the origin. Look at one outgoing ray of direction $n$ and
strength $p_i$. At position $x$ and date $t$ behind the front its contribution
to the squared reading in signature $(-,+,+,+)$ is

$$
\frac{4p_i}{H}(dt-n\cdot dx)^2,\qquad H=t-n\cdot x.
$$

This assumes the ray continues far enough for the comparison. At any finite date
we only need the part whose effects have arrived. Inside the front we can remove
all such terms from the drawing. Use the labels

$$
t'=t-2\sum_i p_i\log(H_i/H_*),\qquad
x'=x-2\sum_i p_i n_i\log(H_i/H_*).
$$

Expand $-dt'^2+|dx'|^2$ to first order. The cross terms give exactly the
displayed contributions since $dH_i=dt-n_i\cdot dx$. Only the remnant's ordinary
field remains to add in these labels. For a balanced flash $\sum_i p_i n_i=0$
the center stays at the origin. The common log reference $H_*$ drops out of the
differences. The date label here is a way of comparing the readings. All the
same marks exist. The substitution works **inside** the front. It cannot remove
the crossing.

Take a body at rest as the news reaches it at $x=rN$. The starting front
contributes $-2p_i N/H_i$ and the switch of $C$ contributes $4p_i n_i/H_i$. Use
$x'$ to compare the new step with the remnant. This subtracts $2p_i n_i/H_i$.
The change of date label multiplies an already first-order speed and can be
dropped at this order. The total for the ray becomes $2p_i(n_i-N)/H_i$. After
the crossing the same subtraction cancels the interior change of velocity coming
from that ray. For a stationary source of strength $P$ that disappears, reverse
the starting front to get $PN/r$.

This gives the
[inward change](moving_pull.md#why-the-radial-answer-stays-the-same). Use it
only where the total response is weak, including the terms with small $H_i$ for
a near miss. The [checks](../checks/track.md#light-as-a-source) compare both the
new step and the distance traveled over several marks.

## Both bodies move

[The unequal pushes](moving_pull.md#what-if-both-bodies-are-falling) ·
[Finite calculation](#use-only-finite-comparisons) ·
[Checks](../checks/track.md#both-bodies-move)

Imagine two moving Collections. Do the preceding calculation twice, with each
one as the receiver. Keep the original straight lines when calculating the first
correction. Suppose they miss one another, each line covers all the arrivals we
need and the velocities are below signal speed.

We keep terms linear in the strength. The argument works for a fixed interval on
which the corrections are small. It doesn't justify taking a straight line as
the starting trial for a whole bound orbit. We neglect spin and internal
structure.

### The two phase rates

Write $x_i$ for position and $v_i$ for motion per tick. From here on, the
subscript tells us which body we mean, whatever its role. Set

$$
\begin{aligned}
X&=x_1-x_2,\quad r=|X|,\quad n=X/r,\quad u=v_1-v_2,\\
s_i&=1-|v_i|^2,\quad q=1-v_1\cdot v_2,\quad
\delta=q^2-s_1s_2,\\
r_i^2&=s_i r^2+(v_i\cdot X)^2,\quad f_i=1/r_i .
\end{aligned}
$$

In the drawing of source $i$ the distance used [above](#move-the-receiver) is
$R_i=r_i/\sqrt{s_i}$. Use rest phase rates $b_i$, free energies
$e_i=b_i/\sqrt{s_i}$ and free momenta $p_i=e_i v_i$. Assume
[strengths](../strength/source_strength.md) $M_i=\chi b_i$. For body one the
extra phase per tick is $e_1 M_2(2q^2/s_2-s_1)/R_2$. Thus both receivers use the
**same numerator**,

$$
C=\chi b_1 b_2\frac{2q^2-s_1s_2}{\sqrt{s_1s_2}},\qquad
A_1=C f_2,\qquad A_2=C f_1 .
$$

This is where assigning unequal pull per unit rest energy would cause trouble.
The two distances can still differ.

Let $\nabla$ vary $X$ and use $\partial_i$ for the derivative with respect to
$v_i$ at fixed positions. Put $D_i=\partial_i A_i$. We can write the receiver
equations as

$$
\dot p_1=\nabla A_1-\dot D_1,\qquad
\dot p_2=-\nabla A_2-\dot D_2.
$$

For example multiply the acceleration of body one by
$e_1(I+v_1v_1^{\mathsf T}/s_1)$. Use
$\dot f_2=-(s_2 v_1\cdot X-q v_2\cdot X)/r_2^3$ and

$$
\partial_1 C=C v_1/s_1+
\chi e_1 e_2(2s_2 v_1-4qv_2).
$$

[The coefficients](../../checks/Balance.lean) agree. In every term already
containing $\chi$, a dot means the change along the **free** lines. For instance
$\dot D_i=(u\cdot\nabla)D_i$.

For the [sideways pass](moving_pull.md#what-if-both-bodies-are-falling),
$s_1=1$, $s_2=16/25$, $q=1$, and $C/(\chi b_1b_2)=17/10$. Both $\dot D_i$ vanish
at closest approach. The radial gradients have magnitudes $C/(r r_2)$ and
$C/(r r_1)$ with $r_2=4r/5$ and $r_1=r$.

### What belongs to the pair?

We have to account for $\nabla(A_1-A_2)$. To do it, take the sideways part of
each velocity. Write

$$
l_i=n\cdot v_i,\qquad a_i=v_i-l_i n,\qquad
h_i=\sqrt{1-|a_i|^2}=r_i/r .
$$

Try the following vector,

$$
d=1-a_1\cdot a_2+h_1h_2,\qquad
B=-\frac{a_1 f_1+a_2 f_2}{d}.
$$

The denominator is positive. This works even for equal velocities or a head-on
approach before contact. To see where it comes from, ask for a vector whose
projection on $u$ gives $f_2-f_1$. Take the dot product of $u$ with
$a_1 f_1+a_2 f_2$. Replacing $|a_i|^2$ by $1-h_i^2$ gives exactly $d(f_1-f_2)$.
That fixes the divisor for this choice of numerator.

One more property is essential. **The matrix of derivatives of $B$ is
symmetric.** Write $Y=a_1 f_1+a_2 f_2$. Since $\nabla l_i=a_i/r$ we have

$$
Y=\sum_i \frac{\nabla l_i}{\sqrt{s_i+l_i^2}},\qquad
\nabla d=(l_1 h_2+l_2 h_1)Y.
$$

Each summand in $Y$ is a gradient of a function of $l_i$. Dividing by $d$ keeps
the derivative matrix symmetric because $\nabla d$ is parallel to $Y$.
Consequently

$$
\dot B=(u\cdot\nabla)B=\nabla(u\cdot B)=\nabla(f_2-f_1).
$$

Now put half of the common correction on each side,

$$
S_i=D_i-\tfrac12 C B,\qquad H=\tfrac12(A_1+A_2).
$$

Then $\dot p_1+\dot S_1=\nabla H$ and $\dot p_2+\dot S_2=-\nabla H$. The total
quantities to keep are

$$
\boxed{\begin{aligned}
P&=p_1+p_2+S_1+S_2,\\
E&=e_1+e_2+v_1\cdot S_1+v_2\cdot S_2-H .
\end{aligned}}
$$

For energy use $\dot e_i=v_i\cdot\dot p_i$ and $\dot H=u\cdot\nabla H$. The
equal split makes exchanging the labels easy. The sum is what matters. This
gives one assignment of energy and momentum to the pair, without specifying a
place in space where each part resides.

The calculation extends to several bodies at this order. Count the free
quantities once per body and the extra terms once per unordered pair. All uses
of another pair's corrections in $S_i$ or $H$ would be of higher order.

### The exchange over a finite trip

Let $Y=X+t u$ after $t$ ticks. Put $W_i=s_i I+v_i v_i^{\mathsf T}$, so
$u^{\mathsf T}W_i u=\delta$. Use the
[triangle calculation](#use-the-same-triangle) on the two lines with no ends
inside the arriving record. The two endpoint gradients add. No infinite series
remains in this part,

$$
T_i=C\int_0^t\nabla f_i(X+y u)\,dy
=-\frac{2t C}{[r_i(X)+r_i(Y)]^2-t^2\delta}
\left[\frac{W_i X}{r_i(X)}+\frac{W_i Y}{r_i(Y)}\right].
$$

The denominator is strictly positive because the transformed segment misses the
origin. Make one transfer $T=(T_1+T_2)/2$,

$$
\boxed{\Delta p_1=T-\Delta S_1,\qquad
\Delta p_2=-T-\Delta S_2.}
$$

The velocity and position corrections $M_j\boldsymbol K_i$ and
$M_j\boldsymbol L_i$ can be obtained independently from the same triangle. Use
overlap $[0,t]$ and weights $t-y$. The $C(0)$ term in the earlier displacement
formula has multiplier $t$ here. The earlier $C(y)$ was a vector for one
receiver.

For an entire flyby with $X$ perpendicular to both velocities at closest
approach and $\delta>0$, the $S_i$ vanish far away. Take the ends at $X\pm t u$
and let $t$ grow. Either transfer gives

$$
\Delta p_1=-\frac{2C}{\sqrt\delta}\frac{X}{|X|^2}.
$$

This recovers the
[known scattering result](../verification.md#balance-of-two-moving-bodies). For
a very light, very fast receiver with fixed energy passing a stationary source
the limiting transverse change divided by that energy has magnitude $4M_2/r$.
These are limiting checks. The finite Rule uses finite endpoints.

### Turning and the center of energy

We can check the position correction too. The moment of the two momenta about an
origin should stay constant and the first moment of the energy should change at
rate $P$. Both tests require an extra term.

It helps to name a scalar $J$ with $\nabla J=CB$. Set

$$
\lambda=\frac q{\sqrt{s_1s_2}},\quad
\theta=\sum_i\mathrm{arsinh}(l_i/\sqrt{s_i}),\quad
z_*=\tanh(\theta/2)
=\frac{l_1\sqrt{s_2}+l_2\sqrt{s_1}}{h_1\sqrt{s_2}+h_2\sqrt{s_1}}.
$$

We have $\nabla\theta=Y$ from the sideways calculation and
$d=\sqrt{s_1s_2}(\lambda+\cosh\theta)$. Hence we want $J_\theta=-C/d$ at fixed
$\lambda$. Choose zero at $\theta=0$. Using the
[earlier series](#use-the-same-triangle) $F$ gives

$$
J=-2\chi b_1b_2\frac{2\lambda^2-1}{\lambda+1}
z_* F\left(\frac{\lambda-1}{\lambda+1}z_*^2\right).
$$

This can be checked by differentiation using $F+2zF'=1/(1-z)$. Both
$\nabla J=CB$ and $\dot J=A_1-A_2$ follow. Define $Q_1=\partial_1J/2$,
$Q_2=-\partial_2J/2$. When differentiating $\dot J$ we must differentiate $u$ as
well. The result is

$$
S_i=\partial_i H+\dot Q_i .
$$

Use the following total angular momentum $L$ and first moment $G_*$,

$$
\begin{aligned}
L&=\sum_i[x_i\times(p_i+S_i)-v_i\times Q_i],\\
G_*&=\sum_i\left[x_i(e_i+v_i\cdot S_i-A_i/2)+
(I-v_i v_i^{\mathsf T})Q_i\right].
\end{aligned}
$$

Rotating the whole drawing leaves $H$ unchanged. Thus
$X\times\nabla H+\sum_i v_i\times\partial_i H=0$. This gives $\dot L=0$.

For the second check let $U_i=I-v_i v_i^{\mathsf T}$. Direct differentiation
gives $\sum_i U_i\partial_i C=-(v_1+v_2)C$ and
$U_i\partial_i f_i=v_i f_i+X(v_i\cdot\nabla f_i)$. Hence

$$
\sum_i U_i\partial_i H=
\frac{-(v_1 A_1+v_2 A_2)+
X(v_2\cdot\nabla A_1+v_1\cdot\nabla A_2)}2 .
$$

Differentiate $G_*$. The two coefficients multiplying $x_i$ have opposite
derivatives, the first being
$v_1\cdot\nabla H-\dot A_1/2=(v_2\cdot\nabla A_1+v_1\cdot\nabla A_2)/2$. The
displayed identity cancels the remaining terms in $\dot G_*-P$. So $G_*-tP$
stays constant.

**Even very far apart**, a small pair momentum multiplied by a large distance or
duration can still matter. For example use $b_2/b_1=9/5$ with incoming
velocities $3/5$ and $-5/13$ along the same axis at nonzero impact parameter.
Their free momenta cancel. At the two ends of the encounter the pair contributes
about $+0.342846$ and $-0.342846$ along that axis to $G_*-tP$, in units of
$\chi b_1 b_2$. The
[published result for the bodies](../checks/track.md#compare-the-published-calculations)
has the opposite signs.

### Use only finite comparisons

For a finite example, suppose the setup mark, initial separation $X$ and both
trial motions are readable from
[existing Collections](../../rules/the_last_two.md). Use lines whose earlier
pieces already cover every arrival in the calculation. No later intervention is
allowed on those pieces. Use rational strengths. To write the momentum changes
in the same manner we also need a rational pair weight $\chi b_1 b_2$, or can
work per unit weight.

At the new mark count $t$ ticks since setup. At every integer $0\le j\le t$
check $|X+j u|>2$ gaps. This is a convenient sufficient test for avoiding
contact and keeping the source records in the past. It limits this example. If
it fails the procedure gives no prediction.

1. Ask about the lengths of $X,v_1,v_2,u,X+v_1,X-v_2$. These determine all the
   scalar products. Find the least whole number $m$ bounding $|X|$ by doubling
   and bisection. Use the
   [list comparisons](../../rules/the_last_two.md#ask-about-the-two-readings-we-have)
   on multiples of a ruler gap to bracket all six lengths.
2. Use the same outward rounding, square roots, series tails and doubling of
   binary places as [for one receiver](#finish-in-finitely-many-decisions).
   Compute the coefficients of the vectors on $X,v_1,v_2$. For a vector with
   interval widths $a,b,c$, its midpoint error is at most $(ma+b+c)/2$.
3. Per unit pair weight require errors at most $\eta_t=1/(1+m+t)^3$ for
   $T,S_i,Q_i,A_i$. Require error at most $s_i^{3/2}\eta_t$ in $\boldsymbol K_i$
   and $\sqrt{s_i}\eta_t$ in $\boldsymbol L_i$ per unit companion strength.
   Accept the midpoints together at the first successful stage. These are
   choices for the finite proposal.

All divisors are positive and the two series arguments are less than one. In
particular $\lambda\ge1$ and $|z_*|<1$. The
[convergence argument](#finish-in-finitely-many-decisions) applies to each of
the finitely many outputs. The vector answers are rational sums of existing
differences.

Write the position at mark $t$ as $x_i(0)+t v_i+M_j\boldsymbol L_i(t)$ and the
motion ready to repeat as $v_i+M_j\boldsymbol K_i(t)$. We can reevaluate from
the setup at every mark. This requires keeping those **physical records**. It
doesn't give the Observer a memory. It avoids adding the rounding errors of all
previous marks.

There are two senses in which the calculation balances.

- **Exact for the momentum records.** Use the difference of the two rounded
  transfers at the marks of interest in the boxed exchange, with the same
  rounded shares at a common mark. The signed lists for the changes of
  $p_1,p_2,S_1,S_2$ add to zero. Splitting the trip anywhere gives exactly the
  same result.
- **Bounded error for the motion.** We can also read the momentum from
  $\boldsymbol K_i$ independently. The largest multiplier from the velocity
  correction to momentum in the indicated units is $s_i^{-3/2}$. Thus this
  reading is within $\eta_t$ of the smooth momentum change. It needn't agree
  exactly with the rounded exchange. The total momentum and energy, formed from
  the motion and the rounded pair terms, have errors at most $4\eta_t$ and
  $5\eta_t$ per unit pair weight at one mark. For the difference between marks
  add the two bounds. These statements concern the first-order terms only.

[The finite procedure](../../checks/balance.py) and
[its tests](../checks/track.md#both-bodies-move) also check turning and the
center of energy. Matching smooth first-order results is a test of consistency.
We haven't determined $\chi$, supplied the response to a new turn in both
sources, or followed the energy of outgoing radiation.
