# A wave that arrives at one mark

> **[Traditional physics and experiments](../README.md)** · The finite pulse has
> a prescribed action on light and on the relative motion of receivers.

[Gravity](../../../README.md) · [Gravitational waves](../../topics/waves.md)

[Seven falling balls](../field/falling_probes.md) ·
[Derivation](pulse_calculation.md) · [Exact checks](../checks/pulses.md)

Put a receiver at the corner of a square. Put a lamp at each of the two
neighboring corners. Let all three float freely. Before anything happens, either
lamp's flash takes twelve ticks to reach the receiver.

A wave travels perpendicular to the plane of the square. At the instant it
crosses, both lamps flash. One signal takes **sixteen ticks** to reach the
receiver. How long does the other one take?

Under a particular Rule we can answer this without knowing the strength or
orientation of the wave. Multiply the two durations. We should get the square of
the old duration.

$$
16\times T=12^2,\qquad T=9.
$$

This is a thought experiment. We chose the numbers so that all three arrivals
fall on marks. Twelve ticks needn't correspond to any working lamp. The
surprising part is that there's a case where we can go all the way from the
previous arrangement to the first arrival using **only finite comparisons**.

## What changes when the wave arrives?

Imagine a cloud of freely floating beads. Look along the direction of the wave.
Pick one bead as the center. Take two steps from it, one to the right and one
up. Call their directions $x$ and $y$.

In the [drawing](../field/ten_velocities.md) leave every bead where it was. What
changes are the comparisons used by physical instruments. Imagine drawing the
same arrows a second time, now at the lengths and angles reported by a local
observer's material rulers. Call this second pair of arrows the columns of $P$.
Initially they are the usual unit arrows, $P=I$. At a particular front the
**change of step** of each of the second arrows $X$ is

$$
\boxed{\Delta X_{\mathrm{step}}=KX,\qquad
K=\begin{pmatrix}a&b\\ b&-a\end{pmatrix}.}
$$

If $b=0$, a stretch to the right comes with an equal fractional squeeze upwards.
If $a=0$, the same thing happens along the diagonals. Any combination of the two
does this in some pair of perpendicular directions. The two numbers are the
incoming wave's state. The [empty-space equation](pulse_calculation.md) explains
the opposite signs, once we choose a plane wave and the proposed comparison of
steps.

An arrow doesn't jump across the front. Its **next step** differs from the old
one. Number the successive fronts $j$. A missing wave at any mark means $K_j=0$.
Carry the front forward one reference gap per tick. At each station,

$$
\boxed{P_{j+1}=P_j+(P_j-P_{j-1})+K_j P_j.}
$$

That first difference is exactly the step we'd have repeated. The new term turns
the step of one end of an arrow relative to the other. No experimenter has to
decide where "the surface of space" went.

## Why nine?

Start both lamps by sending a flash from the receiver twelve ticks earlier. They
**broadcast** a reply as soon as it reaches them. A return ray can have a
component along the direction of the wave. An ordinary flat mirror facing the
receiver can miss it.

Call the old travel duration $L$. Write $k$ for the component of $Ke$ along the
first arm's unit direction $e$. The component along the perpendicular arm is
$-k$. Take one front at the lamps' reply, with no earlier or later wave during
the experiment. The [light calculation](pulse_calculation.md#the-two-lamps)
gives the two return durations $U,V$,

$$
U^2=L^2(1+kU),\qquad V^2=L^2(1-kV).
$$

Divide by $U$ and $V$ respectively and add. We get $U+V=L^2(1/U+1/V)$. Thus

$$
\boxed{UV=L^2,\qquad U-V=L^2 k.}
$$

The product is a prediction. The difference measures one component of the wave.
In our example $k=7/144$ per tick. A second square turned partway round could
measure the other component. The construction stops before the beads focus, when
one of the two independent ruler directions would disappear.

Can we tell exactly when the wave passed? Even here the answer is **no**. Align
the arms with the directions of stretch and squeeze. A front one tick after the
replies, with strength $7/120$, gives the same sixteen and nine. The product
survives this delay for aligned arms. A second front during the flight can move
the product either way.

## Can the next front undo the first?

Take the first front $K$. Wait $m$ ticks. The arrows now read $I+mK$. Apply
$-K$. Their new step is

$$
K-K(I+mK)=-mK^2=-m(a^2+b^2)I.
$$

**Both directions are coming together.** The second front acts on the changed
arrows. The residual is proportional to the square of the length of the pair
$(a,b)$. This is an instance of the ordinary sum of two squares. It follows from
doing the two changes in order.

There is a stronger result. In this example, no sequence of later plane fronts
in empty space can return the initially resting cloud to rest before a focus.
The [calculation](pulse_calculation.md#why-we-cant-put-the-cloud-back-at-rest)
also shows how to check a whole history by watching how far the flashes reach.

## How much of this is gravity?

These are exact solutions in a restricted part of the
[proposed smooth theory](../field/ten_velocities.md), the plane waves of general
relativity. They give a finite Rule for rational incoming fronts, local
comparisons and the arrival of signals at marked receivers. They don't tell us
which fronts a binary produces. We have supplied the incoming wave, left out the
gravity of the devices and used an idealization in which the wave is the same
across the apparatus.

The [marked experiment](pulse_calculation.md#what-the-observer-can-do) uses
neither a measured gravitational strength nor a smallest distance. We can insert
any number of marks inside one straight stretch without altering the observable
result. It cannot tell us the duration of a fundamental tick.

We can test a consequence that survives in weak, extended waves. There are two
independent transverse changes. Three differently oriented detectors listening
to the same source can check whether two suffice.

[What three detectors saw](three_receivers.md) ·
[The light and wave equations](pulse_calculation.md) ·
[Arithmetic and counterexamples](../checks/pulses.md) ·
[Source checks](../verification.md#plane-waves-and-flashes)
