# What would a full theory of gravity have to explain?

> **[Traditional physics and experiments](README.md)** · These are empirical
> targets. The readings and their resolution limit what a test can establish.

_Research notes, December 20, 2026_

Suppose we set aside every explanation we've heard of what gravity _is_. What
have we actually observed that we would have to be able to produce using our
axioms?

[Gravity from Similarity](../../../gravity_from_similarity.md) gives us
attraction, a way to measure inertia and an example of an orbit. To find out
whether we're describing our universe, we need to go a step further. For
example, if we make the orbit twice as large, **how many ticks does it take to
go around?**

We can start from different principles than Newton or Einstein did. We still
have to explain the measurements that led to their theories, including the
experiments where the two theories give different answers. For each experiment
we should be able to say what the Observer compares, predict the result and
check it against the measurement and its uncertainty.

## What counts as explaining an experiment?

**Require agreement only where the experiment can tell the difference.** Use
this standard for every comparison in these notes, including observations of the
sky.

1. Start with the readings. What varied, what did the instrument actually
   record, and what combination survived subtraction, averaging or fitting?
   Calculate that same combination. If all we have is a result inferred with a
   particular model, say which parts of the inference the new Rule must share
   for the comparison to work.
2. Say what set the scale. Account for calibration, geometry, other sources,
   known backgrounds and their uncertainties. A number fitted to the result can
   help test the **shape** of a prediction. The fitted number itself is still
   unexplained.
3. Ask how much the reading could change. Include the precision of the
   apparatus, shared errors and uncertainty in the calculation. Check the
   readings jointly when the same assumptions or parameters have to work for
   several of them. A collection of small residuals can reveal a pattern that no
   one reading could resolve.
4. Give the narrowest verdict the comparison supports. A clear discrepancy after
   allowing the relevant uncertainties rules out that proposal under those
   conditions. Agreement leaves it possible. If the inputs or precision don't
   separate two Rules, keep both in play for this test. If we cannot yet predict
   the reading, leave the test open.

A mathematical requirement can be stronger than any experiment. For instance,
the exact inverse square fixes the result at every possible separation. A
torsion balance observes particular twists with particular masses. If two Rules
give indistinguishable twists, this experiment gives us no reason to prefer the
one that obeys the inverse square exactly.

Keep a separate question for the axioms. Even when the readings agree, can the
Observer perform the proposed Change in finitely many decisions using what
exists? A proof that an **exact construction** fails can motivate a different
construction. It gives us no experimental exclusion on its own.

### How that changes the tests

The same question comes up in every part of the investigation. **What could we
change in our explanation and still obtain the same readings?**

| Comparison                                                                                         | What survives the measurement                                           | What remains undecided                                                                                     |
| -------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------- |
| [Masses beside the clouds](laboratory/reading_the_cylinders.md)                                    | Combinations of phases averaged over the flights                        | The contribution of the cylinders alone without the other sources and their positions                      |
| [Shielding](early_rules/existing_experiments.md#does-putting-something-in-the-way-weaken-the-pull) | How much the vibration changed on inserting a shield                    | How many Entities screened each pair                                                                       |
| [Venus and Mars](early_rules/existing_experiments.md#can-one-planet-screen-another)                | How the projected gap changes, given the distances from the camera      | The gap from directions alone, or the effect of additional sources omitted from the calculation            |
| [Five separations](laboratory/five_gaps.md)                                                        | The amplitude of a periodic torque from extended objects                | Small changes to the distance law that can be hidden by positioning and by how the amplitude was estimated |
| [Neutrons](laboratory/neutron_scans.md)                                                            | Counts transmitted at each drive setting                                | Undriven energy differences without a model of the mirrors and the beam                                    |
| [Test bodies in orbit](strength/source_strength.md#what-should-we-count)                           | A difference in their response to the Earth                             | The strength each body produces, or the number of Entities in an atom                                      |
| [Held atoms](paths/a_fresh_copy.md)                                                                | The contrast still visible when the paths meet                          | Which physical process caused each part of the loss                                                        |
| [Clocks and light](stars/solar_and_laboratory.md)                                                  | Ratios of physical frequencies, including changes to signals in transit | An independent count of marks on the Observer's time ruler                                                 |
| [Pulsar timing](stars/pulse_shape.md)                                                              | A pattern of arrival times after fitting the other delays               | The exact distance law or a separately resolved effect of the companion's motion                           |
| [Jupiter](propagation/jupiter_motion.md)                                                           | A position shift relative to calibration observations                   | A propagation speed for gravity independent of the speed of light                                          |
| [Merger recordings](waves/merger_and_speed.md)                                                     | Strain in the detectors and a measured lag between two kinds of signal  | An exact waveform in the noise or a difference in travel speeds without a bound on emission times          |
| [Galaxies](galaxies/galaxies.md)                                                                   | A change of speed with radius for the adopted geometry                  | A unique distribution or identity of the material producing the pull                                       |
| [Expansion](cosmology/expansion.md)                                                                | Ratios of distances to an acoustic ruler under the survey analysis      | The length of that ruler from those ratios alone                                                           |

For example, fitting a separate strength for each pulsar companion leaves a test
of how the light delay varies over the orbit. In a
[comparison of two runs of the same balance](strength/source_strength.md#what-do-strength-measurements-tell-us)
fitting a separate strength for each would remove precisely the comparison we
want.

## 1. What can we establish in a laboratory?

| Observation               | What we need to explain                                                                                                                             |
| ------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------- |
| Mutual attraction         | Ordinary objects small enough to hold in our hands attract one another.                                                                             |
| Strength of attraction    | At a fixed distance, doubling the source mass approximately doubles the acceleration it produces, for otherwise comparable sources in weak gravity. |
| Distance dependence       | Doubling the separation of two sufficiently compact objects reduces their mutual attraction to about a quarter.                                     |
| Universality of free fall | Objects with different masses and compositions fall with the same acceleration under the same conditions, within experimental precision.            |
| Combined attraction       | In weak gravity the effects of several sources approximately add as vectors.                                                                        |
| Tides                     | Different parts of the same object can have different gravitational accelerations.                                                                  |

**Cavendish.** Suspend a bar with small masses at its ends from a fine wire.
Bring larger masses near them and measure how far the bar twists. We don't need
a planet as the source to establish mutual attraction.
[NIST describes the experiment and how to measure the strength of gravity.](https://www.nist.gov/how-do-you-measure-it/how-do-you-measure-strength-gravity)

**Distance.** [Lee and colleagues (2020)](https://arxiv.org/abs/2002.11761)
measured the torque on a torsion balance as they varied the separation between
the detector and a rotating attractor from 52 micrometers to 3 millimeters. The
predictions of inverse-square gravity for the actual shapes of the apparatus fit
the measurements very well.

**Free fall.** The
[MICROSCOPE satellite experiment (2022)](https://arxiv.org/abs/2209.15487)
compared titanium and platinum alloys falling around Earth. The measured
fractional difference in their accelerations was consistent with zero, with
uncertainties of a few parts in $10^{15}$.

This is a particularly important test for us. In
[Section 7 of our paper](../../../gravity_from_similarity.md#7-how-much-inertia-does-a-pair-have)
the number of individual Entities in a group measures its inertia. Take two
objects, one with twice the inertia of the other. For them to fall together, the
total gravitational pull on the first must also be twice as large, in a field
effectively uniform across both. **Why should the two factors agree so
precisely, regardless of what the objects are made of?** The cancellation of
internal pulls in Section 7 leaves this question open.

### An experiment we can describe with our midpoint construction

[Rosi and colleagues (2015)](https://arxiv.org/abs/1501.01500) launched three
clouds of rubidium atoms. They compared interference signals from the three
flights simultaneously, with nearby source masses arranged to make the variation
in the gravity gradient easy to detect.

```text
        A
        |
        |  0.3098 m
        |
        B
        |
        |  0.3098 m
        |
        C
```

Imagine starting the three clouds with $B$ exactly halfway between $A$ and $C$,
and with equal velocities. **As they fall, does $B$ remain the midpoint of $A$
and $C$?**

The acceleration of the midpoint of $A$ and $C$ is $(a_A+a_C)/2$. All three
clouds could be accelerating at different rates and still preserve the midpoint.
What matters is whether the two successive differences in acceleration are
equal.

For spacing $d$, write the two gradients in order along the line as

$$
\gamma_1=\frac{a_B-a_A}{d},\qquad
\gamma_2=\frac{a_C-a_B}{d}.
$$

The experiment gave $d=0.3098$ m and average gradients of $-4.112\times10^{-6}$
and $0.223\times10^{-6}$ per second squared. The reported central values give

$$
\left|a_B-\frac{a_A+a_C}{2}\right|
=\frac{d}{2}|\gamma_2-\gamma_1|
\approx 6.71\times10^{-7}\ \mathrm{m/s^2}.
$$

In the idealized release this would move the middle cloud away from the
midpoint. The measured signals average over the flights. They can't give us the
motion on any one tick. See
[what the instruments subtract](laboratory/atom_experiments.md#what-the-two-measurements-subtract).

This gives us a concrete target. Can we reproduce that difference, including its
size, from the arrangement of the source masses and the surroundings? The three
clouds are probes. The experiment includes external sources, unlike the three
mutually attracting points in our paper.

### How large an effect do we have to explain?

The
[proposal about the present](../rules/gravity_and_the_present.md#would-the-middle-cloud-leave-the-midpoint)
uses this example. The actual apparatus had 24 tungsten alloy cylinders arranged
around the three clouds. The target above is an acceleration difference for the
cloud centers inferred from the measured gradients.

What would that mean for a single tick? Let $D$ be the signed vertical
displacement of $B$ from the midpoint. If the measured effect accumulated
smoothly at that rate, the
[Planck time](https://physics.nist.gov/cuu/pdf/JPCRD2022CODATA.pdf#page=45)
$t_P\approx 5.391247\times10^{-44}$ s would give

$$
|\Delta^2 D|
\approx \left|a_B-\frac{a_A+a_C}{2}\right|t_P^2
\approx 1.95\times10^{-93}\ \mathrm m.
$$

That change in the step is about $6.30\times10^{-93}$ of the cloud spacing. The
experiment constrains the accumulated effect over the measurement interval. It
leaves open how the effect is distributed among ticks.

The
[example with one source](../rules/gravity_and_the_present.md#would-the-middle-cloud-leave-the-midpoint)
explains how a midpoint can fail. To predict the measurement we would need to
relate the source masses to their constituents, sum the contributions in the
actual arrangement, include the surroundings and average over the motions of the
clouds.

## 2. What happens when the objects are already moving?

| Observation           | What we need to explain                                                                                                                                    |
| --------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Elliptical orbits     | Planets follow approximately elliptical orbits with the Sun at one focus.                                                                                  |
| Orbital speed         | A planet moves faster nearer the Sun. The line from the Sun to the planet sweeps out equal areas in equal times, approximately.                            |
| Kepler's third law    | For small bodies orbiting the same dominant mass, the square of the period is approximately proportional to the cube of the semimajor axis.                |
| Escape                | At a given distance from an isolated source there is a threshold speed for escape. How does it depend on the distance and the source?                      |
| Tides                 | The Moon stretches Earth along the Earth–Moon line. Why is there a tidal bulge on the far side as well as the near side?                                   |
| Orbital perturbations | Additional bodies alter orbits in quantitatively predictable ways.                                                                                         |
| Mercury's perihelion  | After accounting for the classical effects, the direction of Mercury's closest approach to the Sun advances by about 43 additional arcseconds per century. |

See
[NASA on Kepler's laws](https://science.nasa.gov/solar-system/orbits-and-keplers-laws/),
[NASA on tides](https://science.nasa.gov/moon/tides/) and
[Will's review of experimental gravity](https://arxiv.org/abs/1403.7377).

### What if we apply the first Rule directly to whole planets?

**Attraction.** In
[Section 6](../../../gravity_from_similarity.md#6-the-rule-at-any-reading) each
partner contributes a change of step of size $r/2^{2+k}$, where $r$ is the gap
and $k$ counts the other bodies that both partners favor over one another. For
an isolated pair $k=0$. Double the gap and the contribution **doubles**. The
inverse-square result for compact sources is **one quarter**. Changing the
initial fraction from a quarter to some other constant cannot reverse that
dependence.

**Orbits.** In
[Section 8](../../../gravity_from_similarity.md#8-can-two-bodies-keep-falling-without-getting-closer)
our two bodies turn through an angle $\theta$ each tick, with

$$
\cos\theta=\frac34,\qquad \theta\approx 41.41^\circ.
$$

Where is the radius in that equation? We can double every length in the orbit
and nothing about the angle changes. It takes the same number of ticks to sweep
through a given angle at every scale.

Compare circular orbits using one common clock. Take the radius and period of
the first orbit as the units. Kepler's law gives $T/T_0=(r/r_0)^{3/2}$ for a
fixed source with a negligible orbiting mass. Our column uses the two-body
construction, with the same pair at each scale. For a discrete orbit we infer
the period from its angular rate. A whole number of ticks needn't return a body
to its exact starting point.

| Relative radius | Relative period from Kepler's law | Relative period from our rule |
| --------------: | --------------------------------: | ----------------------------: |
|               1 |                                 1 |                             1 |
|               2 |                             2.828 |                             1 |
|               4 |                                 8 |                             1 |
|               9 |                                27 |                             1 |
|             100 |                             1,000 |                             1 |

The two columns compare how the period scales. The simple pair law cannot
describe the observed scaling if we apply it directly to planets. To test a Rule
for individual Entities we also have to work out the motion of Collections under
that Rule.

## 3. What happens to clocks, light and rotation?

### Two clocks at different heights

Compare the rates of two similar mechanisms supported at different heights near
Earth. The lower one runs more slowly. In 2022,
[JILA researchers](https://www.nist.gov/news-events/news/2022/02/jila-atomic-clocks-measure-einsteins-general-relativity-millimeter-scale)
resolved a fractional frequency difference of order $10^{-19}$ across a vertical
distance of about **one millimeter**.

In the
[time paper](../../../../time/relational_foundations_of_observable_time.md) the
Observer makes a record of recurring Changes. What physical process repeats in
each clock? How do we compare the two cycle counts, including any signals
exchanged between the clocks?

The experimental target is the measured frequency difference. Can we predict it
from how gravity affects the physical processes in the clocks, without assuming
that time itself changes?

### The path of light

Light passing a massive body changes direction. Measurements of apparent stellar
positions, radio observations and gravitational lenses tell us how much.
Whatever light turns out to be in our model, we have to explain how gravity
affects it even though light has no rest mass.

### The travel time of a signal

A radio signal passing close to the Sun takes longer to complete its trip than a
calculation ignoring the Sun's gravity predicts. This is the Shapiro delay.
Doppler tracking of Cassini provided a particularly precise test. Can the same
rule predict the direction of a ray and the time a clock records for its
journey?

### A rotating source

The rotation of a mass affects the orientation of nearby gyroscopes and the
motion of orbiting bodies.
[Gravity Probe B](https://science.nasa.gov/mission/gravity-probe-b/) measured
this effect, called frame dragging, around Earth.
[Will's review](https://arxiv.org/abs/1403.7377) covers these tests together.

[Space From Reason Alone](../../../../space/space_from_reason_alone.md) gives
each consistent arrangement a Euclidean drawing. Could the effects usually
described by curved spacetime arise from **how the relationships change** while
each individual arrangement remains Euclidean? This is open. We'd have to derive
what observers would actually measure with their clocks, light signals and
gyroscopes.

## 4. What happens under extreme conditions and on cosmic scales?

| Observation         | What we need to explain                                                                                                                    |
| ------------------- | ------------------------------------------------------------------------------------------------------------------------------------------ |
| Gravitational waves | Changes in a distant system produce disturbances we can detect here. Predict their amplitudes and how their frequencies change over time.  |
| Propagation speed   | Predict the arrival difference of two signals, allowing for how far apart they were emitted.                                               |
| Orbital decay       | Compact binaries gradually lose orbital energy. Predict how their periods change.                                                          |
| Black holes         | Explain the orbital motion, light propagation and merger signals associated with extremely compact objects.                                |
| Galaxies            | Stars far from galactic centers often orbit faster than the visible matter alone predicts under ordinary gravity.                          |
| Cosmology           | Account jointly for galaxy distributions and their evolution, gravitational lensing, cosmic expansion and the cosmic microwave background. |

**The Double Pulsar.**
[Kramer and colleagues (2021)](https://arxiv.org/abs/2112.06795) compared the
orbital decay inferred from sixteen years of pulse timing with the predicted
loss to waves. The ratio was $0.999963\pm0.000063$ after corrections including
relative motion and the star's own spin loss.
[That precision](stars/pulse_and_light.md#where-precision-matters) applies to
the comparison with those corrections. If a Rule changes how the pulses travel
or how the source loses spin, we must work through that inference again.

**GW170817.** Gravitational waves and gamma rays from a neutron-star merger
arrived about 1.7 seconds apart after traveling more than 100 million
light-years. The constraint on their relative speeds depends on when each signal
was emitted.
[LIGO's account of the joint observation](https://ligo.org/science-summaries/gw170817grb/)

**GW150914.** Test the predicted shape against the detector strains through the
approach, merger and settling, allowing for calibration, source parameters and
noise. A feature of a fitted simulation may be too weak to resolve in the
recording.
[LIGO's account of the black-hole merger](https://ligo.org/science-summaries/gw150914/)
includes the observations from both detectors.

On larger scales compare
[galaxy rotation and cluster lensing](https://science.nasa.gov/mission/webb/galaxies-over-time/)
with the
[history of cosmic structure formation](https://www.esa.int/articles/about-us/directorates/science/planck/history-of-cosmic-structure-formation).
Leave open whether the eventual explanation requires dark matter, dark energy,
additional Rules or something else. Whatever assumptions we make about the
contents of the universe have to work across these observations.

## Where to start

1. **What is mass?** Can we construct an object with both gravitational and
   inertial mass?
2. **Why does attraction weaken with distance?** Can we derive the
   inverse-square dependence from the construction of three-dimensional space?
3. **Why do different things fall equally?** Does the same construction that
   gives us mass also give us the equivalence principle?
4. **Why do larger orbits take longer?** Can we derive Kepler's laws from the
   answers to the first three questions?
5. **Why does gravity affect clocks?** Can we predict the measured rate
   differences for clocks that use different physical mechanisms?

The second question looks particularly promising. In three dimensions, doubling
the radius of a sphere quadruples its surface area. At twice the distance from a
compact source the gravitational acceleration is approximately a quarter as
large.

Suppose a fixed amount of influence passed through every sphere surrounding an
isolated source and was distributed uniformly over each sphere. The amount per
unit area would then vary as $1/(4\pi r^2)$. The space paper gives us the
geometry to start reasoning about spheres.

**Why should the influence of one Entity have to be distributed among its
surroundings at all?** And why should the total crossing each sphere stay the
same? The area calculation alone answers neither question.

If we can derive that behavior from Similarity, Collections, Change and Rules,
we might explain both the weakening of gravity with distance and why the
dimensionality of space matters. Simply inserting $1/r^2$ into the existing
equation would leave that connection unexplained.

## Research record

See the [source checks](verification.md) and [bibliography](../references.bib).
The arithmetic on this page uses published central values. The
[detailed checks](../checks/) distinguish recalculations from published fits,
direct comparisons with data and tests using simulated arrangements.
