# What does a moving source contribute?

> **[Traditional physics and experiments](../README.md)** · Moving-source
> kinematics and a prescribed coupling to a whole step determine the correction.

[Gravity](../../../README.md) ·
[What changes when it arrives?](../../topics/field.md)

[The two squares](two_squares.md) ·
[Algebra in Lean](../../checks/WholeStep.lean)

Take a train traveling through a laboratory. A box is at rest in the train. How
can we use the **box's** two records when the train is moving?

We will work in a smooth approximation. All the records belong to the one
arrangement at the latest mark. Even for records $A,B$ elsewhere in it we can
get $AB^2$ from the latest mark $T$ by taking $2TA^2+2TB^2-4T(A,B)^2$. Using
real numbers for the resulting comparisons is convenient.
[Finite decision procedures](../../rules/carrying_a_change.md) are a separate
question.

## Label the trip with two flashes

Use units in which a flash in either direction travels one gap per mark. On a
laboratory ruler the two labels for a point at $(t,x)$ can be taken as $t-x$ and
$t+x$. For $x>0$ these are the dates a flash would have had to leave the origin
to be reflected at the point and return. For $x<0$ interchange the roles of
arrival and departure.

Give the train its own apparatus. Here are the assumptions about its readings in
uniform surroundings.

1. Both instruments assign the same speed to flashes in the two directions.
2. Uniform motion gives a linear relation between their labels, measured from a
   common crossing.
3. Reversing the relative motion interchanges the directions. The reversed
   comparison undoes the original one.

Linear maps preserving the two directions of travel must act separately on the
labels. Write $t'+x'=a(t+x)$ and $t'-x'=b(t-x)$, with $a,b>0$. Reflection
interchanges $a,b$. Following one comparison by the reverse gives $ab=1$.
Consequently $t'^2-x'^2=t^2-x^2$. Requiring $x'=0$ on the line $x=vt$ now gives

$$
t'=g_v(t-vx),\qquad x'=g_v(x-vt),\qquad g_v=1/\sqrt{1-v^2}.
$$

The transverse rulers agree in scale because a flash going at right angles in
one drawing must still have $t'^2-x'^2=y'^2+z'^2$ in the other. Here we have
used symmetry around the line of relative motion and aligned the transverse
axes.

This is the usual Lorentz transformation. We assumed reciprocity of **physical
readings**. The time paper allows mechanisms that don't have this property. The
train cannot create an earlier present by giving a past event a different label.

## Put a box on each train

Write $s$ for a trial four-component step. Use $\eta(s,s)=-t^2+x^2+y^2+z^2$. For
the normalized step $U$ of a source, $\eta(U,U)=-1$. In the source's own
apparatus $\eta(U,s)=-t'$.

In that apparatus we proposed to take away an amount proportional to
$t'^2+|\boldsymbol x'|^2$. Thus the square we want, in **any** apparatus, is

$$
\boxed{E_U(s)=2\eta(U,s)^2+\eta(s,s).}
$$

The two comes from changing the sign of one square. It is fixed even for a fast
source. For example, take $s=(1,0,0,0)$ in the laboratory and move the box at
three fifths of the speed of light. Its two records of that trial are $5/4$
apart along one ruler and $3/4$ apart along the other. Its answer is $34/16$.
The laboratory's own answer for the same trial would be 1.

To keep track of what this choice does, allow a rival prescription
$t'^2+\lambda|\boldsymbol x'|^2$. It gives
$(1+\lambda)\eta(U,s)^2+\lambda\eta(s,s)$.

## Carry the contributions here

In the weak approximation add the contributions from many small pieces. For
coasting streams let $\rho_j$ be the rest density of the $j$th stream in its own
apparatus. Put

$$
T_{ab}=\sum_j\rho_j U_{ja} U_{jb},\qquad
T=\eta^{ab} T_{ab}=-\sum_j\rho_j.
$$

Lower the indices on each $U$ with $\eta$. Then the sum of our rival squares
times their rest densities is $[(1+\lambda)T_{ab}-\lambda\eta_{ab}T]s^as^b$.

There are two further hypotheses here. Use the same source strength per unit of
rest energy for every stream. Extend the linear prescription to the **whole
conserved energy and momentum flux**, including light and stresses that bind the
material. A collection of freely passing particles alone cannot represent the
tension in a wall. See [binding](../strength/bound_sources.md) and
[which arrays can be made from streams](../galaxies/streams.md).

Use the
[spherical response](../../rules/how_the_change_spreads.md#what-acts-on-the-present-reading)
for each component. In the smooth description put

$$
(\mathcal P f)(t,\boldsymbol x)=
\int\frac{f(t-r,\boldsymbol y)}{r}\,d^3y,\qquad
r=|\boldsymbol x-\boldsymbol y|,\qquad
(\partial_t^2-\Delta)\mathcal P f=4\pi f.
$$

This is the response to a history with no extra incoming wave. The integral can
also be obtained by adding the responses to successive starts and stops. We have
put the factor from the area of a unit sphere into the convention for the
source. Going from samples on marks to general smooth histories is an extension.
Samples alone don't determine a history between marks.

Call the new allowance $D=-g_{ab}s^as^b$ where $g=\eta+h$. Our proposed Rule
with the rival still included reads

$$
\boxed{h_{ab}=2\chi\,\mathcal P
\big[(1+\lambda)T_{ab}-\lambda\eta_{ab}T\big].}
$$

$\chi$ converts the chosen energy unit into a source length. For a stationary
source of negligible pressure, $h_{00}=2W$ and $h_{ij}=2\lambda W\delta_{ij}$
with $W=\chi\mathcal P T_{00}$. For moving material the three time-space entries
at $\lambda=1$ are $h_{0i}=-4\chi\mathcal P T^{0i}$. And
$h_{00}=2\chi\mathcal P(T_{00}+T_{11}+T_{22}+T_{33})$. This is where pressure
enters.

## Where does the body go?

Carry on a free step by a local midpoint comparison. Pick labels at an event for
which $g$ has its usual uniform value $\eta$ and the first spatial and temporal
changes of all its entries vanish there. In these labels repeat the previous
step. This is a physical prescription for free motion.

To see how to do it, first move the event to the origin. Try a change of labels
$y^a=x^a+C^a_{bc}x^bx^c/2$, with $C$ symmetric in $b,c$. The vanishing first
changes in the new labels require
$\partial_c g_{ab}=g_{ad}C^d_{bc}+g_{bd}C^d_{ac}$ at the origin. Add two
permutations and subtract the third. We get

$$
C^a_{bc}=\frac12g^{ad}
(\partial_b g_{dc}+\partial_c g_{db}-\partial_d g_{bc}).
$$

A final constant linear change brings the value of $g$ itself to $\eta$.
Repeating in these local labels gives $\ddot x^a=-C^a_{bc}\dot x^b\dot x^c$ in
the smooth limit with a uniformly advanced local path parameter. Using the
external mark as parameter generally adds a term parallel to the step. At
release from rest the spatial part of that term vanishes. In a steady weak field

$$
\frac{d^2x^i}{dt^2}=-C^i_{00}=\frac12\partial_i h_{00}=\partial_i W
$$

to first order. This calculation fixes why we called the first reduction $2W$.
The same local construction with $D=0$ gives the path of a flash.

## Which way does the wave stretch?

Consider a disturbance emitted in direction $z$. Far away its leading variation
is a function of $t-z$. At a nonzero frequency take the corresponding components
of the source in the radiation integral. Conservation $\partial_a T^{ab}=0$
gives $T_{0b}+T_{zb}=0$ there. In particular $T_{zz}=T_{00}$ and
$T=T_{xx}+T_{yy}$.

In the relative acceleration between nearby probes the mixed longitudinal
components involve $h_{0i}+h_{zi}$ for $i=x,y$ and the longitudinal one involves
$h_{00}+2h_{0z}+h_{zz}$. Each vanishes for the radiated part. In the transverse
plane the sum of the diagonal entries is proportional to

$$
(1+\lambda)(T_{xx}+T_{yy})-2\lambda T
=(1-\lambda)(T_{xx}+T_{yy}).
$$

Our whole square, $\lambda=1$, cancels this too. The two entries left are the
difference of the transverse stretches and the shear. These are what the
[three stations](../waves/three_receivers.md#how-the-cancellation-works) tested.
That experiment discriminates among pure patterns. It doesn't rule out every
small admixture of another pattern. A separate homogeneous solution with
arbitrary starting data would also require constraints.

## Recognize the equation

Set $\lambda=1$ and subtract half the trace times $\eta$ from $h$. Direct
substitution gives

$$
\bar h_{ab}=4\chi\mathcal P T_{ab},\qquad
\partial^a\bar h_{ab}=0,\qquad
(\partial_t^2-\Delta)\bar h_{ab}=16\pi\chi T_{ab}.
$$

This is the linearized Einstein equation in harmonic coordinates with retarded
boundary conditions. The trace subtraction is a useful way to recognize it after
working out the source's ordinary squared distance. There is a
[second test of the weight and a possible continuation](small_squares.md) that
uses little squares of rulers.

[The equation from six readings](../propagation/six_readings.md) ·
[Energy carried away](../waves/wave_power.md) ·
[Source checks](../verification.md#the-whole-step)
