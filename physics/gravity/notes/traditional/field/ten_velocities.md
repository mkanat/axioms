# How much do we have to know about a step?

> **[Traditional physics and experiments](../README.md)** · The reconstruction
> concerns the components of a relativistic field equation in a smooth
> description.

[Gravity](../../../README.md) ·
[What changes when it arrives?](../../topics/field.md)

[Seven falling balls](falling_probes.md) ·
[Algebra checked in Lean](../../checks/TenVelocities.lean)

Take the last mark $T$ on the time ruler. Keep the records associated with
earlier marks. Even a distance $AB$ can be read using comparisons to $T$,

$$
AB^2=2TA^2+2TB^2-4T(A,B)^2.
$$

Here $(A,B)$ is the midpoint Collection. With three marked axes, squared
distances also determine the projections of a step. For instance,
$2a\cdot b=|a+b|^2-|a|^2-|b|^2$. Use the
[original ruler](../../rules/original_ruler.md) for one, or express everything
in gaps $h$ on the time ruler. This part uses the space construction.

The following proposal concerns **what changes when $T$ is created**. We give it
first as a smooth law, with $n$ the number of marks and $v=dx/dn$ a step in gaps
per tick. A derivative is shorthand for the limit of comparisons of readings.
There is a [finite construction below](#what-can-a-finite-rule-do).

## Comparing mechanisms in motion

Take identical working mechanisms passing a place with different steps $v$.
Write $D(v)$ for the square of the fraction of the reference cycle rate
available to each. Hold the neighborhood fixed in making the comparison. A
mechanism has to be small enough to ignore differences across it.

Make the following physical guess.

> Split a step into two trials $v+d$ and $v-d$. The loss in their combined
> squared rates, compared with two copies at $v$, depends only on $d$.

In the simplest example take $D(v)=1-|v|^2$. The loss is $2|d|^2$ by the
parallelogram identity. This example shares one squared unit between movement
and internal change. Pythagoras lets us do that. The sharing is a hypothesis.

How much more general can such a comparison be? Extend the score to all trial
steps, allowing a negative answer to mean that a step is unavailable. Require
continuity. Put

$$
B(x,y)=D(x+y)-D(x)-D(y)+D(0).
$$

Take the difference between the loss at $x+y$ and the loss at $x$. It says

$$
B(x+d,y)+B(x-d,y)=2B(x,y).
$$

Since $B(0,y)=0$, the midpoint identity gives additivity in $x$. Continuity
gives real linearity. Interchange $x$ and $y$ to get linearity in both. Subtract
$D(0)+B(v,v)/2$ from $D(v)$ and what remains is linear. We have a quadratic.

Suppose the loss is positive for every nonzero split and some step is available
at a positive rate. Complete the square,

$$
\boxed{D(v)=A^2-(v-w)^{\mathsf T}Q(v-w)}.
$$

$Q$ is a symmetric positive definite three by three matrix, $w$ is the step at
which the internal rate is greatest and $A>0$ is that rate in reference units.
The entries can change from place to place and from mark to mark. $Q$ describes
the response of apparatus to displacement. The squared Similarity distances in
the drawing still use the original Euclidean rule.

Choose three small independent increments $i,j,k$ about any available step. Call
that step zero for the following list.

1. Try zero.
2. Try both signs of $i,j,k$.
3. Try $i+j,i+k,j+k$.

Those **ten readings** give the constant, three slopes, three squares and three
cross terms. A further reading, say at $i-j$, is already a prediction,

$$
D(i-j)=2D(i)+D(j)+D(-j)-2D(0)-D(i+j).
$$

The comparison is local. No one has to build an apparatus moving faster than
light. Another set of material mechanisms could fail to give the same ratios.
Requiring them to agree is an independent universality assumption.

## Which step follows which?

Let $b$ measure a body's inertia in the chosen units. Give a free body's step
the action $-b\sqrt{D(v)}$ per tick and require stationary action. This is
another physical Rule. It has a form that uses just the current state. The
momentum is $p=bQ(v-w)/\sqrt{D(v)}$. The function that advances the motion is

$$
\begin{aligned}
H(x,p,n)&=w\cdot p+A\sqrt{b^2+p^{\mathsf T}Q^{-1}p},\\
\frac{dx}{dn}&=\frac{\partial H}{\partial p},\qquad
\frac{dp}{dn}=-\frac{\partial H}{\partial x}.
\end{aligned}
$$

In a uniform, unchanging neighborhood both $p$ and $v$ persist. With a changing
comparison, repeating freely carried motion generally gives a different step in
the drawing. For a small test body, dividing the motion equations by the common
scale of $b,p$ removes the body's inertia. This is why different bodies launched
alike would fall alike. Spin, size, tides and forces other than gravity need
separate treatment.

For $b=0$ and nonzero momentum, the first equation gives $D(v)=0$. Take this as
the light Rule. For $b>0$, $\partial H/\partial b=\sqrt{D(v)}$. If $b$ is the
action in radians per tick of a body at rest in reference conditions, a small
internal energy splitting gives a phase difference at that same fraction of its
reference rate, along the common path. Equivalently one can subtract the two
actions along the path. A real spectroscopy experiment also has to account for
emission, propagation, recoil and detection.

It is convenient to write these comparisons together,

$$
g_{\mu\nu}\,dX^\mu dX^\nu
=-A^2 dn^2+(dx-w\,dn)^{\mathsf T}Q(dx-w\,dn),\qquad X=(n,x).
$$

Thus $ds=\sqrt{D(v)}\,dn$ is the accrual measured by an ideal coasting
mechanism, in reference units. The equations above are the timelike and
lightlike geodesic equations for $g$. This $g$ is an **effective metric**. The
rest lengths read by matter, simultaneity defined by exchanging signals, and
volumes in the next experiment all use this same response. Using bare Similarity
distances for the laboratory rods as well would give a different theory.

## What changes the comparisons themselves?

Let three independent diameters of a very small group of freely moving bodies
form the columns of a matrix $J$ in the central body's local, nonrotating rest
frame. We can get $V=|\det J|$ from the square root of the determinant of their
matrix of dot products. A fixed factor in $V$ cancels. Start with $J'=0$ and
differentiate with respect to the central mechanism's reading $s$.

In the limit of a small group, geodesic deviation gives $J''=-\mathcal R J$.
Here $\mathcal R$ is the matrix of relative accelerations with the sign chosen
for inward focusing. Hence

$$
-\frac{V''}{V}=-\operatorname{tr}(J''J^{-1})
=\operatorname{tr}\mathcal R=R_{\mu\nu}u^\mu u^\nu,
\qquad u=\frac{dX}{ds}.
$$

$R_{\mu\nu}$ is the Ricci tensor of $g$. The first equality needs the initial
condition. A group already stretching in one direction and squeezing in another
can lose volume later even in a vacuum.

Use a conserved local energy and momentum tensor $T_{\mu\nu}$. In this group's
rest frame let $\rho$ be its energy density and $p_1,p_2,p_3$ the three normal
stresses. They are momentum transported across unit areas. Use the same units
for energy and pressure. Try a local law linear in these quantities, the same in
every direction, with no term independent of the source,

$$
-\frac{V''}{V}=4\pi\chi\big[\rho+\lambda(p_1+p_2+p_3)\big].
$$

$\chi$ sets the strength per unit of source. Take it to be constant and nonzero.
We have left the relative weight $\lambda$ of pressure undecided. **This is the
only field equation we propose**, applied to every starting velocity. Its form
is motivated by [Baez and Bunn](https://arxiv.org/abs/gr-qc/0103044). The
absence of an independent background term is an assumption too.

Write $T=g^{\mu\nu}T_{\mu\nu}$. We have $\rho=T_{\mu\nu}u^\mu u^\nu$ and
$\sum p_i=T+\rho$. Multiply the proposed equation by $D(v)$. Since
$u=(1,v)/\sqrt{D(v)}$, both sides are quadratics in $v$. The same ten trials
therefore suffice to specify the equation for **every** starting velocity.
Equating their coefficients gives

$$
R_{\mu\nu}=4\pi\chi[(1+\lambda)T_{\mu\nu}-\lambda g_{\mu\nu}T].
$$

Take the trace. In four dimensions $R=4\pi\chi(1-3\lambda)T$. Now use
conservation $\nabla^\mu T_{\mu\nu}=0$ and the contracted Bianchi identity
$\nabla^\mu R_{\mu\nu}=\partial_\nu R/2$. For any nonzero derivative of $T$,

$$
-\lambda=\frac{1-3\lambda}{2},\qquad\boxed{\lambda=1}.
$$

A universe containing only radiation with identically vanishing trace wouldn't
settle this coefficient. Requiring one law that also works for ordinary
inhomogeneous matter does. Subtract half the trace to obtain

$$
\boxed{R_{\mu\nu}-\tfrac12 g_{\mu\nu}R=8\pi\chi T_{\mu\nu}}.
$$

This is Einstein's field equation. The argument fixes the **relative** weights
of density and pressure within our assumptions. It leaves $\chi$ free. A term
proportional to $g_{\mu\nu}$ with constant coefficient also respects
conservation. One can equivalently include a uniform vacuum stress in $T$. Its
magnitude has not been derived.

## Can we calculate the next arrangement?

The volume comparison does not directly tell us the shape of the group.
Curvature due to distant sources and passing waves is possible even where
$T_{\mu\nu}=0$. We must give the current comparisons, their rates of change and
matter data satisfying the constraints. The source also needs its own dynamics.

For example, use harmonic coordinates, $\Box_g X^\mu=0$, to specify how we
continue the labels. The
[wave form of the equations](https://arxiv.org/abs/gr-qc/0407110) has the form

$$
g^{00}\partial_n^2 g_{\mu\nu}=
-2g^{0i}\partial_i\partial_n g_{\mu\nu}
-g^{ij}\partial_i\partial_j g_{\mu\nu}
+F_{\mu\nu}(g,\partial g,T).
$$

$F$ is fixed by the Ricci tensor and source equation above. Since
$g^{00}=-1/A^2$, the present fields and first rates determine their second rates
locally. This works where the labels remain regular and the matter equations
give a consistent initial value problem. Other choices of labels are possible.
The equations don't select which slicing corresponds to the Observer's marks.
The characteristic cone of the metric waves is the same one as for light.

For the [spherical example](falling_probes.md#one-step-three-experiments) use
different labels. Set $A=1$, $Q=I$ and $w=-u(r)\,\hat r$. Put $F(r)=1-u^2$.
Outside $F=0$ the change of label $dt=dn-u\,dr/F$ removes the cross term, giving
$-Fdt^2+dr^2/F+r^2d\Omega^2$. The vacuum equation in the $t$ direction reduces
to

$$
0=\frac{rF'+F-1}{r^2}=-\frac{(ru^2)'}{r^2}.
$$

Thus $ru^2$ is constant. Set it to $2M$ so that the radial free-fall
acceleration is $-M/r^2$. The radial equation is identical and the angular
equation $F''/2+F'/r=0$ follows by differentiation. This choice of $Q$ and $A$
for a stationary sphere is special. A varying shape response is allowed in the
general law.

## What can a finite Rule do?

At one marked place the ten readings can be stored as lengths on reference
rulers, with the two sides distinguishing signs. For a concrete step take $A=1$,
$w=0$, $Q=I$ and $v=(3/5,0,0)$. The clock fraction is $4/5$. One could construct
the two advances using an ordinary $3,4,5$ triangle, retain their endpoints by
midpoint records, and trigger the changes with the new mark. Every comparison is
between points that exist.

For a general solution, separate the roles of calculation and construction. A
finite table on a bounded set of markers with rational entries and a specified
precision can encode **approximations** to a field and to differences of
readings. It takes further Rules to update the table, keep its constraints
satisfied, and produce consistent arrangements after each individual Change.
Exact continuum derivatives and arbitrary real initial data are not given by the
[finite decisions of the time paper](../../../../../time/relational_foundations_of_observable_time.md#22-change-and-rule-governed-creation).
We have no proof that a finite construction reproduces this system in general.

[TenVelocities.lean](../../checks/TenVelocities.lean) proves the symmetry,
additivity and real scaling of $B$, the ten-reading uniqueness result for a
continuous difference satisfying the loss hypothesis, and the last scalar
implication for pressure. The geometry, field equations and physics above are
arguments in prose. To check the algebra, start at the repository root.

```sh
cd space/lean/ReasonSpace
lake env lean ../../../physics/gravity/notes/checks/TenVelocities.lean
```
