# Which way does the orbit turn?

> **[Traditional physics and experiments](../README.md)** · The two-projection
> Rule is tested using orbital dynamics and the measured direction of apsidal
> advance.

[Gravity](../../../README.md) ·
[Early Rules of attraction](../../topics/early_rules.md) ·
[What failed](../overview.md#what-we-stopped-pursuing)

_Research notes, December 20, 2026. This tests the two-projection Rule. The new
present is one more mark on the ruler. No physical duration or length is
assigned to a mark._

Draw a line from one body to the other at their closest approach. Follow the
pair until the next closest approach. Has the line turned more or less than one
full turn? We can ask this question without knowing either mass, the duration of
a tick, or the length of a ruler gap.

**Result.** For an isolated, mildly eccentric pair with well-resolved motion,
the Rule makes the line fall short of a full turn. The usual orbital
interpretation of the Double Pulsar timing data requires a little more than one
turn. The detailed test below gives sufficient conditions, including a
definition of a turning point when only discrete readings are available.

## 1. What the two projections put into the equation

Measure lengths in gaps on the time ruler. Hold the subject at $(T,A)$ while
comparing $(P,B)$ and $(T,B)$. Here $P$ and $T$ are successive time marks. Both
comparisons use the same present spatial positions of $A$ and $B$. Write $r=AB$
in these units. Project one directed ruler gap along $A$ to $B$ onto each
comparison line and back to the spatial direction. The retained components are

$$
\frac{r^2}{1+r^2} \quad\text{and}\quad 1.
$$

Take the later component minus the earlier one. This proposes an inward change
of step $1/(1+r^2)$. Holding $(P,A)$ fixed instead reverses the sign. The
previous construction that projects a time step onto the diagonal and back gives
the same magnitude. The choice of directed unit, reference, order of subtraction
and addition to the step is a physical hypothesis. The axioms allow other
choices.

For a single point source, or for compact groups in the point approximation, the
magnitude in any common measuring units has the form $a(R)=K/(R^2+h^2)$. Here
$h$ is one ruler gap in the chosen units and $K$ collects the source count and
conversion of units. We need no value for either. All distances refer to center
separations. The source must be the same and its contribution isolated.

- At distances $R,5R,7R$, the reciprocal of the middle pull is the mean of the
  outer reciprocals. This follows from $2(25)=1+49$. An inverse-square law
  passes the same test.
- At $R$ and $2R$, the prediction is strictly $4a(2R)>a(R)>a(2R)$. For an exact
  inverse square the first comparison is a tie. The difference can be
  arbitrarily small.
- At $R,2R,4R$, let $p=a(R)/a(2R)$ and $q=a(2R)/a(4R)$. Then $1<p<q<4$ and
  $q=5-4/p$. Thus the two ratios cannot be chosen independently. Unremoved
  additive backgrounds spoil this test. The
  [four-distance test](../../rules/four_distances.md) cancels a fixed
  background.

These statements concern the shape of the law. Calling the ruler gap one does
not explain how to identify that gap experimentally. We have made no use of the
earlier calibration of the 2014 apparatus.

## 2. From two steps to the next one

Write $x_i$ for the vector separating the two bodies at tick $i$, $r_i=|x_i|$,
and $f(r)$ for the inward change of their relative step. The projection Rule
gives

$$
x_{i+1}+x_{i-1}=b_i x_i,\qquad
b_i=2-F_i,\qquad F_i=\frac{f(r_i)}{r_i},\qquad
f(r)=\frac{N}{1+r^2}.
$$

For two individual Entities $N=2$. For two compact groups the leading
approximation uses their **total** count. Each center responds to the count in
the other group, and subtracting their motions adds those counts. No conversion
to kilograms is needed.

The oriented area $x_i\times x_{i+1}$ is constant, directly by taking the cross
product of the recurrence with $x_i$. All vectors stay in the plane of two
independent initial vectors. Choose the orientation with positive area. Equal
areas per tick are an exact consequence, including on noncircular orbits.

### A short calculation for very small radial oscillations

On a circle, let $\theta$ be the angle turned per tick, $c=\cos\theta$, and let
$p=-r f'(r)/f(r)$. The recurrence gives $2(1-c)=f(r)/r$. If we slightly disturb
the radius at fixed area, the linear radial oscillation has angle per tick
$\psi$ given by

$$
\cos\psi=c-(1-c)(1+c-pc).
$$

To check this, call the angular increment $\theta_i$ and write the conserved
area as $L=r_i r_{i+1}\sin\theta_i$. The radial component of the next vector is
$r_{i+1}\cos\theta_i=\sqrt{r_{i+1}^2-L^2/r_i^2}$ on the acute branch. For
perturbations $u_i$ of the radius its first variation is
$[u_{i+1}+(1-c^2)u_i]/c$. Add the analogous previous term and equate the result
to $(2-f'(r))u_i$. This gives the formula above.

Here $p=2r^2/(1+r^2)<2$. For $0<c<1$, $1+c-pc\ge 1-c>0$, and
$1+\cos\psi=c[1+c+p(1-c)]>0$. Thus $\psi>\theta$. The radius completes a cycle
before the direction completes a turn. The angular drift per radial cycle in
this limit is

$$
2\pi(\theta/\psi-1)<0.
$$

A positive drift at this order would require $p>1+1/c>2$ for a position-only
central rule of this form. This conclusion is about the slope. A positive
multiplier cannot put the slope on the other side of the threshold.

### A check at finite eccentricity in the smooth limit

In the smooth approximation let $u=1/r$ and take derivatives with respect to
orbital angle. Conservation of areal rate $L$ gives $\dot r=-L u'$ and the
radial equation gives

$$
u''+u=\frac{N}{L^2(1+u^2)}.
$$

Thus $w=u'$ satisfies $w''+[1+2Nu/(L^2(1+u^2)^2)]w=0$. Successive zeros of $w$
must be less than $\pi$ apart. For example, if $w>0$ after a zero at angle zero
and through angle $\pi$, then $w'\sin\phi-w\cos\phi$ would decrease strictly
from zero on that interval and finish at $w(\pi)\ge0$, an impossibility. The
same proof works with the sign of $w$ reversed. This argument works for any
eccentricity with two turning points in the smooth approximation. The next
section works with the original discrete Rule.

## 3. A bound at finite eccentricity and finite tick size

**Claim.** Suppose the largest separation is at most $5/4$ times the smallest
and each step turns by at most $30^\circ$. Exclude a circular orbit, a collision
and zero area. Between a minimum and the following maximum, or a maximum and the
following minimum, the angle defined below is strictly less than half a turn.
Thus each minimum-to-minimum cycle covers less than a full turn. These bounds
are sufficient conditions for the proof. They are not parameters of the
interaction.

**Where is the turn?** Let $s_i=r_i^2$, $d_i=s_{i+1}-s_i$, and
$m_i=x_i+x_{i+1}$. The direction of $m_i$ is the direction of the midpoint of
the two readings. Linearly interpolate the numbers $d_i$ and the vectors $m_i$
on the same index grid. At a zero of the interpolated $d$, read the direction of
the interpolated $m$. These interpolations locate a change of sign between data
samples. They supply no additional motion between ticks. The angle of $m$
increases because $m_{i-1}\times m_i=(2+b_i)L>0$ and it lies between the
relevant adjacent directions. Using just the direction at the nearest sampled
radial extremum changes the accumulated angle over any number of cycles by at
most two single-step angles, since only the endpoint errors remain.

**Proof.** Put $u=\min F_i$, $v=\max F_i$ over the readings needed. Taking
radial components gives $b_i\ge 2(4/5)\cos(30^\circ)>4/3$, so $v<2/3$. For the
proposed $f$, $0<u\le v$ and $v/u\le (5/4)^3<2$. We use these bounds and that
$r^2 f(r)$ is nondecreasing.

**The same proof covers the
[inverse-square Rule](../../rules/original_ruler.md#the-proposed-rule).** With
the original ruler as the clock gap, its discrete update uses $f(r)=N/r^2$. Thus
$r^2 f(r)=N$ is constant and $F(r)=N/r^3$ gives exactly the same ratio bound.
The strict inequality at the end of the proof comes from the finite steps. In
the continuous inverse-square limit the ellipse closes.

Let $U_i=x_i\cdot x_{i+1}$ and $g(s)=2s-\sqrt{s}f(\sqrt{s})$. Taking a dot
product and a difference of squared lengths gives

$$
U_i+U_{i-1}=g(s_i),\qquad
U_i-U_{i-1}=\frac{d_i+d_{i-1}}{b_i}.
$$

Subtract the first identity at consecutive indices and use the second. Let $g_i$
be the divided difference of $g$ between $s_i$ and $s_{i+1}$ (or its derivative
if equal). We get

$$
\frac{d_{i+1}+d_i}{b_{i+1}}+
\frac{d_i+d_{i-1}}{b_i}=g_i d_i.
$$

For any fixed scalar component $y_i$ of $m_i$, summing the expressions for $x_i$
and $x_{i+1}$ obtained from $m_{i-1}+m_i=(2+b_i)x_i$ gives

$$
\frac{y_{i+1}+y_i}{2+b_{i+1}}+
\frac{y_i+y_{i-1}}{2+b_i}=y_i.
$$

We compare the zero spacings of these two equations. Write either as
$(z_{i+1}+z_i)/c_{i+1}+(z_i+z_{i-1})/c_i=\ell_i z_i$. On interval $(i-1,i)$ put
$p_z=1/c_i$, and at node $i$ put $W_{z,i}=2/c_i+2/c_{i+1}-\ell_i$. For the
linear interpolant, the jump in $p_z z'$ at node $i$ is $-W_{z,i}z_i$.

First bound the divided difference. If $a\le b$ are adjacent radii, write
$\mu(r)=r^2 f(r)$ and $F(r)=\mu(r)/r^3$. Monotonicity gives

$$
g_i\le 2+\frac{\mu(a)}{ab(a+b)}
\le 2+\frac{F(a)+F(b)}4.
$$

For the second inequality use
$(a^3+b^3)(a+b)-4a^2 b^2=(b-a)^2(a^2+3ab+b^2)\ge0$. The equal-radius case
follows by continuity.

Put $C=(4-v)/(2-v)$. We have $p_d\le C p_y$ on each interval. At each node sum
over $F=F_i,F_{i+1}$ to obtain

$$
W_{d,i}\ge\sum \frac{F(2+F)}{4(2-F)},\qquad
W_{y,i}=\sum \frac{F}{2(4-F)}.
$$

The ratio of corresponding terms is $(2+F)(4-F)/[2(2-F)]>2+3F/2$. Meanwhile
$C=2+v/(2-v)<2+3v/4\le 2+3u/2$. Consequently $W_{d,i}>C W_{y,i}$.

On an interval between two zeros of $d$ with no intervening zero, take a
continuous piecewise linear test function $w$ vanishing at the ends. Define

$$
Q_z(w)=\int p_z(w')^2\,dt-\sum_i W_{z,i}w(i)^2
$$

with the sum over interior integer nodes. Integration by parts on each segment
and the jump formula give

$$
Q_d(w)=\int p_d d^2((w/d)')^2\,dt\ge0.
$$

Indeed the cross term that is removed is the derivative of $p_d d'w^2/d$ on each
straight segment. The endpoint terms vanish because $w$ and $d$ are linear and
vanish there. There cannot be consecutive zero samples of $d$ except on a
circle, by its recurrence.

If $m$ turned at least half a turn, a scalar component $y$ could be chosen to
vanish at the first end and again by the second end. Use that component up to
its next zero and extend it by zero thereafter to get $w$. Then $Q_y(w)=0$ by
the jump formula. The nonzero part includes at least one nonzero integer sample,
since a single straight segment cannot have two distinct isolated zeros. The
coefficient bounds give $0\le Q_d(w)<C Q_y(w)=0$, a contradiction. This proves
the claim.

## 4. Does treating a Collection as a point cause the sign?

There is an extension to fixed spherical distributions in three spatial
dimensions. It uses a continuous average for the bodies, with no assumption of
uniform radial density. It does not apply to arbitrary deforming Collections.
For one source the vector field at offset $x$ is

$$
V(x)=-\frac{x}{r(1+r^2)},\quad
-\nabla\cdot V=K(r)=\frac{2}{r(1+r^2)^2}.
$$

The divergence is locally integrable. The flux through a shrinking sphere goes
to zero, so no point term at the origin is missing. The relative center response
of two fixed spherical bodies is a positive constant times the average of $V$
over their pair offsets. The offset distribution is spherical and is supported
within $a$, the sum of the two body radii. Thus the averaged field is central.
Inward flux through a sphere of radius $r$ divided by $4\pi$ is
$\mu(r)=r^2 f(r)$. It increases with $r$ by the divergence theorem, since the
average of $K$ is positive.

To check the other bound used in the proof, normalize the offset distribution to
total weight one. For $r\ge 8a$ each ball contributing to the flux integral
contains a ball of radius $r-a$ about its source. Also, surface distances are at
least $r-a$, where $K$ is decreasing. Hence

$$
\mu(r)\ge\frac{(r-a)^2}{1+(r-a)^2},\qquad
\mu'(r)\le r^2 K(r-a).
$$

It follows that $r\mu'/\mu\le 2(8/7)^3<3$. So $F=\mu/r^3$ decreases, and
$v/u\le(r_{\max}/r_{\min})^3$ as before. Multiplying the whole response by any
positive count leaves these bounds unchanged. Thus fixed spherical extent alone
cannot reverse the sign in this regime.

## 5. Comparison with the Double Pulsar

[Kramer et al. (2021), Table IV](https://arxiv.org/pdf/2112.06795#page=20)
report a fitted periastron advance of $16.899323(13)$ degrees per year and an
orbital period of $0.1022515592973(10)$ days. Their
[orbital parametrization](https://arxiv.org/pdf/2112.06795#page=14) defines a
dimensionless excess angle per cycle. Using a Julian year gives

$$
\frac{16.899323\times 0.1022515592973}{365.25}
=+0.0047309572^\circ
\quad\text{per radial cycle}.
$$

This is about **17.03 arcseconds forward**. The measured timing eccentricity is
$0.087777023(61)$. The corresponding leading Keplerian radius ratio would be
about $1.192$, inside the bound. Their timing eccentricity and radial
eccentricity are distinct. The timing fit gives a target a theory must explain.
The observers have no direct measurements of ruler ticks or of the separation at
each tick.

The comparison presumes the usual orbital interpretation, an effectively
isolated pair with fixed central interactions, a resolved orbit and the stated
range of radii. We have not derived pulse propagation, fitted the arrival times,
or excluded torques, changing internal structure or further Rules. Under those
conditions the proposed interaction alone gives the wrong sign. Adjusting the
conversion between ruler gaps and meters, counts and kilograms, or ticks and
seconds cannot repair that disagreement.

[Reproduce the algebraic and numerical checks](orbital_checks.md#using-the-present-positions)
with Python 3. The simulations check examples. The bound follows from the
argument above.
