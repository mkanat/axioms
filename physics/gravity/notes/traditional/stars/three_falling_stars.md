# Three falling stars

> **[Traditional physics and experiments](../README.md)** · The comparison uses
> orbital dynamics and timing observations of a triple system.

[Gravity](../../../README.md) · [Light, stars and orbits](../../topics/stars.md)

[What counts inside a star?](../strength/bound_sources.md) ·
[Calculation by hand](triple_frequencies.md) ·
[Reproduce the fits](../checks/triple.md)

The pulsar PSR J0337+1715 and a white dwarf orbit one another every 1.63 days.
Together they orbit another white dwarf every 327 days. We receive a pulse for
each turn of the neutron star. If the two inner stars fell differently toward
the outer one, **which pulses would arrive late?**

This is a good test of a Rule for Collections. The neutron star holds itself
together so tightly that its gravitational binding amounts to roughly a tenth of
its mass. The inner white dwarf is bound much more weakly.
[Archibald et al.](https://arxiv.org/abs/1807.02059) ·
[Optical observations of the white dwarf](https://arxiv.org/abs/1402.0407)

## A signal every 19.6 hours

Measure the phase of each orbit from where its motion first takes the pulsar
away from us across the plane of the sky. Double the inner phase and subtract
the outer one. A small difference in fall would produce a sine of this
combination. It repeats more often than the inner orbit does.

Let $\Delta$ be the fractional excess attraction between the pulsar and a white
dwarf compared with that between two white dwarfs. A first calculation using
circular orbits gives **34 nanoseconds per part per million** of $\Delta$. The
more complete timing calculation of
[Archibald and colleagues](https://arxiv.org/abs/1807.02059) gives about 30
nanoseconds after fitting the other parameters.

Now look at the 12,474 pulse arrivals in the
[public Nançay observations](https://doi.org/10.5281/zenodo.13899771). We find a
sine with an amplitude of nearly **12 microseconds** at that frequency. That's
about 350 times the effect we just discussed.

What else could put a signal there?

## One star is sometimes closer

The two falling stars occupy **different places**. At one point in the inner
orbit the white dwarf is between the pulsar and the outer star. Half an orbit
later the pulsar is in between. And the white dwarf travels a much bigger circle
around the pair's center than the pulsar does.

Compare the pulls at both positions. The first change of the pull across the
pair produces a signal at three inner frequencies less twice the outer. The
**second** change produces a signal at the very frequency we wanted for the test
of equal fall. This is the same distinction between gradient and change of
gradient measured with
[three falling clouds](../laboratory/reading_the_cylinders.md).

Here are the signed amplitudes. The first column of numbers uses the inverse
square, nearly circular orbits and the optical mass ratio. It uses no value of
$G$ and no distance to the triple. The last column comes from a fit which allows
each sine and cosine its own amplitude.

| Combination                        | Predicted sine |        Measured sine |
| ---------------------------------- | -------------: | -------------------: |
| Twice inner less outer             |    $-11.80$ µs | $-11.859\pm0.025$ µs |
| Three times inner less twice outer |    $+1.154$ µs |  $+1.101\pm0.024$ µs |

![At both orbital combinations the measured timing variations nearly follow the circular predictions. The first oscillation is ten times larger than the second.](../../figures/pulsar_tones.svg)

The plot shows the delay after subtracting the other fitted terms. Its panels
have different vertical scales. Moving the optical mass ratio by one reported
error changes the predictions by about 0.06 and 0.01 µs. Neither that
uncertainty nor errors from using circles are included in the measurement
column.

We used the authors' corrections to the solar system barycenter. To identify
which rotation we were observing, we integrated the three orbits from their
published starting conditions, included the response of the spinning mechanism
and followed the signal to reception. The last pulse was 94,471,261,615 turns
after the first. The largest discrepancy from a whole number of turns was 0.009
turn. We then kept just those integer labels from the integration, used the
reference spin and spin derivative, and fitted the arrival variations.
Increasing the fit from 171 to 232 coefficients moves the two measured sines to
$-11.853$ and $+1.101$ µs.

That gives us a check on the shape and magnitude of the effect. We wouldn't use
the small difference between a circular estimate and the measurements as
evidence for unequal fall. The [same approximation](triple_frequencies.md)
misses another signal appreciably.

## How much room is there for unequal fall?

Go back to the integration. If we give the pulsar a little extra attraction,
some of the difference in the pulse arrivals can be imitated by changing the
starting orbits or the inferred masses. Take out all the changes that can be
imitated in that way, also allowing for spin, position on the sky, radio
dispersion and slow variation in the signal. Test the part that's left.

Our linear calculation around the published equal-fall solution gives

$$
\Delta=(0.79\pm0.75)\times10^{-6}.
$$

The two parts of the record, divided 1,500 days after the reference epoch, give
$1.36\pm1.06$ and $0.44\pm1.02$ in the same units. At the second frequency in
the plot, allowing the ordinary parameters to adjust leaves a discrepancy of
$-37\pm25$ nanoseconds. It is $-53\pm36$ in the earlier part and $-19\pm33$ in
the later one. There is no compelling signal of a failure in these comparisons.

The errors here allow measurements on the same observing date to move together.
They are local estimates. They don't include all possible systematic effects.
Two issues matter for interpreting the fit. We also checked the published
limits.

- The 12,474 arrivals contain only 3,150 groups observed at distinct times. Most
  groups have four radio frequencies. Even differences **within** these groups
  give a weighted sum of squares of 11,120 for 9,324 differences. A common
  gravitational change would drop out. Treating all the reported errors as exact
  independent noise would give a poor fit.
- The model called PL3 in the [paper](https://arxiv.org/abs/2411.10066) has
  three fitted phases. The released routine also produces a fourth sine with
  fixed phase zero for this parameter file. Including it reduces the scatter of
  our residuals about the released residuals from 60 to 16 nanoseconds. Omitting
  it and refitting locally gives 0.787 in place of 0.789 parts per million. That
  small change concerns the fall test. We haven't redone the authors' comparison
  of slow-signal models.
- The authors' full fits allow either slow radio timing noise or an additional
  orbiting body. We get 95th percentiles of $|\Delta|$ of **2.29 and 1.46 parts
  per million**, respectively, directly from the released samples. We use these
  published constraints when testing
  [what belongs in a body's weight](../strength/bound_sources.md).

## Try changing the power of distance

Replace the leading pull by the same pull times $(r/r_0)^{-\epsilon}$. The
exponent is now $2+\epsilon$. Calculate how much each arrival varies with
$\epsilon$ at zero. Keep the first correction to the orbital motion, the pulsar
mechanism and the light Rule fixed for the first test.

| Changes allowed in addition to ordinary fit parameters                                            | $\epsilon$ in parts per billion | $\Delta$ in parts per million |
| ------------------------------------------------------------------------------------------------- | ------------------------------: | ----------------------------: |
| Power alone                                                                                       |                      $+19\pm20$ |                 Fixed at zero |
| Power, unequal fall and size of the first orbital correction                                      |                       $-7\pm27$ |                $+0.84\pm0.75$ |
| Also vary the kinetic and potential terms in the pulsar mechanism and the logarithmic radio delay |                      $-52\pm47$ |                $+0.93\pm0.75$ |

These numbers are our **local sensitivities** over the range of separations in
this triple. Several effects can imitate each other. In particular the orbital
correction and the kinetic term in the pulsar mechanism become poorly separated.
This is no global fit to an alternative theory. The inverse square and equal
fall survive.

[Derivation](triple_frequencies.md) ·
[Integration and fits](../checks/triple.md) ·
[Source checks](../verification.md#binding-and-three-falling-stars)
