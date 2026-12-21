# Three small squares

[Gravity](../../README.md) · [What changes when it arrives?](README.md)

[The two comparisons](two_squares.md) · [Moving sources](the_whole_step.md)

Lay three rulers at right angles. Draw a small square on each pair of rulers.
Each has two sides of length $l$ starting at the origin. Measure the distance
$d$ between their other ends.

If we do this in the original Similarity drawing the answer must be $d^2=2l^2$.
We can also do the experiment with **working instruments**. Use the
[local step comparison](the_whole_step.md#where-does-the-body-go) for straight
lines, angles and distances. The way those instruments work may vary as we go
across the square. How far could the two answers differ?

There are two parts to the proposal.

1. **In empty space the three discrepancies should cancel** as we shrink the
   squares. This ought to work even when a wave from far away is passing
   through.
2. Whatever law that gives us for weak disturbances, try using it for the
   smallest squares in **every** freely moving laboratory.

The first part puts a restriction on [what the source changes](two_squares.md).
The second goes much further. It tells us how to continue a weak equation into a
strong field.

## Read each diagonal

In a laboratory's local rest space send out two straight radii in perpendicular
directions $i,j$. Use a space slice with locally parallel normals at the center.
One choice is the slice through the origin of normal coordinates for the local
step comparison. Take the shortest connecting distance in this small slice.
Define

$$
K_{ij}=\lim_{l\to0}3\,\frac{2l^2-d_{ij}^2}{l^4}.
$$

The factor three has a simple origin. In normal coordinates on the slice, the
first correction to the squared length of a displacement $v$ at $x$ is
$-R(v,x,v,x)/3$. Along the straight chord between $le_i$ and $le_j$ the
parallelogram of the chord and radius has the same oriented area throughout. The
contraction is therefore $l^4R_{ijij}$. Bending the chord to the shortest path
affects only higher orders since the straight chord already made the flat length
stationary. This gives

$$
d_{ij}^2=2l^2-\tfrac13 l^4 R_{ijij}+O(l^5).
$$

See [Brewin's length expansion](https://arxiv.org/abs/gr-qc/9701057). $K_{ij}$
is called the sectional curvature. An arbitrary space slice through the point
could add terms from its own bending. The condition on the normals sets those
terms to zero at the origin.

## Which part of the signal can change the sum?

First let the entries of the spatial comparison differ by a little $h_{ij}$ from
their uniform values. Write $\partial_i$ for a spatial derivative. To first
order,

$$
2K_{ij}=2\partial_i\partial_j h_{ij}
-\partial_i^2 h_{jj}-\partial_j^2 h_{ii}
\qquad(i\ne j,\ \text{no sum}).
$$

One can obtain this by taking the difference of two derivatives of the
[relabeling coefficients](the_whole_step.md#where-does-the-body-go). Moving the
labels by small amounts $\xi_i$ adds $\partial_i\xi_j+\partial_j\xi_i$ to the
entries, up to a choice of sign. All those contributions cancel because the
derivatives commute.

Sum over the three squares. Twice the result is

$$
L=\partial_i\partial_j h_{ij}-\Delta h_{ii},
$$

where repeated spatial indices now sum. This is also the only rotation and
reflection invariant scalar linear in two spatial derivatives of the spatial
comparison that survives relabeling, up to a multiple. The two contractions
shown exhaust the pairings of the four indices. A relabeling gives the same
change in each contraction.

Use the
[weak response with the rival weight](the_whole_step.md#carry-the-contributions-here)
$\lambda$. Conservation gives $\partial_i\partial_jT_{ij}=\partial_t^2 T_{00}$.
Write $T=T_{ii}-T_{00}$ for the signed trace. Substitution gives

$$
\begin{aligned}
L&=2\chi\mathcal P\left[
(1+\lambda)(\partial_t^2-\Delta)T_{00}
+(\lambda-1)\Delta T\right]\\
&=8\pi\chi(1+\lambda)T_{00}
+2\chi(\lambda-1)\Delta\mathcal P T .
\end{aligned}
$$

The first term uses only **what is here at this mark**. The second can depend on
things far away.

A static test in vacuum would miss the distinction. For a stationary source
$\Delta\mathcal P T=-4\pi T$ there, which vanishes. Here is an explicit
time-dependent check. Take a smooth localized function $F$ and a perturbation of
a conserved source with the following entries,

$$
T_{00}=\partial_x^2 F,\qquad T_{0x}=T_{x0}=\partial_t\partial_x F,
\qquad T_{xx}=\partial_t^2 F.
$$

The other entries vanish. We can put this small signed perturbation inside a
larger positive resting density. In the far field along $z$ the leading $1/r$
term of $\mathcal P(\partial_x^2 F)$ vanishes by integration over $x$.
$\mathcal P(\partial_t^2 F)$ can give a pulse, for example by taking $F$ to be a
time pulse times a small spatial bump of nonzero integral. Outside the source
$\Delta\mathcal P T=\partial_t^2\mathcal P T$, which needn't vanish during the
pulse.

To make the sum local for all such sources we therefore have to take
$\lambda=1$. This gives precisely the ordinary squared diagonal of the two
records in [our proposal](two_squares.md). In the weak approximation

$$
\boxed{K_{12}+K_{23}+K_{31}=8\pi\chi T_{00}.}
$$

The pressure contribution to the acceleration of a falling cloud and the energy
contribution to this sum are different measurements.

## The additional Rule

Make the boxed comparison **exact at a point, in every local rest frame**. Take
$\chi$ to be the same throughout. Allow no independent contribution from a
uniform background.

To see what we've asked for, take a unit time direction $u$ in a laboratory. The
sum of the three curvatures perpendicular to $u$ is $G_{ab}u^au^b$, where
$G_{ab}=R_{ab}-g_{ab}R/2$. In an orthonormal frame $R_{00}$ is the sum of the
three $R_{0i0i}$ and $R$ is twice the sum of the three spatial terms minus twice
that time sum. Hence $G_{00}=R_{00}+R/2$ leaves exactly the spatial sum. Compare
[Giulini's description of the Einstein tensor](https://arxiv.org/abs/1505.01403).

A quadratic vanishing on all timelike directions vanishes identically. We can
even use [ten launches](ten_velocities.md). So our Rule gives

$$
\boxed{G_{ab}=8\pi\chi T_{ab}.}
$$

This is Einstein's equation. Our earlier note
[started from the loss of a small volume](falling_probes.md). Here we have
worked toward it by asking what small instruments can measure about a passing
change. Both routes borrow familiar mathematics and both require physical
postulates.

Taking smaller squares makes the expansion of the diagonal better. It **does
not** prove that the same source law holds in a strong field. For example, extra
terms involving products of curvature and some physical length squared can
survive the limit. Assuming local equivalence of the laboratories and the exact
sum law rules out such terms by choice. See also
[Padmanabhan's discussion of the gap between linear and nonlinear laws](https://arxiv.org/abs/gr-qc/0409089).

## Could we just keep the first formula?

Consider a stationary spherical body. Take $r$ to be the radius in isotropic
coordinates, $W=M/r$, and write the comparison using two functions,

$$
D=F(r)t^2-H(r)|\boldsymbol x|^2 .
$$

All three proposals below have $F=1-2W+O(W^2)$ and $H=1+2W+O(W^2)$. They give
the same first-order radio prediction.

| Continuation                                | $F$                   | $H$         | Mercury, arcseconds per century |
| ------------------------------------------- | --------------------- | ----------- | ------------------------------: |
| Keep the linear entries exactly             | $1-2W$                | $1+2W$      |                           57.31 |
| Multiply repeated small factors             | $e^{-2W}$             | $e^{2W}$    |                           42.98 |
| Require the three square sum in every frame | $(1-W/2)^2/(1+W/2)^2$ | $(1+W/2)^4$ |                           42.98 |

Here is the orbital check. Put $F=1-2W+2\beta W^2+O(W^3)$ and $u=1/r$. For the
conserved energy $e$ and angular momentum $J$ per unit inertia the orbit
satisfies

$$
\left(\frac{du}{d\phi}\right)^2+u^2
=\frac{H}{J^2}\left(\frac{e^2}{F}-1\right).
$$

Since $e^2-1$ is already of the order of the orbital potential, the coefficient
of $u^2$ on the right at leading order is $(8-2\beta)M^2/J^2$. Differentiate.
The advance in radians per orbit is $2\pi(4-\beta)M^2/J^2$ to that order. Use
[Mercury's orbit](../stars/solar_and_laboratory.md#get-the-strength-from-mercurys-orbit)
to get the table. The observed residual is about 43. **Drop the first
proposal.**

Mercury doesn't distinguish the other two. For a static spatial comparison
$H=\psi^4$ the sum of the three discrepancies is $-4\psi^{-5}\Delta\psi$. The
exponential has $\psi=e^{W/2}$ and gives $-e^{-2W}|\nabla W|^2$ even outside the
source. That conflicts with the proposed vacuum Rule. It is a theoretical
distinction. We have not established an experimental exclusion of the
exponential here.

For the last row the vanishing sum gives $\psi=1+M/(2r)$ using the weak
normalization and the distant limit. In the vacuum equation $R_{00}=0$,
$A=\sqrt F$ obeys $(r^2\psi^2 A')'=0$. Integrating with $A$ tending to 1 and
$r^2\psi^2 A'$ tending to $M$ gives $A=(1-W/2)/(1+W/2)$ in the exterior.
Substitution satisfies the spatial equations as well. The radius measured from
surface area is $r\psi^2$.

This still leaves three difficult problems. We have to say what supplies the
[absolute strength](../strength/source_strength.md), account for the
[missing sources](../cosmology/light_and_motion.md) and give a finite Rule for
coupled matter and comparisons at successive presents.

[Algebra and checks](../checks/whole_step.md) ·
[Sources](../verification.md#the-whole-step)
