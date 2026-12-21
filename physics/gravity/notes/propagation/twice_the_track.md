# Double the track

[Gravity](../../README.md) · [Which Change reaches us?](README.md)

[One moving step](one_moving_step.md) · [Checks](../checks/track.md)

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
[free midpoint and change of step](carrying_a_change.md#a-finite-list-of-readings-that-describes-the-whole-pattern)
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
[the simple calculation](one_moving_step.md#how-much-comes-from-the-start), at
zero both totals are $1/2$. Choose any ruler and compare terms of degree $j>0$
along it. All products involving lower powers are already known. The matrix
multiplying the new coefficients is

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
[held input](how_the_change_spreads.md#a-steady-input) on this test.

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

[What survives at a join?](../field/empty_at_every_mark.md) ·
[Check the coefficients](../checks/track.md)
