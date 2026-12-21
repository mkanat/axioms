# How much motion does a wave carry away?

[Gravity](../../README.md) · [Gravitational waves](README.md)

[What the wave changes](../field/the_whole_step.md) ·
[How strong was the signal?](strength_of_a_wave.md)

Two stars go around one another. They disturb distant apparatus. In the
[recording of GW170817](../early_orbits/two_doublings.md) we can hear the pitch
rise as the stars get closer. Is the wave strong enough to account for the
motion the stars lost?

This question has a useful feature. If we make the wave stronger, we usually
also make the pitch rise faster. We can compare **one to the other** without
first deciding how many Entities are in a star.

## The work done by changing the comparison

Use the [weak equation](../field/the_whole_step.md#recognize-the-equation) with
the whole squared distance. In units where the signal speed is one,

$$
(\partial_t^2-\Delta)\bar h_{ab}=16\pi\chi T_{ab},\qquad
\bar h_{ab}=h_{ab}-\tfrac12\eta_{ab}h^c{}_c.
$$

What work does a change in $h$ do? One way to see the normalization is to use
the
[energy of a moving mechanism](../field/ten_velocities.md#which-step-follows-which).
Its action for a small step $s$ is $-b\sqrt{-g(s,s)}$. Varying the comparison at
fixed step gives $b\,\delta g(s,s)/(2\sqrt{-g(s,s)})$. At fixed momentum the
change of the Hamiltonian has the opposite sign. Sum over the mechanisms. Assume
the same work relation holds for stresses. The rate of change of matter energy
due to the comparison is then, to leading order,

$$
-\frac12\int T^{ab}\dot h_{ab}\,d^3x.
$$

Multiply the wave equation by $\dot h^{ab}/(32\pi\chi)$, sum the indices and
integrate over a ball. Integrate the spatial second derivative by parts. The
volume terms on the left are total time derivatives since trace subtraction is
symmetric under contraction. For steady periodic emission their averages vanish.
For slow orbital changes we average over many turns short compared with the time
for the orbit to shrink.

On a distant sphere of radius $R$, an outgoing wave has
$\partial_R\bar h=-\dot{\bar h}+O(R^{-2})$. The surviving surface term gives the
outward power

$$
P=\frac{R^2}{32\pi\chi}\int
\left\langle\dot h^{\mathrm{TT}}_{ij}\dot h^{\mathrm{TT}}_{ij}\right\rangle
\,d\Omega .
$$

TT means keep only the two
[transverse changes of shape](../field/the_whole_step.md#which-way-does-the-wave-stretch).
In the contraction $\dot{\bar h}_{ab}\dot h^{ab}$ the time and longitudinal
terms cancel by the wave constraints. Both off-diagonal entries count. This is
the usual flux. Compare [Balbus](https://arxiv.org/abs/1604.05974).

## From a source to those two changes

Keep the leading approximation for a slowly moving, compact system. Its size
should be small compared with a wavelength. In evaluating the delayed integral
we can then use the same emission date across the source to leading order.
Conservation integrated by parts twice gives

$$
I_{ij}=\int x_i x_j T^{00}\,d^3x,\qquad
\ddot I_{ij}=2\int T^{ij}\,d^3x,\qquad
h^{\mathrm{TT}}_{ij}=\frac{2\chi}{R}\ddot I^{\mathrm{TT}}_{ij}(t-R).
$$

For the first derivative move the divergence onto $x_i x_j$ to get the integral
of $x_i T^{0j}+x_j T^{0i}$. For the second derivative use momentum conservation.
The boundary terms must be negligible.

**An orbit is a bound system.** Two accelerating particles by themselves don't
have conserved momentum flux locally. We require a conserved effective source
including the binding field and its stresses. At this order we use the matter
energy alone for the dominant term in $I$. We also assume that radiation
accounts for the secular loss of orbital energy. We haven't built a finite
update of the binding stresses from the time paper.

Remove one third of the spatial trace from $I$ to get $Q$. Put $S=\dddot Q$ and
let $n$ be a unit direction. Projecting into the plane perpendicular to $n$ and
subtracting half its two-dimensional trace gives

$$
|S^{\mathrm{TT}}|^2
=|S|^2-2|Sn|^2+\tfrac12(n^{\mathsf T}Sn)^2.
$$

Use the
[spherical averages](../propagation/how_the_change_spreads.md#count-fourth-powers).
The mean of $n_1^2$ is $1/3$, of $n_1^4$ is $1/5$ and of $n_1^2 n_2^2$ is
$1/15$. Diagonalizing $S$ gives the last two averages in the formula as
$|S|^2/3$ and $2|S|^2/15$ before their multipliers. This leaves $2|S|^2/5$.
Combining the factors gives the familiar quadrupole law

$$
\boxed{P=\frac{\chi}{5}\left\langle|\dddot Q|^2\right\rangle .}
$$

## What can we test without choosing a radial pull?

Let the separation be $r$, the orbital angular speed $\omega=\pi f$, the reduced
inertia $\mu$ and the distance $D$. The wave repeats twice in a turn. The
varying entries of $Q$ in the orbital plane have amplitude $\mu r^2/2$ and
angular frequency $2\omega$. Define $h$ as the amplitude of one of the two
strains viewed from the pole of the orbit, and $J$ as the orbital angular
momentum. Then

$$
h=\frac{4\chi\mu r^2\omega^2}{D}
=\frac{4\chi\omega J}{D},\qquad
P=\frac{32}{5}\chi\mu^2r^4\omega^6
=\frac{2D^2\omega^2h^2}{5\chi}.
$$

Suppose the pair stays on a sequence of nearly circular orbits. For kinetic
energy $\mu r^2\omega^2/2$ and a time-independent central potential $V(r)$,
circular balance says $V'(r)=\mu r\omega^2$. Differentiate the energy along the
sequence. We get $dE=\omega\,dJ$, whatever the radial force law. Consequently
$\dot J=-P/\omega$. Now eliminate $J$.

$$
\boxed{\frac{d}{dt}\left(\frac{f}{h}\right)
=\frac{8\pi^2 D}{5} f^3.}
$$

In other words, plot the pitch divided by the strain against the accumulated
cube of the pitch. **It should be a straight line.** Its slope gives the
distance. Its intercept is allowed to depend on the initial state.

There is no $\chi$ and there are no masses in this equation. Even changing a
common radiation coupling in the amplitude and flux together can leave the test
unchanged. What this tests is the relation between emission, loss of motion and
the response of the instruments. Other ways for angular momentum to leave, other
modes of radiation, or corrections to $J=\mu r^2\omega$ can spoil it.

## What does the inverse square add?

Use $r^3\omega^2=\chi(b_1+b_2)$, where $\mu=b_1b_2/(b_1+b_2)$. Then
$J\propto f^{-1/3}$. Instead of fitting the intercept we can predict the
amplitude from the local slope of the pitch.

$$
\boxed{h=\frac{5}{24\pi^2 D}\frac{\dot f}{f^3}.}
$$

For comparison, writing $\mathcal T=\chi\mu^{3/5}(b_1+b_2)^{2/5}$ gives the
usual leading expressions

$$
\dot f=\frac{96}{5}\pi^{8/3}\mathcal T^{5/3}f^{11/3},\qquad
h=\frac{4\mathcal T^{5/3}(\pi f)^{2/3}}{D}.
$$

A constant overall redshift stretches observed intervals by $1+z$. Using the
usual propagation in an expanding background, replace $\mathcal T$ by
$(1+z)\mathcal T$ and $D$ by the luminosity distance. The replacement cancels
out of the same two tests with frequencies measured here. This assumes the usual
transport of amplitude to us. A different attenuation law would change the
distance we infer.

These are leading equations. The
[two doublings](../early_orbits/two_doublings.md) already show why we should be
wary of predicting the precise phase of the signal with just a first
approximation. For the amplitude check we will use the pitch **measured in the
recording**.

[Comparison with GW170817](strength_of_a_wave.md) ·
[Algebra](../checks/whole_step.md) ·
[Sources](../verification.md#the-whole-step)
