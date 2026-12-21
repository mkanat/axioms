# Can an orbit predict a ring?

> **[Traditional physics and experiments](../README.md)** · The ring comparison
> uses observed rotation and a lens model.

[Gravity](../../../README.md) ·
[Galaxies and unseen matter](../../topics/galaxies.md)

A galaxy can be both a moving system and a lens for a source behind it. Take the
measured speeds in one such galaxy and ask how far apart the light rays should
appear. We can do this
[without assigning a mass to the galaxy or a strength to gravity](bending_by_orbits.md).

For SDSS J2141−0001 a simple model gives a radius of **0.912 arcseconds**. The
published lens fit gives **$0.89^{+0.05}_{-0.08}$**. That looks good until we
try the same model on the rest of the observations.

## Use the outer motion to predict the bending

[Dutton and colleagues](https://academic.oup.com/mnras/article/417/3/1621/1083789)
give a rotation curve from line emission and an independent fit of a flattened
lens to an arc. Try a spherical mass distribution with an extended region of
constant circular speed $V$. Use a thin inclined disk of gas to trace the
orbits. For the first calculation extrapolate the flat curve over the whole ray.

The observed velocities are lower than the circular speed. We have to project
each motion onto the line of sight and average over the light entering the slit.
Use a disk inclination with cosine 0.2, an exponential brightness scale of 1.51
arcseconds, a slit one arcsecond wide and seeing of 0.60 arcseconds. Treat each
sample as a bin 0.593 arcseconds long. These are
[modeling choices](../checks/spirals.md) based on the observations. The
brightness of the emitting gas is especially uncertain.

Use only the six samples beyond two arcseconds, following the authors' cut. The
best constant speed is 285.6 km/s. For the measured redshifts 0.1380 and 0.7127
the [distance fit](../cosmology/expansion.md#try-the-whole-distance-curve) gives
$D_{ls}/D_s=0.7751$. For a centered source the predicted angle in radians is

$$
\theta_E=2\pi(V/c)^2D_{ls}/D_s.
$$

This gives the 0.912 above. The comparison is approximate even if every velocity
is right. The reported angle is the circularized scale of an **elliptical** fit
with axis ratio $0.42^{+0.17}_{-0.12}$. It is not an observed circular ring. In
that flattened model the authors infer $254^{+15}_{-18}$ km/s from the lens.
Their joint disk, bulge and halo fit gives $289\pm4$ km/s at 2.2 disk scale
lengths.

## Check what we left out

![Predicted and measured line velocities in the spiral lens. The extrapolation of the outer fit passes well above the measurements in the shaded center.](../../figures/spiral.svg)

_Figure 1._ The line is the prediction after inclination, brightness, seeing and
slit averaging. The shaded measurements did not enter the fit. The dashed
vertical line locates the circularized lens scale.

Even the outer six points give a squared discrepancy of 12.71 for five degrees
of freedom, a 2.6% upper tail with independent Gaussian errors of the stated
sizes. At 1.185 arcseconds our prediction is 206 km/s, compared with
$153.8\pm2.9$. Refitting the constant speed to all ten points gives a squared
discrepancy of 369. Allowing the speed to rise smoothly as $Vr/\sqrt{r^2+r_c^2}$
still gives 90 with two fitted parameters. We discard these descriptions of the
full set of readings.

The researchers explicitly warn that extinction, a star-forming ring and the
uncertain distribution of line emission make the central corrections unreliable.
The discrepancy is a failure of the joint assumptions. It doesn't locate a
failure of the gravitational equation.

## Could we change just the mass profile?

There is a way to try every nonnegative spherical density at once. Keep the disk
and slit model. Now allow the circular speed to rise and fall as much as the
enclosed mass condition allows. For the moment take 0.89 arcseconds literally as
a spherical ring.

Along the light ray, average $V^2$ with respect to the
[local angle](bending_by_orbits.md#follow-the-light) on the part **outside**
5.333 arcseconds, the last measured point. Take the square root. How large must
this outer speed be to supply the rest of the bending?

| Allowed changes to each reported velocity  | Lower bound on the outer speed |
| ------------------------------------------ | -----------------------------: |
| None                                       |                       425 km/s |
| Up to one quoted error in either direction |                       364 km/s |
| Up to two quoted errors                    |                       287 km/s |
| Up to three quoted errors                  |                       173 km/s |

The [calculation](../checks/spirals.md#bound-a-whole-family-of-profiles) uses a
fixed numerical model of the slit. It writes the square root of enclosed mass as
a sum of positive steps and bounds each step's contribution to the light path
using the velocity readings. The numbers are necessary conditions, with
rounding. The rows are simultaneous allowances, **not confidence levels**.

The central readings would need an unusually fast exterior compared with the
outer disk. But taking the angular scale to be 0.81 instead of 0.89 lowers the
second row to 224 km/s. Sampling at the slit centers instead of averaging over
the length of a bin removes even that row's positive bound at 0.89. Changing the
inclination model can invalidate the particular inequality we used. The observed
flattening alone justifies treating this as a warning against the spherical
interpretation.

We have a separate reason to be wary of extrapolation.
[Reyes and colleagues](https://academic.oup.com/mnras/article/425/4/2610/1076383)
combine optical motion estimates with halo masses inferred from weak lensing. In
three bins they infer optical speeds divided by speeds at the halo radius of
$1.27\pm0.08$, $1.39\pm0.06$ and $1.27\pm0.08$. An indefinitely flat total curve
would give one. The estimates use an optical calibration and a halo model. They
are population results, so they supply no hard upper bound for this particular
object.

## A failure that changing the density cannot repair

In the radio lens [B1933+503](https://arxiv.org/abs/1110.2536) consider the
three images of the compact core in system VI. In a single spherically symmetric
lens the deflection points along a radius. For a source off the axis, the
source, center and all images must then lie on a single line on the sky. Exact
alignment produces rotationally symmetric rings, incompatible with three
isolated bright images of a point source.

The measured positions in arcseconds are $(0.4459,0.4945)$, $(-0.3874,0.1635)$
and $(-0.3959,-0.2985)$. The shortest altitude of their triangle is 0.3305
arcseconds. The narrowest strip covering a triangle has this width. To put all
three on one line, **at least one** position must move by at least 0.1652
arcseconds. The largest quoted position uncertainty is 0.0023 arcseconds.

This rules out the isolated spherical description for that image pattern,
regardless of the radial profile. The galaxy has a visible disk, and surrounding
matter can also contribute shear. The observations require us to keep the
directions of the sources when applying the Rule to actual lens images.

[Calculations](../checks/spirals.md) ·
[Source record](../verification.md#motion-at-a-crossing)
