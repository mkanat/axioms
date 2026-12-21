# How much light can a galaxy bend?

> **[Traditional physics and experiments](../README.md)** · The relation between
> orbits and bending uses a mass distribution and a law for light propagation.

[Gravity](../../../README.md) ·
[Galaxies and unseen matter](../../topics/galaxies.md)

A star moving around a galaxy and a beam of light passing through it tell us
different things. The orbit tells us how strongly the galaxy pulls at one
radius. The light samples **every radius from its closest approach outwards**.

Here is a limit on how much freedom that leaves. Assume a spherical, static,
transparent system made of [motions that can cross](same_speed.md). Specify the
whole circular speed curve, including its exterior. If all radial pressures are
nonnegative, the **largest bending** occurs when the total radial pressure is
zero. For an admissible mass profile, a collection on circular orbits in all
planes realizes this limit.

[Applying it to a real spiral galaxy](spiral_lenses.md) shows how much can go
wrong if we take the spherical approximation too far.

## What an orbit measures

Neglect the cosmological background across the lens and write the squared step
comparison in static spherical coordinates as

$$
g(dX,dX)=-A(r)^2 dt^2+B(r)^2 dr^2+r^2 d\Omega^2,\qquad
B^{-2}=1-2m(r)/r.
$$

Here $m$ is a length and $r$ is the radius read from the circumference. Use
$A\to1$ at large distances. We consider ordinary untrapped regions with $A,B>0$.
Let $s(r)$ denote the **square** of the circular speed measured by a stationary
local apparatus in units of light speed. The radial free-motion equation on the
circle gives $r(d\phi/dt)^2=AA'$. Thus $s=rA'/A$.

The radial part of the [field equation](../field/ten_velocities.md) and the
equation for enclosed strength give, with $u=m/r$,

$$
s=\frac{u+4\pi\chi r^2 p_r}{1-2u},
\qquad m'=4\pi\chi r^2\rho.
$$

Include any unseen contributions in $\rho,p_r$ in the same units as the visible
ones. Since $p_r$ sums positive multiples of squared radial velocities we have

$$
0\le u\le\frac{s}{1+2s},
\qquad 1\le B\le\sqrt{1+2s}.
$$

The lower bounds assume nonnegative enclosed strength. Binding stresses,
electric fields with tension, or a significant uniform background would require
a separate check of the assumptions.

To reach the upper bound everywhere, populate circular orbits in every direction
in the local tangent plane. Their two tangential pressures are each $\rho s/2$.
This balances the pull exactly. In fact, the radial conservation equation is

$$
p_r'=-(\rho+p_r)A'/A+2(p_t-p_r)/r.
$$

This construction is called an
[Einstein cluster](https://arxiv.org/abs/0705.1756). It needs $s<1$ and
$m=rs/(1+2s)$ nondecreasing. A negative derivative would require a negative
density. We are describing equilibria and make no claim of stability for
arbitrary curves.

## Follow the light

Give an incoming ray impact parameter $b$ at infinity. Let $\psi$ be the acute
angle of its path to the radial line in the local frame. Conservation of energy
and angular momentum gives

$$
\sin\psi=\frac{bA}{r},\qquad
\left|\frac{d\phi}{dr}\right|
=\frac{B}{r}\tan\psi,\qquad
\frac{d\psi}{dr}=-\frac{1-s}{r}\tan\psi.
$$

Take a path with one turning point and $s<1$ all along it. Double the angular
change on one leg and subtract the straight-path angle $\pi$. This gives

$$
\boxed{\alpha(b)=2\int_0^{\pi/2}
\left[\frac{B(r)}{1-s(r)}-1\right]d\psi,\qquad
\frac{r}{A(r)}=\frac{b}{\sin\psi}.}
$$

The speed curve fixes $A$ by integration from infinity. So at a given angle all
the candidate lenses with the same complete curve sample the same radius.
Increasing $B$ increases the bending point by point. This proves the limit. If
we know only that $s\le s_*$ along the ray, then

$$
\alpha\le\pi\left(\frac{\sqrt{1+2s_*}}{1-s_*}-1\right).
$$

A high speed measured at one place does not give an upper limit on the rest of
the path.

## A flat curve with an edge

Let $s=\beta$ in an annulus reaching an outer radius $R$, with no further
material outside. Take the circular population. At the edge
$m(R)/R=\beta/(1+2\beta)=\mu$. Matching the exterior solution gives
$A=(r/R)^\beta/\sqrt{1+2\beta}$ in the annulus.

Write $x=b/R$. If the ray turns in that annulus and $0<x<\sqrt{1+2\beta}$, the
half angle is

$$
\frac{\alpha+\pi}{2}=
\frac{\sqrt{1+2\beta}}{1-\beta}
\arccos\frac{x}{\sqrt{1+2\beta}}
+\int_0^1\frac{x\,dz}{\sqrt{1-x^2z^2(1-2\mu z)}}.
$$

The second term is the exterior path with $z=R/r$. Dropping it would omit part
of the bending even though this part of the path is in empty space. We need no
assumption about the density inside the turning point beyond the enclosed mass
implied by the curve.

For fixed $0<x<1$ and small $\beta$ the result is

$$
\alpha=4\beta\left[\arccos x+\frac{1-\sqrt{1-x^2}}{x}\right]
+O(\beta^2).
$$

For example at half the boundary radius the coefficient is 5.261. It approaches
4 at the edge and $2\pi$ deep inside an extended flat region. For fixed $x>1$ an
exterior ray gives $4\beta/x$ to first order.

There is a useful discrepancy with the
[published lensing discussion](https://academic.oup.com/mnras/article/379/1/393/1140594).
In the extended flat limit the first path integral there gives the same leading
$2\pi\beta$. Later the authors give $\pi(\pi/2+1)\beta$ for the cluster after
discussing projection. We cannot reproduce that second coefficient for the same
speed and impact parameter. It exceeds the upper limit for a curve bounded by
$\beta$.

One can check this without the exact metric. At leading order $m(r)=\beta r$ in
an extended flat region. The mass parameter in a **cylinder** of radius $b$ is
$\pi\beta b/2$, from integrating $\chi\rho=\beta/(4\pi r^2)$ along the line of
sight and then across the disk. Its bending is $4(\pi\beta b/2)/b=2\pi\beta$. A
sphere gives $4\beta$ instead. Either integrate the gravitational effect along
the ray or project the density and use the cylinder formula once. We find no
leading distinction between two spherical cold populations with the same full
speed curve.

## Two ways to use the weak field

For slowly moving matter the pressure contribution is of higher order,
$u\simeq s\ll1$ and $r\simeq b/\sin\psi$. Thus

$$
\alpha(b)\simeq4\int_0^{\pi/2}s(b/\sin\psi)\,d\psi.
$$

For a centered source the thin lens equation is
$\theta_E=\alpha(D_l\theta_E)D_{ls}/D_s$, using angular diameter distances to
the lens, to the source and between them. We can use the speed curve in
**angular** units on both sides. Only the distance ratio and the measured speeds
in light-speed units remain.

One can also start with the measured tangential shear $\gamma_t$ in the weak
lensing regime. Insert the critical surface density $c^2 D_s/(4\pi G D_lD_{ls})$
in the
[deprojection of Mistele and colleagues](https://arxiv.org/abs/2310.15248). For
one lens and source distance pair and angle $\theta$ in radians,

$$
\frac{v_c^2(D_l\theta)}{c^2}
=\frac{\theta}{\pi}\frac{D_s}{D_{ls}}
\int_0^{\pi/2}\gamma_t(\theta/\sin\psi)\,d\psi.
$$

The measured shear must be corrected for any appreciable difference between
shear and reduced shear. The assumed spherical symmetry and the unmeasured outer
profile enter both directions of the comparison. Neither formula requires a
calibrated gravitational constant.

[Try the measurements](spiral_lenses.md) ·
[Check the path integral](../checks/spirals.md#bend-a-ray-two-ways) ·
[Source record](../verification.md#motion-at-a-crossing)
