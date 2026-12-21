# What counts inside a star?

[Gravity](../../README.md) · [Source strength and inertia](README.md)

[Grouping free steps](../present/grouping_a_step.md) ·
[Three falling stars](../stars/three_falling_stars.md)

A Collection can have an energy that changes while the number of Entities stays
fixed. We can give it internal motion, heat it, or let it contract and send
radiation to a distant receiver.

Start with one of the strangest consequences of our
[proposed Rule](../field/ten_velocities.md). In a small laboratory the source of
inward focusing is proportional to

$$
\rho+p_1+p_2+p_3.
$$

Suppose we fill a sphere with light going equally in all directions. Each
pressure is $\rho/3$. So the light appears to count **twice**. If we let the
walls absorb the light, can we cut the gravity of the sphere in half?

## Where the other half went

Work first with very weak gravity. Cut the sphere in two in imagination.
Pressure $p$ acts on a disk of area $\pi r^2$. The pull of the wall along the
rim must hold that force. Its tension per unit length is

$$
\tau_s=\frac{\pi r^2p}{2\pi r}=\frac{pr}{2}.
$$

The wall carries tension in **two** directions. Its contribution from stress is
$-2\tau_s$ times the surface area, exactly canceling $3p$ times the enclosed
volume. The energy of the light and the energy of the material in the wall are
left. [Ehlers, Ozsváth and Schucking](https://arxiv.org/abs/gr-qc/0505040) give
the history of this calculation.

There is a useful general check. For a stationary isolated system in flat
reference conditions the conserved momentum flux satisfies
$\partial_i T^{ij}=0$. Integrate $\partial_i(x^k T^{ij})=T^{kj}$ over a volume
surrounding the **whole** system. If the flux at its boundary vanishes, so does
the integral of each stress component. Stop at the inside surface of the sphere
and the boundary term is precisely what we have left out.

## When gravity holds the sphere together

Now use the smooth [field equation](../field/ten_velocities.md) for a static
spherical fluid. Measure $r$ from surface area $4\pi r^2$. Let $m(r)$ be the
mass length inside, $A(r)$ the rate of a supported mechanism relative to a
distant reference, and $f(r)=\sqrt{1-2m(r)/r}$. The radial length of a thin
layer measured by local rods is $dr/f$. A shell's volume therefore carries an
extra factor $1/f$.

Take equal pressure $p$ in all directions, a regular center and zero pressure at
the edge $R$. Put $k=4\pi\chi$. The spherical field and equilibrium equations
are

$$
m'=kr^2\rho,\qquad
\frac{A'}A=\frac{m+kr^3p}{r^2 f^2},\qquad
p'=-(\rho+p)\frac{A'}A.
$$

Normalize the comparison in the exterior by $A=f$. Differentiate the radial flux
$r^2 f A'$ and use the three equations. This gives

$$
(r^2 f A')'=kr^2\frac A f(\rho+3p).
$$

At the outer edge the flux is $M=m(R)$. At the center it is zero. Integrate the
two derivatives for $m$ and for the flux. They have to give exactly the same
answer.

$$
M=\int_0^Rkr^2\rho\,dr
 =\chi\int A(\rho+3p)\,dV,\qquad dV=4\pi r^2\,dr/f.
$$

This is how the local focusing Rule gives a single exterior strength. It matters
which readings we use to compare two parts of the source. Each supported
mechanism uses the same succession of marks on the time ruler. Its physical
response $A$ depends on the other comparisons in its neighborhood.

For an instructive example take uniform density and $s=f(R)>1/3$. The
[static interior solution](https://arxiv.org/abs/1811.09844) gives

$$
m(r)=M(r/R)^3,\qquad A=(3s-f)/2,\qquad
p=\rho\frac{f-s}{3s-f}.
$$

Here $A(\rho+3p)=f\rho$ **at every radius**. The change in mechanism rate, the
pressure term and the extra volume exactly cancel in that integral. The general
identity above needs only the equilibrium equations. Uniform density is an
illustration and gives no realistic law for the compressibility of neutron-star
matter.

## What if we add the local energies?

Give every element its own local volume and sum its energy without the other
factors. In mass lengths the result is

$$
M_{\mathrm{local}}=\chi\int\rho\,dV=\int_0^M\frac{dm}{f}.
$$

This exceeds $M$. It includes internal energy. It is different from counting
rest masses of unbound particles. Write $C=M/R$, the compactness. For the
uniform example with $y=\sqrt{2C}$,

$$
\frac{M_{\mathrm{local}}}{M}
=3\int_0^1\frac{x^2\,dx}{\sqrt{1-2Cx^2}}
=\frac{3}{2y^3}\left(\arcsin y-y\sqrt{1-y^2}\right).
$$

At $C=1/6$ the excess is **12.30%**. Concentrating more material toward the
center only makes the problem worse at fixed $M,R$. Here is a simple bound. If
density is nonnegative and doesn't increase outward, the average inside each
radius is at least the overall average. Thus $r(m)\le R(m/M)^{1/3}$. Since
$1/f-1\ge m/r$,

$$
\frac{M_{\mathrm{local}}}{M}-1
\ \geq\ \frac1M\int_0^M\frac{m}{r(m)}\,dm
\ \geq\ C\int_0^1 t^{2/3}\,dt=\frac35 C .
$$

Even without monotone density, $r\le R$ gives $C/2$. These bounds use spherical
static geometry with $f>0$.

## Which amount falls?

The flux calculation determines what a star produces. One more argument is
needed to say how it **responds** to a second body.

In the smooth theory derived from our hypotheses, take the limit of a body small
compared with the scale of variation of the external field. Shrink its radius
and mass length together so that it can stay strongly bound. Under the
regularity and exterior vacuum assumptions of
[Gralla and Wald](https://arxiv.org/abs/0806.3293), the leading motion is a
geodesic of the external field. One can see the reason in the effective point
source. Conservation of $M u^\mu u^\nu$ concentrated on the path requires
$dM/ds=0$ along it and $M\nabla_u u=0$ across it. The hard part is justifying
this description in the presence of the body's own field. The small-body result
supplies it under its hypotheses. Spin, the response to tides, mutual motion and
radiation require corrections.

Consider instead making the body's response to the external pull proportional to
$M_{\mathrm{local}}$ while keeping its inertia equal to $M$. Its acceleration
would acquire the extra factor $M_{\mathrm{local}}/M$. In
[PSR J0337+1715](../stars/three_falling_stars.md) the
[inner white dwarf](https://arxiv.org/abs/1402.0407) has about 0.20 solar masses
and an estimated radius of 0.091 solar radii. This gives $C$ of order
$5\times10^{-6}$. A uniform sphere that diffuse would have an excess of about
three parts per million.

Take even $C=0.01$ for the compact star and an ordinary weakly bound white
dwarf. The spherical bound already requires at least 5,000 parts per million for
the compact star. The
[observed differential limit](https://arxiv.org/abs/2411.10066) is only a few
parts per million. Drop that assignment. We used illustrative compactness
values. We don't have a measured radius for this pulsar. A white dwarf hiding an
extremely compact massive core would require a separate model. The observations
alone don't determine both internal profiles.

A Rule that used the same amount in both roles could give equal fall. It would
also have to get the **exterior strength**, the emitted radiation and energy
conservation right. For this smooth theory we already know which mass the
exterior requires. This calculation still leaves the strength per unit energy
$\chi$ open.

[Identities checked in Lean](../checks/BoundMatter.lean) ·
[Testing the orbits](../stars/three_falling_stars.md) ·
[Source strength](source_strength.md)
