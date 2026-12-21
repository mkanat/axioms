# Empty space at every mark

[Gravity](../../README.md) · [What changes when it arrives?](README.md)

[One moving step](../propagation/one_moving_step.md) ·
[The spatial pattern](../propagation/twice_the_track.md)

Can the same Rule that carries the change keep the
[three little squares](small_squares.md) balanced in empty space? Try to require
this at the marks themselves.

Start with a body that moves in a straight line. For the moment we won't assume
how the size of its contribution changes with its speed. We won't even need to
put a working timepiece on it.

## One coasting body

The [layers](../propagation/twice_the_track.md#draw-the-answer) of a long
straight history fit together. Well behind the first front their common density,
multiplied by $4\pi$, is

$$
Y=\frac1{\sqrt{w_\parallel^2+c|\boldsymbol w_\perp|^2}},
\qquad c=1-|\boldsymbol v|^2.
$$

Here $\boldsymbol w$ is separation from the body's current position, resolved
along and across its velocity $\boldsymbol v$. Use the signal speed as one.

We need to say what this response changes in the spatial measurements. Assume
the body has no preferred direction of its own and each component uses this same
pattern. For the symmetric array $h_{ij}$ giving the change of **squared**
lengths, the most general weights with symmetry around the line of motion are

$$
h_{ij}=(A\delta_{ij}+B v_i v_j)Y.
$$

There are just two weights because the two transverse directions are alike. Here
$A,B$ are coefficients of the spatial comparison, independent of position. The
two end patterns in the preceding note are already fixed.

Twice the sum of the small-square discrepancies is
$L=\partial_i\partial_j h_{ij}-\nabla^2 h_{ii}$, to first order. Substitute.

$$
L=B(\boldsymbol v\cdot\nabla)^2Y-(2A+B|\boldsymbol v|^2)\nabla^2Y .
$$

Off the body, $(\boldsymbol v\cdot\nabla)^2Y=\nabla^2Y$. To check, stretch both
transverse coordinates by $\sqrt c$. Then $Y$ is an ordinary reciprocal radius
and its three second derivatives in the stretched drawing sum to zero. On the
line of motion at distance $d>0$ we have $\nabla^2Y=2|\boldsymbol v|^2/d^3$. For
**any nonzero speed**, cancellation in empty space now requires

$$
\boxed{2A=B(1-|\boldsymbol v|^2).}
$$

This is already enough to choose the [whole square](two_squares.md). In the
earlier notation the two weights from a trial $t'^2+\lambda|\boldsymbol x'|^2$
in the body's drawing are $A=2e\lambda c$, $B=2e(1+\lambda)$ with $e=M/\sqrt c$.
Substitution gives $2\lambda=1+\lambda$. A stationary source alone, examined
only in its own drawing, would miss this test.

From here we can take a different route. Leave $B=4e$ **unknown** as a function
of speed and material. The four is a convention for naming it. At zero speed use
the continuous isotropic extension $A=2e$. The result is

$$
\boxed{h_{ij}=2e(c\delta_{ij}+2v_i v_j)Y.}
$$

The next argument uses only this spatial result. No energy or momentum
conservation has been assumed.

## The two ends of a step

Take one segment from the origin to $\boldsymbol v$, begun $m$ marks ago. Use
the same spatial coefficients on its layer. Let $H_m$ be the pattern _before_
multiplying by $4\pi$, tested on $\exp(\boldsymbol k\cdot\boldsymbol x)$ as in
[the preceding calculation](../propagation/twice_the_track.md#draw-the-answer).
On this test each spatial derivative contributes $-k_i$ by integration by parts.
Put $a=\boldsymbol k\cdot\boldsymbol v$ and $q=|\boldsymbol k|$.

Under the test, the contribution of the whole layer to $L/(16\pi)$ is

$$
\begin{aligned}
e(a^2-q^2) H_m
&=e\left[e^a(C_{m-1}+aK_{m-1})-(C_m+aK_m)\right].
\end{aligned}
$$

The equality is the formula for $H_m$ with the sign reversed. It says something
very simple. **Only the two ends survive.** Each end contributes a sphere with
the age and position of that end. The factor $e^a$ moves the second sphere from
the origin to the finish. The signs are opposite.

At a shared endpoint of age $j$ use coordinates centered there. Add the finishes
of all tracks arriving at the point and subtract the starts of all tracks
leaving. The result from that join is

$$
C_j\,\delta e+K_j\,\boldsymbol k\cdot\delta\boldsymbol p ,
$$

where $\delta e$ is the sum of incoming $e$ minus the sum of outgoing $e$, and
$\delta\boldsymbol p$ is the corresponding difference for $e\boldsymbol v$.

## Could a bad join go unnoticed?

Suppose the join is isolated. No other disturbance compensates for it and the
sphere it sends out passes through empty space. We apply the vacuum Rule even to
a sharp front by testing it against smooth spatial weights. The two patterns
$K_j$ and $C_j$ are supported on the sphere and include a radial derivative in
the case of $C_j$. An ordinary pointwise test away from the front would overlook
them.

- Add up the result on that sphere. At $\boldsymbol k=0$ we get $\delta e$.
- Weight by each spatial position in turn. The three first powers together give
  $j\,\delta\boldsymbol p$, since $C_j$ has no first power and $K_j$ starts with
  $j$.

For any positive age these tests require

$$
\boxed{\delta e=0,\qquad\delta\boldsymbol p=0.}
$$

Conversely those two equalities cancel the entire contribution at **every**
subsequent mark, for all the powers at once. This is the same balance we found
from [the distant views of a collision](one_collision.md).

At the present end $C_0=1$ and $K_0=0$. We are left just with $e$ at the body's
actual position. Thus for the spatial comparison the result is

$$
\boxed{L_n=16\pi\sum_i e_i\,\delta_{\boldsymbol x_i(n)}.}
$$

This last $\delta$ denotes a unit point mass. The equation presumes balanced
past joins and compatible initial data. Simply starting a source from nothing
would leave an extra expanding sphere. We can also compare two histories that
agree up to a collision, so that all earlier contributions subtract out.

## What have we used?

We used straight recorded steps, adding weak contributions, the
[doubling test](../propagation/twice_the_track.md), one common pattern with
coefficients depending only on a body's state, and cancellation of the spatial
discrepancies throughout empty space. We used no differential equation in time.
We did take spatial derivatives in the drawing and require the cancellation
through a wavefront. A finite set of actual square measurements would test only
part of that requirement.

This gives a particular answer to the problem of keeping constraints true when
advancing a calculation by steps. See
[Di Bartolo, Gambini and Pullin](https://arxiv.org/abs/gr-qc/0404052) and
[Meier](https://arxiv.org/abs/astro-ph/0312052) for other treatments of that
problem. Our argument covers the linear spatial constraint for these tracks. It
doesn't supply a nonlinear update for interacting fields.

[How does $e$ change with speed?](fast_source.md) ·
[Balanced and unbalanced checks](../checks/track.md)
