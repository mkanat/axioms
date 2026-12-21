# Can the signal tell us what the orbit loses?

> **[Traditional physics and experiments](../README.md)** · Inferring a loss of
> motion from a signal requires a radiation law and a source model.

[Gravity](../../../README.md) ·
[Early models of orbital decay](../../topics/early_orbits.md) ·
[What failed](../overview.md#what-we-stopped-pursuing)

_Research notes, December 20, 2026_

[Timing alone](sideways_loss.md) can rule out some combinations of inward pull
and sideways loss. Can we separate the two effects?

Try using how **strong** the signal is as well as how often it repeats. There is
a way to compare the loss in two parts of an orbit's history without specifying
the inward pull. The measurement looks difficult.

## Three readings and two intervals

Measure the frequency $f$ and the amplitude $A$ of the strain. Use the envelope
of the oscillation, so that a signal of constant size would give constant $A$
even when the strain itself passes through zero.

1. At three successive times, divide $A$ by $f$ and square the result. Call the
   three numbers $S_1,S_2,S_3$.
2. In each of the two intervals, add up $f^2$ times the duration of each small
   part. Call the totals $I_{12},I_{23}$.
3. Compare the two losses per unit of this sum,

$$
\boxed{
\frac{\overline b_{23}}{\overline b_{12}}
=\frac{S_2-S_3}{S_1-S_2}\frac{I_{12}}{I_{23}}.
}
$$

If the leading loss at each separation applies unchanged, the answer should be
**one**. An answer below one means that the loss relative to that reference has
fallen, on average. The changing signal can still be growing louder.

## Why that works

Keep [the circular approximation](chirp_calculation.md#circular-orbits). Assume
the amplitude of the received signal is proportional to the squared sideways
speed, $A=Cv^2$. This is the leading quadrupole amplitude for a slowly changing
circle. In our drawing, differentiating the squared projections twice multiplies
their varying part by the square of the turning rate times four. We assume a
fixed orientation, propagation and detector response so that $C$ stays constant
in each detector. This extra assumption could fail at exactly the order we want
to measure.

The angular rate is $\omega=\pi\tau f$ in radians per tick. With $L=rv$ and
$v=r\omega$ we have $v^2=L\omega$. Thus

$$
S=\left(\frac{A}{f}\right)^2
=C^2\pi^2\mathcal T^2 J,\qquad
J=\left(\frac{L}{M}\right)^2.
$$

The [loss equation](sideways_loss.md#two-numbers-for-each-orbit) gives

$$
-\dot J=\frac{64\eta}{5\mathcal T}(\pi\mathcal T f)^2 b.
$$

Consequently $S_1-S_2$ is a constant times $\int_1^2 f^2 b\,dt$. Divide by
$I_{12}=\int_1^2 f^2\,dt$ to get the same constant times the average of $b$
weighted by $f^2$. Take the ratio of the two intervals. The amplitude scale, the
two counts, the rulers and the tick duration all cancel. We never had to specify
how the inward pull depends on speed.

## Is the recording good enough?

Here is a test of sensitivity using the
[same 25 to 100 Hz data](chirp_calculation.md#reproducing-the-calculation). Take
the circular radii given by the inward step and use the equal-count scale of
that calculation for illustration. Compare

$$
Z=(1-3u)^{-4/3},\qquad W=Z-4y.
$$

The second choice removes the entire linear term in $Z$. The two choices give
exactly the same timing for any common $b(y)$. For this check we hold the phase
fixed at the smooth fit to the recordings. We are asking whether the amplitude
could tell these two radius functions apart.

At fixed frequency $v^2=y\sqrt Z$. In the Fourier transform the amplitude is
proportional to $f^{-7/6}\sqrt{Z K}$, where $K$ is the
[measured phase curvature after removing the leading power](chirp_calculation.md#getting-the-times-from-the-recordings).
Use $W$ in place of $Z$ for the second choice. Between 25 and 100 Hz the
predicted amplitude ratio $\sqrt{Z/W}$ changes by **2.9%**.

We let each detector have its own overall signal size and phase. Fit the first
waveform to the event. Then fit the second waveform to the first. The part left
over measures how much signal could distinguish the two choices. In units
weighted by detector noise its size was **0.19**.

For comparison, project twelve earlier stretches of detector noise onto that
same difference, normalized to unit size. The sample standard deviation was
**1.00**. Even granting the fitted phase, the recordings give us little power to
tell these two sizes of orbit apart.

This is a sensitivity example. We have no reliable measurement of the two losses
separately from these data. A signal with a changing orientation or a different
emission Rule would require a fresh calculation.

[Run the amplitude check](../checks/GW170817.md#could-the-signal-amplitude-separate-two-orbits-with-the-same-timing)
· [Back to the two doublings](two_doublings.md)
