# How many turns does a falling atom make?

> **[Traditional physics and experiments](../README.md)** · The phase
> calculation uses atom optics, the path model and laboratory readings.

[Gravity](../../../README.md) ·
[Matter on different paths](../../topics/paths.md)

[Two paths near a ring](joining_paths.md) ·
[The single step](composing_a_step.md) ·
[Check the readings](../checks/free_fall_phase.md)

Give an atom an upward kick. It climbs, stops for an instant and falls back.
Hold a second copy of the experiment at the starting height. According to the
proposed Rule, how much more phase has one accumulated than the other when they
meet?

**Double the flight time and the difference grows eightfold.** The atom gets
four times as high. The difference in what it costs to reach the two heights
lasts twice as long. We must also include the change due to motion. The speed
doubles, so its square also increases fourfold.

[Dobkowski and colleagues](https://doi.org/10.1126/sciadv.aec8045) made the two
alternatives interfere. They used a cloud of rubidium-87 atoms and magnetic
fields. They could count what fraction of the atoms ended up in one of two
states. As they increased the duration, that fraction swung back and forth about
thirteen times.

## Can we get the later swings right?

![Measured population at the longer durations, compared with the predicted bright intervals](../../figures/later_fringes.svg)

We used the first part of the scan to estimate three corrections for the
apparatus. We then asked a simple question at each of the remaining durations.
Would the mean population in this state be above or below half? The blue strips
mark the prediction of **above**. We got **133 out of 148** right.

Where does the number in the equation come from? Let $s$ be the
[recoil speed divided by the transferred wave number](path_calculation.md#one-mark).
Let $g$ be the acceleration of fall. For an ideal flight of duration $L$ the
phase of the supported path minus that of the falling path is

$$
\boxed{\Phi=\frac{g^2 L^3}{24s}.}
$$

The factor $1/24$ follows from [adding up the changes](composing_a_step.md).
There is a version we can use even if we have no measurement of $g$. Measure the
height $Z$ reached above the starting point. Substitute $g=8Z/L^2$ to get
$8Z^2/(3sL)$. Neither version explains how strongly Earth pulls on the atom.

The real apparatus took time to launch and stop the atoms. It also had a delay
before switching on the support. Use $H$ for the duration of the hold in
milliseconds. In the idealized calculation with finite pulses these details add
terms proportional to $H$ and $H^2$. They leave the coefficient of $H^3$ alone.
The team included a small magnetic effect by using $9.91$ instead of $9.81$
meters per second squared for the effective relative acceleration. With the
independent rubidium recoil measurement, the predicted cubic coefficient is
**5.600 radians per millisecond cubed**. Leaving out that correction gives
5.487.

## Let the data choose the coefficient

There's a trap in using a plot of phase against time to test the exponent. The
authors already used a third-degree polynomial to infer the phase. We went back
to the **populations** shown in
[Supplementary Figure S5A](https://pmc-oa-opendata.s3.amazonaws.com/PMC13537235.1/sciadv.aec8045_sm.pdf#page=26).
There are 633 plotted readings at 252 durations. Our averages reproduce all 252
plotted means.

Fit the population directly with a baseline plus a slowly varying amplitude
times the cosine of a phase. Allow independent constant, linear and quadratic
terms in that phase. Then vary the cubic coefficient as well.

| Comparison                                       | Cubic coefficient |
| ------------------------------------------------ | ----------------: |
| Predicted using the reported magnetic correction |             5.600 |
| Fit to all 633 readings                          |     5.524 ± 0.139 |
| Middle 95% of 1,000 resamples of whole durations |    5.245 to 5.808 |
| Published red fit, read from the source drawing  |             5.636 |

The errors in our fit allow readings at the same duration to be correlated. They
don't cover a common calibration error in the magnetic fields. The noise also
grows as the two alternatives become harder to bring back together. Giving the
quieter parts of the scan more weight gives 5.50 to 5.59, depending on the
grouping.

We used a quadratic baseline and degree five for the amplitude. Allowing degrees
one through three for the baseline and four through seven for the amplitude in
the combinations we checked gives 5.47 to 5.56. At degree seven for both, the
fit puts the underlying baseline below zero near one end. Such a baseline
couldn't describe a population averaged over all phases. Fitting only the middle
of the scan also makes the estimate less precise.

## How we tested the later swings

Fix the cubic coefficient. Fit the lower terms and the changing baseline and
amplitude using only $H<1.6$ ms. Then use just the sign of the predicted cosine.
The graph uses no fitted amplitude at the later times.

| Cubic coefficient as a fraction of the prediction | Correct signs out of 148 | Correlation of the predicted cosine with the later means |
| ------------------------------------------------: | -----------------------: | -------------------------------------------------------: |
|                                                 0 |                       63 |                                                    −0.15 |
|                                              0.90 |                      118 |                                                     0.73 |
|                                              0.95 |                      130 |                                                     0.82 |
|                                                 1 |                      133 |                                                     0.86 |
|                                              1.05 |                      127 |                                                     0.84 |
|                                              1.10 |                      123 |                                                     0.77 |

With the predicted coefficient the scores starting at 1.52, 1.55 and 1.68 ms
were 140/160, 136/156 and 120/135. We chose the cuts after seeing the data.
Neighboring points are on the same fringes. This is a test of extrapolation
within one scan. It would be wrong to count these as 148 independent coin
tosses.

We followed the branch of the oscillation suggested by the early crossings of
half population. A cosine alone can't tell us the sign or how many whole turns
took place between samples. The fits compare specific models in this range of
rates. They don't establish a unique function of duration.

## What we haven't explained

With the predicted cubic term, the square-pulse calculation needs the following
additional phase, in radians, to fit the full scan.

$$
-0.428+3.811H-1.770H^2.
$$

The three coefficients here are **measured corrections**. They are not
predictions of the gravity Rule. Replacing square pulses with the
[reported smooth shapes](composing_a_step.md#what-if-the-pulses-have-rounded-edges)
doesn't fix the discrepancy. At $H=2.264$ ms it adds 0.82 radians, while the fit
calls for a change of −0.87. This simplified calculation uses a uniform gradient
and follows the packet centers. It leaves out magnetic field curvature, changes
of the packet shapes, interactions in the cloud and imperfect overlap on
detection.

There is also a timing detail worth checking. The
[journal supplement](https://pmc-oa-opendata.s3.amazonaws.com/PMC13537235.1/sciadv.aec8045_sm.pdf)
uses 77 microseconds for the effective delay in its description of Equation S16.
The horizontal positions in the
[Figure 3 source](https://arxiv.org/src/2502.14535) give a flight duration 144
microseconds longer than the hold. In the stated formula that gives a delay of
72 microseconds at each end. Using 72 reproduces the analytical phase inferred
from panels A and C to within 0.00003 radians. Using 77 changes the last value
by about 1.04 radians. We use 77 for the calculation from the text and report
both in the [checks](../checks/free_fall_phase.md). This choice affects the
lower powers.

The authors also simulated the whole apparatus. Their first simulation keeps the
reference path flat. The second varies experimental parameters within their
estimated ranges to improve the phase fit. Both lie within the band obtained by
varying the kick current by half a percent. To see why agreement with a band
still leaves work to do, compare the populations using the same two smooth
functions for the readout.

| Phase supplied to the cosine                   | Sum of squared population residuals |
| ---------------------------------------------- | ----------------------------------: |
| Square pulses, timings from text               |                                6.43 |
| First simulation, reconstructed from Figure 3B |                                5.20 |
| Simulation adjusted by the authors             |                                2.70 |
| Authors' fitted red phase                      |                                1.67 |
| Our fit with the predicted cubic coefficient   |                                1.66 |

These are unweighted sums in units of population fraction squared. They include
no penalty for fitting parameters. The first two even allow the fitted amplitude
to go negative in part of the scan, which favors them. Moving along one common
fraction of the measured current-variation band brings the first simulation down
to 3.18. That check uses interpolation in the band. It can't reproduce the full
apparatus simulation.

So the **cubic contribution** works quite well. Predicting the entire
interference pattern with the independently measured instrument properties
remains open. The data also can't tell us whether a change of internal phase
amounts to any change in time. Our calculation uses one time ruler for both
paths.

[How to compose steps](composing_a_step.md) ·
[How to keep a phase](finite_phases.md) ·
[Methods, code and data](../checks/free_fall_phase.md) ·
[Sources](../verification.md#the-phase-of-free-fall)
