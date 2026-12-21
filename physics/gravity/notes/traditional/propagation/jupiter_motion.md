# Why does the quasar move sideways?

> **[Traditional physics and experiments](../README.md)** · The quasar shift
> uses a model of light propagation and the resolution of radio observations.

[Gravity](../../../README.md) ·
[Which Change reaches us?](../../topics/propagation.md)

[Which step reaches us?](six_readings.md) ·
[The apparent delay of the pull](moving_pull.md) ·
[Positions and calculations](../checks/moving_pull.md#jupiter)

We found that a slowly moving star doesn't pull us toward its old position to
first order in its speed. Now look at a beam passing a moving planet. **The beam
does tell us about an earlier position.** It passed the planet a while ago.

On September 8, 2002, Jupiter passed almost in front of the radio source
J0842+1835. [Fomalont and Kopeikin](https://arxiv.org/abs/astro-ph/0302294)
observed the source and two neighbors with eleven radio telescopes. The
wavefront near Earth was tilted, as if the source were somewhere else. Most of
the displacement was along the line between Jupiter and the quasar in the sky.
Here we'll look for a much smaller contribution along Jupiter's motion.

## Get the scale from a moon

Suppose we know the size of Callisto's orbit and how long each trip takes. In
terms of the
[mean elements from JPL](https://ssd.jpl.nasa.gov/sats/elem/sep.html),
$a=1{,}882{,}700$ km and $P=16.690440$ days. In the leading two-body
approximation Jupiter's source length is

$$
M=a\left(\frac{2\pi a}{Pc}\right)^2\simeq1.410\ \text{m}.
$$

Here $c$ converts kilometers and seconds. This determines the strength from an
orbit. It doesn't predict the strength from Jupiter's composition.

On the day of the observations Jupiter was about 3,005 light seconds away. The
closest separation in the sky in our calculation is 3.72 minutes of arc. For a
ray passing at angular separation $\theta$ and a planet at distance $r$, the
[whole-step comparison](../field/two_squares.md#turn-on-the-lamp) gives a
displacement of $4M/(r\theta)$ at small angles. This gives **1,192
microarcseconds** near closest approach. The observing team's estimate was about
1,190.

## Use the motion

Let $\boldsymbol d$ point from the direction of Jupiter **at reception** to the
quasar. Use the Solar System barycentric coordinates of the planet and the
reception point. Let $\boldsymbol v$ be Jupiter's velocity projected on the sky
in units of the speed of light. During the beam's remaining journey Jupiter
moved through an angle of approximately $\boldsymbol v$. At passage the
separation vector was therefore about $\boldsymbol d+\boldsymbol v$.

Write $\boldsymbol d=\theta\boldsymbol n$ with $|\boldsymbol n|=1$. Expand the
predicted shift to first order in velocity, keeping the terms enhanced at small
angular separation,

$$
\frac{4M}{r}
\frac{\boldsymbol d+\boldsymbol v}{|\boldsymbol d+\boldsymbol v|^2}
\simeq
\frac{4M}{r}\left[
\left(1-\frac{2\boldsymbol n\cdot\boldsymbol v}{\theta}\right)
\frac{\boldsymbol n}{\theta}
+\frac{\boldsymbol v}{\theta^2}
\right].
$$

There are **two** velocity terms. The first changes the part directed radially.
The second points along the projected velocity. They are not in general
perpendicular. Equation 4 of the
[observational paper](https://arxiv.org/pdf/astro-ph/0302294) makes this split.
Figure 5 presents the component along the velocity after removing the radial
part.

To check the expansion we also integrated the weak comparison along a straight
incoming ray with a uniformly moving Jupiter. Keeping both velocity terms gives
changes within 1.81 microarcseconds per coordinate of that integral at these
observation times. See the
[calculation](../checks/moving_pull.md#integrating-along-the-ray).

## Seven hours

We took the centers and error bars of all fourteen readings from the
[original figure commands](https://arxiv.org/src/astro-ph/0302294). We
calculated positions from the
[DE440s ephemeris](https://naif.jpl.nasa.gov/pub/naif/generic_kernels/spk/planets/)
and the
[IERS radio catalog](https://datacenter.iers.org/products/reference-systems/celestial/icrf3/).
We used the center of Earth as receiver and Jupiter's system barycenter for the
source. We included the two calibration sources with the observers' weights 0.8
and 0.2. They change our velocity contribution by less than 0.2 microarcseconds
per coordinate.

![Eastward residuals with error bars at seven sidereal hours. The two predicted curves are near 40 to 50 microarcseconds.](../../figures/jupiter_motion.svg)

| Greenwich sidereal hour | East measured | East predicted | North measured | North predicted |
| ----------------------: | ------------: | -------------: | -------------: | --------------: |
|                    12.5 |     $22\pm33$ |           40.5 |     $-40\pm66$ |          $-9.9$ |
|                    13.5 |     $17\pm21$ |           43.3 |       $2\pm42$ |         $-10.6$ |
|                    14.5 |     $71\pm20$ |           44.9 |     $-66\pm40$ |         $-11.0$ |
|                    15.5 |     $34\pm15$ |           45.1 |      $26\pm30$ |         $-11.0$ |
|                    16.5 |     $40\pm19$ |           43.7 |      $50\pm38$ |         $-10.7$ |
|                    17.5 |     $66\pm25$ |           41.0 |       $2\pm50$ |         $-10.1$ |
|                    18.5 |     $66\pm30$ |           37.5 |     $-78\pm60$ |          $-9.2$ |

All values are in microarcseconds. Our curve differs from the published
prediction by as much as 7.53 microarcseconds. We used a leading expression and
mean positions. We didn't reproduce the array's full delay and imaging
calculation or establish the reason for every difference.

With the quoted errors treated as separate and the published zero retained, the
sum of squared discrepancies in error units is **13.77** for the fourteen
readings. Omitting the shift gives 42.42. Allowing one multiplier on our curve
gives $0.981\pm0.183$. The east component by itself gives $0.994\pm0.185$. North
alone has little power to decide.

Here are several checks on how much that means.

- Fitting the paper's drawn curve to the same extracted points gives
  $0.910\pm0.169$. The observing team's overall result for their velocity term
  is $0.98\pm0.19$.
- Give the four other observing days equal weight and subtract their mean
  predicted shift at each sidereal hour. Our multiplier becomes $1.029\pm0.192$.
  Using the other three large moons one at a time instead of Callisto in the
  original calculation gives multipliers from 0.966 to 0.981.
- The ten estimates in the team's Table 1 give $0.979$ by inverse-variance
  weighting after adding 1 to their $\delta$. Treating them as independent would
  give an error of 0.136. They share a reference telescope and data with the
  plotted points. Use the team's quoted 0.19 for their measurement.
- **Free the zero in each coordinate.** Now even an arbitrary constant position
  gives a squared discrepancy of 13.04. Our predicted variation with two
  arbitrary offsets gives 13.45. The formal error on the multiplier rises to
  3.67. The seven hours alone hardly distinguish the curves.

The reference observations and calibration matter. The plotted readings have
already been reduced using a physical model and the radial term removed. This is
a comparison to those residuals. We don't have the original baseline covariances
or an independent reduction of the raw phases.

## Compare the radio phases

What did the telescopes record? Imagine following the same crest of a radio wave
to two stations. How much later does it reach the second? The observers give us
[ten comparisons in Figure 4](https://arxiv.org/pdf/astro-ph/0302294#page=14) in
turns of the radio wave. They used Hancock and Los Alamos, each compared with
Mauna Kea.

Those ten points are **residuals**. The observers had already subtracted a
predicted delay including the effect of Jupiter's motion. They also drew the
curve they expected if the motion term were missing. Measure the vertical
distance from each dot up to that curve. That's how much of an effect the
observation calls for, given their other corrections.

At Hancock at sidereal hour 15.5 the curve reads $+0.0454$ turns and the dot
reads $-0.0026\pm0.0184$. So the comparison calls for $0.0480\pm0.0184$ turns.

We calculated the
[two separate light paths](../checks/moving_pull.md#compare-the-radio-phases),
using the
[station locations](https://library.nrao.edu/public/pubs/obsstat/VLBAOS_0204.pdf#page=5),
Callisto's orbit and the same removal of the radial part as above. With equal
weights for the four comparison days our prediction for that point is **0.0403
turns**.

| Fit to all ten comparisons                  | Multiplier on our prediction | Sum of squared discrepancies with no motion term | With our predicted term |
| ------------------------------------------- | ---------------------------: | -----------------------------------------------: | ----------------------: |
| Keep the observers' phase reference         |                $1.06\pm0.16$ |                                            51.69 |                    9.18 |
| Allow a free offset for each telescope pair |               $-1.06\pm1.75$ |                                             7.87 |                    8.89 |

The last two columns use the individual error bars and no fitted multiplier. The
errors on the multipliers treat the points as independent for this check. Both
pairs share Mauna Kea. The positions, phase readings and telescope estimates all
use the same observations. We can't add them up as separate evidence. Here
again, most of the ability to distinguish the proposals comes from the reference
level.

Would the
[finite calculations on each mark](twice_the_track.md#finish-in-finitely-many-decisions)
change this comparison? Try a signal travel distance of one micrometer per tick.
Even a whole tick is only 0.000028 of a turn at 8.45 GHz. For these paths the
accumulated error in the gravitational contribution from rounding the Rule is
[much smaller still](../checks/moving_pull.md#could-the-finite-rule-make-a-visible-difference).
Even carrying each change of velocity into later steps, the bound on the
discrepancy between the phase and travel calculations is below a millionth of a
turn. The smallest plotted error is about 0.012 turns. This comparison has
little power to tell such a finite Rule from its smooth approximation.

## Which speed have we measured?

[Kopeikin](https://arxiv.org/abs/astro-ph/0302462) argued that the effect
measures the propagation speed of gravity.
[Will](https://arxiv.org/abs/astro-ph/0301145) found no direct dependence on a
separate gravitational propagation speed at the order he considered.

Our comparison has one speed for light and the traveling change from the start.
In the slow-motion limit the [field at a particular place](moving_pull.md)
already has the cancellation of the first-order delay in the pull. The large
angular correction here arises because the **light still had about fifty minutes
to travel** after passing Jupiter. This experiment doesn't establish an
independent value of a second speed in our calculation.

[Six readings](six_readings.md) ·
[Data checks](../verification.md#which-source-step-arrives)
