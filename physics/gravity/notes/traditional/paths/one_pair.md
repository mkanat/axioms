# Can two Collections share one phase?

> **[Traditional physics and experiments](../README.md)** · A shared phase and
> the relation between phase, energy and force are extra inputs.

[Gravity](../../../README.md) ·
[Matter on different paths](../../topics/paths.md)

_Research notes, December 21, 2026_

[The lead balls](which_source.md) ·
[What a falling atom remembers](joining_paths.md) ·
[What can separate messages do?](two_messages.md)

Take two Collections, A and B. Give each a choice of two paths, 0 and 1. First
hold B on one of its paths and let A take both of its paths. Bring A's paths
together. Read off how far its interference pattern shifted. Do the same with B
held on the other path. Then switch their jobs.

**Do we need four measurements?** Try keeping just one phase for each joint
history. That gives us a prediction for the fourth reading from the other three.

$$
\begin{array}{c|cc|c}
 &B_0&B_1&\text{shift of B}\\\hline
 A_0&\theta_{00}&\theta_{01}&B_0'=\theta_{01}-\theta_{00}\\
 A_1&\theta_{10}&\theta_{11}&B_1'=\theta_{11}-\theta_{10}\\\hline
 \text{shift of A}&A_0'=\theta_{10}-\theta_{00}
 &A_1'=\theta_{11}-\theta_{01}&
\end{array}
$$

Use the same apparatus every time. Holding a path fixed has to mean selecting
the corresponding row or column of the same table. Additional changes to the
apparatus that depend jointly on the two choices would spoil the test.

Subtract the two vertical differences. Then subtract the two horizontal
differences. Either way we get

$$
A_1'-A_0'=B_1'-B_0'
=\theta_{11}-\theta_{01}-\theta_{10}+\theta_{00}
=\Omega.
$$

This works modulo whole turns. It works backwards too. Choose any starting angle
for the upper left. The top and left readings give the next two entries. The two
routes to the last corner agree exactly when this equation holds.

## How much does either body contribute?

For a first test keep each pair at nearly constant separation $r_{ij}$ for $T$
ticks. Allow plenty of time for a change at either body to reach the other.
Consider just the part of the phase proportional to the holding time.

Use a signal gap for distance. Let $M_A$ be the strength with which A produces
an [inverse-square pull](../../rules/three_marks.md). Let $b_A$ be its
[rest phase in radians per tick](../strength/source_strength.md). We infer the
latter from the body's inertia and the rule relating momentum to wavelength.
These are two different measurements. Neither requires treating an atom as one
Entity.

With B fixed, the [path Rule](path_calculation.md) gives A an extra
$b_A M_B T/r_{ij}$ radians. What we actually read is a difference. Terms
depending just on A disappear when we then change B. Put

$$
H=T\left(\frac1{r_{11}}-\frac1{r_{01}}-\frac1{r_{10}}+\frac1{r_{00}}\right).
$$

The two routes give $b_A M_B H$ and $b_B M_A H$. Choose distances with $H\ne0$
and follow the readings from small shifts to keep track of whole turns. The
price of a single table is

$$
\boxed{\frac{M_A}{b_A}=\frac{M_B}{b_B}=\chi.}
$$

The equality extends through any chain of such comparisons. This gives a second
route to [the common strength per unit of inertia](../field/one_collision.md).
That argument used exchanges of motion. Here we have assumed a phase Rule for
**pairs** of paths. The axioms give us neither of those physical Rules.

With the separate contributions of each apparatus set aside, we now have

$$
\boxed{\theta_{ij}=\chi\,b_A b_B\,\frac{T}{r_{ij}}.}
$$

The interaction appears **once**. If we let each body accumulate its phase in
the field of the other and added the two results, we would double the shift even
with one body fixed. The table fixes the coefficient relative to the one-body
measurement. It leaves [the value of $\chi$](../strength/source_strength.md)
open.

## Let both take both paths

This is the setting proposed independently by
[Bose and colleagues](https://doi.org/10.1103/PhysRevLett.119.240401) and
[Marletto and Vedral](https://doi.org/10.1103/PhysRevLett.119.240402). The
equation above agrees with the familiar mutual gravitational phase in their
setting. The four-reading argument explains why we get that equation if we start
with the response to a fixed source and demand one shared record.

Give all four histories equal amplitudes in magnitude. Suppose nothing else
retains information distinguishing them. We can subtract an angle depending on
A's path alone and one depending on B's path alone. Experimentally this means
adjusting the two local phase references. The table of amplitudes becomes

$$
\frac12\begin{pmatrix}1&1\\1&e^{i\Omega}\end{pmatrix}.
$$

If we ignore B, the two ways the pattern of A can shift have equal weight. Its
contrast is $|(1+e^{i\Omega})/2|=|\cos(\Omega/2)|$. The rows fail to be
proportional unless $\Omega$ is a whole turn. In this ideal, pure case that
means the two bodies are entangled. Loss of contrast by itself would be poor
evidence for that conclusion. Ordinary noise can also wash out the fringes.

## A ratio we can predict without the strength

Give the paths of each body a separation $x$ along the line between the two
bodies. Corresponding paths are $d$ apart, the other two gaps are $d-x$ and
$d+x$. With $d>x$,

$$
\Omega(d)=-\frac{2\chi b_A b_B T x^2}{d(d^2-x^2)}.
$$

Use $x=250$ micrometers. Change $d$ from 450 to 700 micrometers, keeping the
masses, $x$ and holding time fixed. **The phase difference should drop to $4/19$
of its earlier value.** Change $T$ instead and it should grow in direct
proportion. One can compare slopes against holding time to remove fixed
contributions from splitting and rejoining the paths.

For a sense of size, take exactly $10^{-14}$ kg on each side and a 2.5 second
hold, close to the example in the
[Bose proposal](https://arxiv.org/abs/1707.06050). Using measured $G$ to set the
scale gives $-0.314$ and $-0.0661$ radians. These are
[our calculations](../checks/pair.md) for the constant gaps alone. Other forces
between the objects have to be controlled. We have no measured value of this
ratio in a coherent two-source experiment.

## Try asking the questions in a different order

Finish reading A before B chooses a path. Let an earlier change of A reach B
during B's experiment. Now there can be an effect from A to B and none from B to
A. Our equation for the two routes to the last corner forbids that.

What failed was the assumption that one angle per pair was enough. The
[traveling record](before_a_reply.md) can still be somewhere else when we read
A.
