# Which experiments tell the eight Rules apart?

[Gravity](../../README.md) · [Early Rules of attraction](README.md) ·
[What failed](../README.md#what-we-stopped-pursuing)

_Research notes, December 20, 2026_

[One release](one_release.md) tells eight Rules apart if we can follow two
individual Entities for two ticks. Every experiment below uses Collections and
many ticks. We can still ask some of the same questions.

## Which Rules are we still pursuing?

**Seven miss an orbital measurement under the assumptions below. Screening is
still open.** The
[shield experiment](#does-putting-something-in-the-way-weaken-the-pull) would be
a strong test of a fixed reduction by half. To test the actual screening Rule we
would first have to predict the change in the vibration.

| Rule acting alone                                                                       | What the comparison tells us                                                                                                                                                 |
| --------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Inverse square and present projection                                                   | The [direction of orbital drift](turning_points.md#5-comparison-with-the-double-pulsar) is wrong for the resolved discrete orbits tested.                                    |
| Recorded projection and repeating motion before taking equal shares                     | The [relative rates of orbital decay](#what-can-we-learn-from-orbits) are off by factors of about 26 and 13 respectively in the leading calculation.                         |
| Counting gaps, taking equal shares of the present line and refining earlier comparisons | With at least a trillion ticks per orbit and the inferred shape, [the advance](counting_and_orbits.md) can be at most 9.42 arcseconds per orbit. The timing fit gives 17.03. |

For those seven comparisons we use the published interpretation of the pulse
arrival times and model two compact groups in isolation. A proposal that changes
how a pulse propagates, how the star emits it or how a Collection moves has to
be checked against the timings again. For weak laboratory pulls we can still use
the inverse square as an approximation.

The [next proposal](../early_orbits/orbit_and_shape.md) gives a connection
between the turn of an orbit and its shortening. The Double Pulsar passes that
check. But the [signal from a faster pair](../early_orbits/two_doublings.md)
takes longer to double in frequency than those two terms together permit. We
keep the leading approximation and drop the two terms as a complete Rule. The
[gold-sphere measurement](../strength/ruler_limit.md) rules out using the same
ruler for both roles in that proposal with a Planck tick and distinct material
Entities in each atom.

We also tried keeping the inward pull and
[projecting the leading loss](../early_orbits/projection_test.md) one or more
times. Two projections can reproduce the change of direction in the
[four doublings](../early_orbits/four_doublings.md). No fixed whole number of
these projections reproduces the size of the effect in both bands under the
conditions of that test.

The next proposal
[compares the pair with its own past](../early_orbits/round_trip.md). Its first
two corrections describe much of the observed timing. The full circular
calculation turns down too quickly, and the short expression has trouble
[predicting the frequencies left out of the fit](../early_orbits/predicting_the_signal.md).

## Does putting something in the way weaken the pull?

**This one has been tried.** At ETH Zürich, two rotating tungsten bars made a
titanium beam vibrate. The experimenters put a metal shield between the bars and
the beam. They tried 9 cm of brass and 10 cm of lead. With either shield, the
reported change in the amplitude was less than about **1%** and the phase
changed by less than about half a degree.

[Dual and colleagues reported this at the March 2026 APS meeting](https://meetings-archive.aps.org/smt/2026/vir-h02/2/).
Those figures come from a conference abstract. The
[earlier paper on the apparatus](https://arxiv.org/pdf/2301.01644#page=5)
describes how they measured the bending of the beam and investigated unwanted
vibrations.

Under
[screening](../../../gravity_from_similarity.md#5-let-a-third-body-have-a-say),
a third Entity halves a pair's contribution if it is closer to both members than
they are to each other. Imagine that inserting the shield adds exactly one such
Entity to every pair producing the varying signal, throughout each turn. With an
unchanged linear detector and no other change in the varying pull, **the signal
should fall by 50%.** Two extra for every pair would give a 75% fall. The other
seven Rules leave each source pair's contribution alone when its motion and
history are held fixed. A stationary shield can add its own steady pull.

The reported change is far smaller than either of these predictions. It tests
this common reduction of the signal under the stated assumptions. The actual
Rule counts Entities separately for each pair. Moving the shield can change some
counts more than others. Even a stationary part of the apparatus can have a
varying pull if a rotating bar screens it. To predict the total we would have to
add the signed contributions to the bending of the beam and account for any
change in the mechanical response. A thickness in centimeters doesn't give us
those counts.

## Does the pull grow as the bodies come closer?

[Herbst and colleagues](https://arxiv.org/pdf/2611.08619#page=5) vibrated a gold
sphere toward and away from another. They repeated the measurement at different
distances. The near side of the swing gives the stronger pull.

This poses a problem for [counting gaps](counting_gaps.md) and
[both versions of equal shares](equal_shares.md). While the count stays the
same, each pair contributes a fixed fraction of a line between the two Entities.
The pull then grows as the bodies move **apart**. To explain the sign with rigid
spheres, some pairs must change counts even during the small vibration.
Different pairs can have different counts throughout this argument.

![Fifteen measurements of the response of one gold sphere to the motion of another. The response declines with distance. The inverse-square prediction follows the decline, while a constant response misses it.](../figures/gold_spheres.svg)

_Figure 1._ Our comparison using the points and error bars from Figure 4c of the
November 2026 preprint. Each line gets one overall multiplier. We even allowed
the constant response to have either sign. The
[calculation](../laboratory/gold_spheres.md) uses no value of $G$. It also
explains why the data leave room for a smooth projection.

## How often does the pull repeat?

[Lee and colleagues (2020), Figure 5](https://arxiv.org/pdf/2002.11761#page=4)
measured twists repeating **18, 54 and 120 times per turn** of a patterned
attractor. They corrected for a magnetic contribution. This gives us a test that
works even when the two bodies have complicated shapes.

Hold the detector fixed for the calculation of its driving torque. Each point on
a rigid rotating source traces a circle. Each coordinate is a constant plus a
sine and a cosine of the turn angle. Taking a fixed fraction of the line from a
detector point to a source point preserves that form. So does taking the torque
about a fixed axis and adding all the torques. Using the last position as well
just adds another sinusoid at the same frequency.

So with fixed pair fractions we can get **at most one cycle per turn**. This
tests the two counting proposals, the version that repeats the motion first, and
screening with unchanged counts. We assume uniform rotation and a linear
detector response. Count changes can produce extra frequencies.

[Westphal and colleagues (2021)](https://arxiv.org/pdf/2009.09546#page=2) did
the corresponding experiment on a line. They drove a gold sphere at 12.7 mHz and
resolved a force component at 25.4 mHz. A linear pull can only pass along
frequencies already present in the motion. The
[second harmonic in the motion](https://arxiv.org/pdf/2009.09546#page=14) was
below 0.3% of the fundamental amplitude.

## Does the previous motion matter?

[An and colleagues (2026)](https://www.nature.com/articles/s41467-026-78187-4)
ran a torsion experiment at the same 0.654 mm surface spacing and changed the
turntable speed by a factor of six. At sixteen cycles per turn they measured the
following torque amplitudes, with statistical uncertainties.

| Time per turn | Torque in attonewton meters |
| ------------: | --------------------------: |
|   600 seconds |              $11.16\pm0.27$ |
|  3600 seconds |              $11.41\pm0.46$ |

They saw no clear difference. A Rule using only the present arrangement gives
the same driving torque at each angle. But a delay can shift a signal without
changing its amplitude. For example, for two Entities moving along their line,
the [recorded projection](recorded_positions.md) simply uses the previous
separation. To detect that delay we would want the phase relative to the source
after accounting for the detector. To test [refinement](refining_a_step.md)
separately, we would want two preparations with the same last two positions and
different earlier positions.

## What about the 2015 atom experiment?

[Rosi and colleagues](https://arxiv.org/pdf/1501.01500#page=4) compared **three
probes in one arrangement**. They measured a second phase difference of
$0.5533\pm0.0006$ radians. For equal spacing and identical sampling, a pull that
varies linearly with height gives zero in this comparison. The result tests
curvature in the combined response. The Earth, apparatus and tungsten cylinders
all matter in [interpreting it](../laboratory/atom_experiments.md).

The
[three-Entity screening test](one_release.md#does-a-third-entity-weaken-a-pair)
uses **one probe in three arrangements**. It asks whether moving one companion
changes the contribution of the other. The 2015 result cannot answer that
question on its own.

## What can we learn from orbits?

These are observations of binaries. They give us a much longer record of motion
than a laboratory release. Take the timing fits as measurements of orbital
motion and the bodies as isolated compact groups. Ask whether each Rule can
explain the indicated effect on its own.

| Proposed Rule                                                                                                                                          |                                                Prediction |                                     From the observations |
| ------------------------------------------------------------------------------------------------------------------------------------------------------ | --------------------------------------------------------: | --------------------------------------------------------: |
| Inverse square or present projection, [direction of closest approach](turning_points.md#3-a-bound-at-finite-eccentricity-and-finite-tick-size)         | Backward for resolved discrete orbits in the stated range | Double Pulsar moves forward by 17.03 arcseconds per orbit |
| [Recorded projection](recorded_positions.md#a-test-without-a-time-calibration), period loss of the Double Pulsar divided by Hulse–Taylor's             |                                                     0.020 |                                                     0.521 |
| [Repeat motion first](equal_shares.md#what-if-we-let-the-bodies-continue-their-motion-first), period loss of J1738+0333 divided by the Double Pulsar's |                                                     0.278 |                                                     0.021 |

The first row concerns the discrete update. In the continuous inverse-square
limit the drift vanishes. The last two rows use the leading approximations in
the linked calculations. The numbers come from
[Kramer and colleagues](https://arxiv.org/pdf/2112.06795#page=20) and
[Will, Tables 7 and 8](https://arxiv.org/pdf/1403.7377#page=67), with the
reported corrections to period changes.

These disagreements survive changing a common unit or multiplier. The
[bound for changing counts](counting_and_orbits.md) also uses the Double Pulsar.
We have no observation here of the [two successive pulls](two_changes.md) of a
single Entity.

[Sources and checks](../verification.md#experiments-that-distinguish-the-rules)
