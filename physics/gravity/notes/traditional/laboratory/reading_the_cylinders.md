# Can we recover the platform positions from the curves?

> **[Traditional physics and experiments](../README.md)** · Platform heights are
> inferred from published curves through the assumed force and measurement
> model.

[Gravity](../../../README.md) ·
[Laboratory measurements](../../topics/laboratory.md)

[Two experiments with the same cylinders](atom_experiments.md) ·
[Where the source strength enters](../strength/source_strength.md)

The position of each platform matters in the 2015 three-cloud experiment. We
have a schematic in [Figure 1a](https://arxiv.org/pdf/1501.01500#page=2). Next
to it in Figure 1b there is a second clue. The plotted acceleration twists first
one way, then the other as we go up the axis. Where do we have to put the
cylinders to get those bends?

We tried inferring the heights from the **shape alone**. The result gives a
2015-to-2014 signal ratio around **1.02** for the cylinders. The ratio of the
measured total phases is **1.010**. There are good reasons to stop at the rough
agreement.

## Don't read off the answer

The thick red sections mark the three regions where the atom interferometers
operate. We left out all three and used the thin black parts. At each trial pair
of platform heights $z_1,z_2$, fit the plotted acceleration at height $z$ to

$$
a(z)=A+Bz+C\big[K(z_1-z)+K(z_2-z)\big].
$$

$K$ is the axial acceleration of one set of twelve uniform cylinders per unit
source strength in the inverse-square limit. The
[earlier calculation](atom_experiments.md#reproducing-the-estimate) gives the
average over a flight. Here we evaluate it at a single point.

Remove the best constant, linear gradient and overall amplitude at **every**
trial. Only the remaining bends locate the platforms. Multiplying the whole
graph by two, adding three and changing the slope gives the same result. We use
none of the three fitted coefficients in computing the phase ratio.

On a 25 mm sampling grid we get platform centers at about 495 and 681 mm on the
figure's vertical scale. The upper end of the middle marked flight is near 460
mm. Take that as the middle apex. The two inferred heights above it are **35 and
221 mm**. The schematic alone suggested about 50 and 250 mm.

## First try it where we know the answer

In [2014](https://arxiv.org/pdf/1412.7954#page=5) the team gave numerical
heights for two settings of the same apparatus. Use the curves on
[page 24](https://arxiv.org/pdf/1412.7954#page=24) in the same way. The height
difference needs no estimate of a cloud's apex.

| Platform separation in mm | Reported | Outside the two flights | Whole curve, sampled every 25 mm |
| ------------------------- | -------: | ----------------------: | -------------------------------: |
| Close setting             |      221 |                     211 |                              219 |
| Far setting               |      451 |                     447 |                              444 |

We can distinguish the settings. We miss one separation by about a centimeter.
This is a check of how well we read a drawing and how much detail our cylinder
model loses. The figure itself was calculated using a law of gravity.

## What that accuracy buys us

Now use the reconstructed 2015 positions in the
[flight calculation](atom_experiments.md#what-the-two-measurements-subtract) for
both experiments. It cancels a common source strength and a common
interferometer response.

| Change to the reconstruction                         | Predicted ratio of cylinder signals |
| ---------------------------------------------------- | ----------------------------------: |
| All 24 black readings on the 25 mm grid              |                               1.017 |
| Denser sampling of the black trace, about every 2 mm |                               1.016 |
| Omit the black section between the two upper flights |                               0.921 |
| Raise the upper platform by 10 mm                    |                               0.979 |
| Lower the upper platform by 10 mm                    |                               1.051 |
| Raise the assumed middle apex by 3 mm                |                               1.006 |

The measured **total** ratio is $0.5533/0.547870=1.00991$. Its quoted phase
errors alone would contribute about 0.0011 to the uncertainty. The changes in
the table are much larger. The two settings in 2014 also moved other parts of
the apparatus. Those contributed about 3% of that signal. We don't know their
contributions to the different subtraction in 2015.

[Rosi and colleagues](https://arxiv.org/pdf/1501.01500#page=4) give 0.5528
radians for their own simulation and $0.5533\pm0.0006$ radians for their
measurement. They include nearby contributions and say a full systematic error
analysis was outside the scope of the experiment. We do not reproduce their
simulation. Recovering the setup from a calculated field assumes the very
spatial law one would like to test. This reconstruction cannot establish that
law independently, even if the ratio comes out exactly right.

## Reproduce the reconstruction

The arrays below are our readings, rounded to $0.001$ in the plotted units of
$10^{-6}\ \mathrm{m/s^2}$. The last digit helps reproduce the calculation. It is
finer than the accuracy of reading the graphs.

- For 2015 we used the vector paths in `Fig1.eps` from the
  [arXiv source](https://arxiv.org/src/1501.01500v1). At fixed height use the
  midpoint of the two edges of the black stroke. Fit linear scales to the
  printed tick centers. For example, in our conversion to SVG with Ghostscript
  and `pdftocairo`, heights of 0 and 1 meter had vertical coordinates 440.20 and
  82.21 points. The seven horizontal ticks ran from 419.37 to 663.40 points. The
  black strokes end near heights of 30, 150, 340, 460, 650 and 770 mm. We kept a
  few millimeters clear of the endpoints. The dense reading uses 2 mm increments
  within each stroke.
- For 2014 the curves are raster images. We used `pdftocairo` at 150 dpi for a
  1275 by 1650 image. Follow the blue trace on the left and the red one on the
  right. Use the color excess over the opposite channel to find the center of
  each stroke. Interpolate between the ticks for heights 200 to 700 mm. The
  printed zero on the acceleration axis is near column 163 on the left and 1116
  on the right. One unit spans about 100 pixels on both. Use heights from 200
  through 775 mm. To exclude the two flights retain the intervals $330<z<520$
  and $z>660$ mm.

Download
[the first calculation](https://raw.githubusercontent.com/mkanat/axioms/main/physics/gravity/notes/traditional/laboratory/atom_experiments.md)
and
[this note](https://raw.githubusercontent.com/mkanat/axioms/main/physics/gravity/notes/traditional/laboratory/reading_the_cylinders.md)
in one directory. Use Python 3 with NumPy and SciPy. The command reuses the
definition of `responses` and the original dimensions. It starts from the
rounded samples above and reproduces the 25 mm calculation. The initial
positions seed a local least-squares search constrained to keep the platforms at
least one cylinder height apart.

````sh
{
  awk '/^sketch =/ {exit} /^```python$/ {inside=1; next} inside' atom_experiments.md
  awk '/^```python$/ {inside=1; next} /^```$/ {inside=0} inside' reading_the_cylinders.md
} | python3 -
````

```python
from scipy.optimize import least_squares

# Our readings of the curves, in units of 1e-6 m/s².
old = np.arange(200, 776, 25)
close = (
    np.array(
        [
            409,
            290,
            176,
            105,
            84,
            94,
            145,
            180,
            210,
            191,
            128,
            39,
            -27,
            -71,
            -69,
            -41,
            0,
            32,
            36,
            -16,
            -110,
            -238,
            -375,
            -504,
        ]
    )
    / 1000
)
far = (
    np.array(
        [
            568,
            621,
            683,
            746,
            779,
            777,
            706,
            581,
            449,
            305,
            158,
            15,
            -131,
            -287,
            -420,
            -545,
            -634,
            -672,
            -657,
            -598,
            -536,
            -473,
            -435,
            -435,
        ]
    )
    / 1000
)
z = np.r_[25, 175:326:25, 475:626:25, 775:976:25]
profile = (
    np.array(
        [
            1372,
            810,
            707,
            599,
            485,
            366,
            241,
            112,
            -277,
            -244,
            -215,
            -204,
            -218,
            -258,
            -291,
            -235,
            -325,
            -449,
            -584,
            -717,
            -845,
            -965,
            -1079,
            -1190,
        ]
    )
    / 1000
)


def reconstruct(order):
    x, w = leggauss(order)
    radius = R * (1 + x) / 2
    angle = np.pi * (1 + x) / 2
    rings = R * np.array([2, 2 * sqrt(3)])[:, None, None]
    q = (
        rings**2 + radius[:, None] ** 2 + 2 * rings * radius[:, None] * np.cos(angle)
    ).ravel()
    disk = (w * radius / R)[:, None] * w[None, :] / 2
    weight = np.tile(disk.ravel() / 2, 2)

    def kernel(t):
        diff = t[:, None]
        return (
            (
                1 / np.sqrt(q + (diff - H / 2) ** 2)
                - 1 / np.sqrt(q + (diff + H / 2) ** 2)
            )
            @ weight
        ) / H

    def estimate(pos, trace, start):
        def residual(heights):
            shape = kernel(heights[0] - pos) + kernel(heights[1] - pos)
            M = np.column_stack([np.ones(len(pos)), pos / 1000, shape * 1e5])
            return M @ np.linalg.lstsq(M, trace, rcond=None)[0] - trace

        def unpack(p):
            return np.array([p[0], p[0] + H + p[1]])

        guess = [start[0], start[1] - start[0] - H]
        result = least_squares(
            lambda p: residual(unpack(p)),
            guess,
            bounds=([-np.inf, 0], [np.inf, np.inf]),
            gtol=1e-13,
            xtol=1e-13,
            ftol=1e-13,
        )
        if not result.success:
            raise ArithmeticError(result.message)
        return unpack(result.x)

    return estimate


infer = reconstruct(16)
keep = ((old > 330) & (old < 520)) | (old > 660)
for trace, start in [(close, [360, 580]), (far, [245, 700])]:
    for use in [keep, np.ones_like(keep)]:
        centers = infer(old[use], trace[use], start)
        print("2014", sum(use), centers.round(2), round(np.diff(centers)[0], 2))


def trial(use, order=16, trace=profile, start=(510, 710)):
    centers = reconstruct(order)(z[use], trace[use], start)
    ratio = responses(order, 125)
    answer = abs(ratio(centers - 460).sum())
    print("2015", sum(use), centers.round(2), round(answer, 5))
    return centers, answer


full = np.ones(len(z), bool)
centers, answer = trial(full)
for use in [z != 25, (z < 175) | (z > 325), (z < 475) | (z > 625), z < 775]:
    trial(use)
for shift in [-10, 0, 10]:
    print(
        "Upper shift",
        shift,
        round(abs(responses(16, 125)(centers - 460 + [0, shift]).sum()), 5),
    )
for peak in [457, 460, 463]:
    print("Middle apex", peak, round(abs(responses(16, 125)(centers - peak).sum()), 5))
for order in (12, 20):
    trial(full, order)
_, changed = trial(full, trace=2 * profile + 3 - z / 500, start=(475, 735))
assert abs(changed - answer) < 1e-6
print("Ratio of the measured total phases", 0.5533 / 0.547870)
```

The 2014 rows give the number of readings, the two inferred centers and their
separation. The 2015 rows end with the ratio instead. The four omissions are in
order from the bottom of the figure to the top. The last three trials change
quadrature order twice and transform the entire profile once.

```text
2014 12 [356.74 567.51] 210.77
2014 24 [358.07 576.88] 218.81
2014 12 [243.96 691.44] 447.48
2014 24 [245.83 689.45] 443.62
2015 24 [495.05 681.41] 1.01737
2015 23 [495.32 681.45] 1.01909
2015 17 [500.09 685.59] 1.03653
2015 17 [487.84 692.29] 0.92111
2015 15 [492.06 674.56] 1.01891
Upper shift -10 1.05063
Upper shift 0 1.01737
Upper shift 10 0.97869
Middle apex 457 1.02729
Middle apex 460 1.01737
Middle apex 463 1.00608
2015 24 [495.05 681.41] 1.01737
2015 24 [495.05 681.41] 1.01737
2015 24 [495.05 681.41] 1.01737
Ratio of the measured total phases 1.0099111102998888
```
