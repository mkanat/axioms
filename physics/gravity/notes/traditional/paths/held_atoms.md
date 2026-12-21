# From a falling rubidium atom to a held cesium atom

> **[Traditional physics and experiments](../README.md)** · A physical phase
> response connects the rubidium and cesium experiments.

[Gravity](../../../README.md) ·
[Matter on different paths](../../topics/paths.md)

[The first experiment](joining_paths.md) · [The phase Rule](path_calculation.md)
· [Data and calculations](../checks/atom_paths.md)

One group sent rubidium past a ring. A second group held cesium almost still
near a hollow cylinder. Both sources were tungsten. Could we use the three most
distant rubidium readings to predict how strongly the cylinder would pull on the
cesium?

With the published calculations of the two geometries we get **33.7 ± 3.6
nanometers per second squared**. The
[cesium result](https://doi.org/10.1038/s41586-024-07561-3) was **33.3 ± 6.2**.

## How the conversion works

Write $W_i=C f_i$ for the shift of the wide rubidium pair at height $i$. Write
$a=C k$ for the acceleration in the cesium experiment. The numbers $f_i,k$
include the source shapes and amounts of tungsten, the paths and the response of
each instrument. We're testing whether one common strength $C$ works for both.

To avoid choosing the units of $C$, use a common trial strength, as the two
groups did in calculating their predictions $W_i^*,a^*$. Fit just the ratio of
the actual strength to that trial value with inverse variance weights $w_i$.
Then

$$
a_{\mathrm{pred}}=a^*
\frac{\sum_i w_i W_i^* W_i}{\sum_i w_i (W_i^*)^2}.
$$

Multiplying all the trial answers by the same number changes nothing when the
weights are fixed. The measured rubidium shifts supply the strength. We still
couldn't predict either experiment from the amount of tungsten alone.

Use only the three wide readings with the rubidium more than 10 cm below the
ring at its highest point. We selected this split after seeing the data. We add
the position uncertainties in the published bands to the measurement errors in
quadrature and treat the heights as independent.

| Calculation for the rubidium paths                                       | Fitted fraction of trial strength | Prediction for the other three wide readings, sum of squares in error units | Predicted cesium acceleration |
| ------------------------------------------------------------------------ | --------------------------------: | --------------------------------------------------------------------------: | ----------------------------: |
| Published curves                                                         |                     0.958 ± 0.097 |                                                                        2.57 |                    33.7 ± 3.6 |
| [Our approximate paths](path_calculation.md#how-we-calculated-the-paths) |                     0.992 ± 0.101 |                                                                        2.11 |                    34.9 ± 3.7 |

We used the same position errors for the second row. The prediction errors
include the shared uncertainty in the fitted strength and the reported cesium
geometry error. The rows show what changes with our choice of trajectory. They
use the same observations.

## What do the held atoms measure?

[Panda and colleagues](https://par.nsf.gov/servlets/purl/10525888) held two
parts of a cesium matter wave a distance $d$ apart in an optical lattice. During
the hold time $T$ the change of phase due to a static source is, up to sign,

$$
D=\frac{T}{s}[V(z+d/2)-V(z-d/2)].
$$

Multiply by the recoil conversion $s$ and divide by $Td$ to get the mean slope
of the potential across the gap. The experimenters moved the source in and out.
They also placed the atoms alternately above and below it. Take the source
difference in each position, then half the difference of those two answers. A
contribution that stays the same when we reverse either switch cancels. A
disturbance that changes with both switches could still imitate the signal.

In the rubidium experiment $d$ reached a quarter of a meter. Here it never
reached ten millionths of a meter. Does it matter which gap we use?

| Gap in micrometers | Released acceleration in nanometers per second squared |
| -----------------: | -----------------------------------------------------: |
|               4.25 |                                             24.0 ± 9.8 |
|               6.59 |                                             40.5 ± 9.1 |
|               9.41 |                                            33.2 ± 10.9 |

A common acceleration gives 1.53 squared error units for two degrees of freedom,
treating the errors in these groups as independent. For the ideal axial
calculation below, averaging over any of these gaps changes the answer by less
than 0.000004 in the same units on a grid of heights 8 to 21 mm from the center.
The experiment could detect a much larger dependence on the gap. It could not
resolve this one.

## A check on which cylinder we are using

The actual cylinder had a slot cut out of one side. Put its center at zero. Its
half height and outer radius were both 12.7 mm. The inner radius was 5 mm. The
half width of the slot was 2.85 mm. At radius $r$ the slot removes an angle
$2\arcsin(2.85\,\mathrm{mm}/r)$. Call the remaining angle $A(r)$. For uniform
density $\rho$ and half height $H$ the downward acceleration on the axis is

$$
G\rho \int_{r_{\mathrm{in}}}^{r_{\mathrm{out}}} r A(r)
\left[\frac{1}{\sqrt{r^2+(z-H)^2}}
-\frac{1}{\sqrt{r^2+(z+H)^2}}\right]dr.
$$

At a height of 16 mm, using
[19,250 kilograms per cubic meter](https://pubchem.ncbi.nlm.nih.gov/element/W)
and the measured $G$, we get 34.88 with the slot and 39.38 with the complete
cylinder. The height is an example. The authors triangulated two atom positions
and calculated **35.2 ± 1.0** for their apparatus. We used their result as $a^*$
in the transfer. We couldn't recover the full survey from the released files.

There is a reason to be careful about using the field map in the
[public data](https://doi.org/10.5281/zenodo.10995225). The paper describes both
a calculation without the slot for checking the software and a calculation with
it for the experiment. The file named `Data Extended Fig 1.csv` has three
numerical columns. Reading them as the two coordinates in meters and the
vertical field in nanometers per second squared gives the following checks.

- Far from the cylinder, at distance $R$, the vertical field $g_z$ should give
  $GM$ from $g_z R^3/z$ with the plotted sign. For the 4,969 points with $R>0.8$
  m and $|z|>0.9R$ the median is 0.013975 in those mixed units. The full
  cylinder gives 0.013973, the slotted one 0.012507.
- For 57 points within half a millimeter of the axis and 8 to 23 mm above the
  center, the median absolute difference from the axial calculation is 0.14 for
  the complete cylinder and 4.13 for the slotted one.

That file appears to describe the **complete cylinder**. Substituting it for the
calculation at the surveyed positions would introduce an error of the same order
as the experimental uncertainty. These checks tell us about that particular
file. They give no reason to think the authors used it for the final prediction.

## What we can reproduce from the released readings

The paper says 552 blocks. The time series file contains 553 numerical rows. The
histogram counts also sum to 553. Using every row and inverse variance weights
gives $33.096$ with a statistical error of $5.440$. Rescale by the observed
scatter, $\sqrt{1.06344}$, as in the paper, and the error becomes $5.610$.
Leaving out any single row gives a mean between 32.09 and 33.98. We kept all the
rows.

The data files have another small puzzle. With the listed bin centers and
spacing of 0.38, subtracting 33.096 from each reading and dividing by its stated
error doesn't reproduce the released histogram. We can reproduce all fifteen
counts by subtracting a number between 50.931 and 50.965 instead. We don't know
what caused the difference. The histogram isn't used in the estimate above.

The error budget in Table 1 adds 2.66 in systematic uncertainty. The
experimenters' final comparison with their own geometry calculation was
$-1.9\pm6.3$. Our cross-experiment comparison also works to this precision. It
tests a common conversion from the source and its geometry to the motion and
interference of **two different Collections**. It doesn't settle the
discrepancies in the
[narrow rubidium readings](path_calculation.md#does-the-full-calculation-fit).

[Checks and input files](../checks/atom_paths.md) ·
[Sources](../verification.md#matter-paths-and-tungsten)
