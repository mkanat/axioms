# What can we explain with unseen matter?

> **[Traditional physics and experiments](../README.md)** · The reconstructed
> matter distribution depends on orbital dynamics and assumptions about unseen
> matter.

[Gravity](../../../README.md) ·
[Galaxies and unseen matter](../../topics/galaxies.md)

Imagine we knew how much a small cloud focused for
[ten different launches](same_speed.md). Subtract the effects of the matter we
know about and an assumed uniform background. Could we always invent some freely
crossing motions to explain what is left?

**No.** Pulling in every direction can still give the wrong pattern of stresses.
Two tests decide the question at one event. When the readings pass, four motions
always suffice there. Some readings need all four.

## A local test

Use a local orthonormal frame with $\eta=\operatorname{diag}(-1,1,1,1)$. Use
upper indices on the following matrices. Put all contributions in curvature
units and form the remainder

$$
C=G+\Lambda\eta-8\pi\chi T=
\begin{pmatrix}\rho & j^{\mathsf T}\\ j&S\end{pmatrix}.
$$

Here $T$ contains the accounted matter. The focusing measurements give $G$ by
[trace reversal](../field/ten_velocities.md#what-changes-the-comparisons-themselves).
For a motion of velocity $v$ let $e>0$ be its contribution to $\rho$ in this
frame. Its contribution to $j$ is $ev$ and to $S$ is $evv^{\mathsf T}$. Thus our
question is whether we can write

$$
C=\sum_i e_i
\begin{pmatrix}1\\v_i\end{pmatrix}
\begin{pmatrix}1&v_i^{\mathsf T}\end{pmatrix},
\qquad |v_i|<1.
$$

Zero needs no motions. For every nonzero remainder the tests are

1. $C$ is positive semidefinite as an ordinary symmetric matrix. In other words
   $x^{\mathsf T}Cx\ge0$ for **every** column $x$.
2. $D(C)=\rho-\operatorname{tr}S>0$.

Each contribution passes the first test because it gives a positive multiple of
a square. It adds $e_i(1-|v_i|^2)$ to the second. The first condition survives a
change of frame by congruence, and the second uses the negative metric trace.
Allowing light-speed contributions too gives the
[known closed cone with a weak second inequality](https://arxiv.org/abs/2502.04006).
We give the strict version below in a form that works with rational records.

A negative pressure along even one axis fails the first test. So does a current
too large for the measured stress. For instance $\rho=1$, $j_x=1/2$,
$S_{xx}=1/8$, with all other components zero, has positive $D$ but would require
a negative variance $1/8-1/4$.

Conversely $\operatorname{diag}(4,1,1,1)$ passes. Give each of the four
velocities $(\pm1,\pm1,\pm1)/2$ whose signs multiply to $+1$ unit strength. They
reproduce this matrix. The rank is four and each motion contributes only rank
one.

## Find the fewest motions

Let $r$ be the rank of a nonzero matrix that passes. We'll construct exactly $r$
motions. A
[real rank decomposition theorem of Sturm and Zhang](https://www.polyu.edu.hk/ama/events/conference/NPA2008/Keynote_Speakers/Zhang.pdf#page=10)
also gives this count. Here the strengths and velocities stay rational if the
inputs are rational.

The tests imply $\rho>0$. The matrix

$$
W=S-jj^{\mathsf T}/\rho
$$

is positive semidefinite by completing the square. Its rank is $r-1$. If it
vanishes, one motion with $e=\rho$ and $v=j/\rho$ works, by the strict second
test.

Otherwise pick a diagonal $W_{ii}=d>0$ and call column $i$ of $W$ the vector
$w$. Let $b_0,b_i$ be coordinate columns along the time axis and spatial axis
$i$. Try

$$
x=b_0+t(b_i-j_i b_0/\rho),\qquad
Cx=\binom{\rho}{j+tw},\qquad x^{\mathsf T}Cx=\rho+t^2 d.
$$

Take out the rank-one matrix $B=(Cx)(Cx)^{\mathsf T}/(x^{\mathsf T}Cx)$. Its
trace difference is

$$
D(B)=\frac{\rho^2-|j+tw|^2}{\rho+t^2d}.
$$

At $t=0$ this exceeds $D(C)$ by $\operatorname{tr}W$. At large positive $t$ it
is negative. Double the right endpoint starting at one until we reach a
nonpositive value. Bisect, retaining a left endpoint at or above $D(C)$ and a
right endpoint at or below zero. Stop as soon as

$$
0<D(B)<D(C).
$$

This takes finitely many steps. Otherwise continuity at the common limit of the
endpoints would give two incompatible bounds. We have found a motion of strength
$\rho^2/(\rho+t^2d)$ with velocity $(j+tw)/\rho$.

For any column $z$ the remaining quadratic form is

$$
z^{\mathsf T}(C-B)z=\min_s (z-sx)^{\mathsf T}C(z-sx).
$$

Its kernel is exactly the old kernel plus the direction $x$. Hence the rank
drops by one, the first test still holds and our choice of $t$ preserves the
second. Repeat. Rank gives a matching lower bound on the count.

The count is of contributions to ten readings at one event. It tells us neither
how many Entities there are nor which motions will reach
[the next present](keeping_motion.md).

## What if the uniform background is unknown?

Write $F=G-8\pi\chi T$ before adding $\Lambda\eta$. Each event gives an interval
of allowed values of $\Lambda$. Find where $F+\Lambda\eta$ is positive
semidefinite and intersect it with

$$
\Lambda<L,\qquad L=D(F)/4.
$$

Also allow $\Lambda=L$ if the entire remainder vanishes there. For a diagonal
$F$ with spatial entries $s_i$ the lower endpoint is $\max_i(-s_i)$. All events
must admit **one common value**.

There is an especially short local test if we are free to choose $\Lambda$ at
this one event. Form $P=F+L\eta$. We must have either $P=0$ or $P$ positive
definite. Here is why.

Each stream adds a positive multiple of $(1,v)(1,v)^{\mathsf T}+(1-|v|^2)\eta/4$
to $P$, using $(1,v)$ as a column. Align the first spatial axis with $v$. Both
transverse entries are $(1-|v|^2)/4$. The other block has positive first
diagonal and determinant $3(1-|v|^2)^2/16$. Conversely if $P$ is positive
definite then $P-\epsilon\eta$ is still positive definite for small enough
$\epsilon>0$ and has trace difference $4\epsilon$. If $P=0$ we can choose $L$
and have no residual source.

This tests any amount of massive streaming matter together with any uniform
background. For example a nonzero trace-free, rank-one light beam cannot be
replaced exactly this way.

## Can this determine the strength of gravity?

When the accounted matter itself consists of positive massive streams,
decreasing $\chi$ can always be offset **locally** by adding copies of the same
motions to the unseen component. With a shared free evolution the ambiguity can
even persist over a history. If that matter scatters or feels another force,
copying its motion forward may fail.

Tension in a source changes the situation. For example take a region containing
only a static electric field along one axis and the uniform background. The
[electromagnetic stress](https://phys.libretexts.org/Bookshelves/Relativity/Special_Relativity_%28Crowell%29/10%3A_Electromagnetism/10.06%3A__Stress-energy_tensor_of_the_electromagnetic_field)
is $T=u\operatorname{diag}(1,-1,1,1)$, with field energy density $u>0$. It is
trace free. Suppose its actual coupling is $\chi_*$ and there are no streams.
Trying a different coupling gives

$$
P=8\pi(\chi_*-\chi)T.
$$

Every nonzero multiple is indefinite. **No combination of massive motions and
uniform background can hide this change.** The example assumes a resolved local
measurement of all the components. An external weighing of a whole capacitor
also includes stresses in its supports. And even perfect local measurements
would be a [calibration of the coupling](../strength/source_strength.md),
leaving its microscopic origin open.

[Exact checks](../checks/streams.md) ·
[Source record](../verification.md#motion-at-a-crossing)
