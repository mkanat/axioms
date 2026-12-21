# Can we fix a galaxy by making gravity stronger?

> **[Traditional physics and experiments](../README.md)** · The rotation test
> uses galaxy data, assumed mass profiles and an orbital model.

[Gravity](../../../README.md) ·
[Galaxies and unseen matter](../../topics/galaxies.md)

[The proposed Rule](../field/falling_probes.md) ·
[Data and calculation](../checks/galaxies.md)

Take two circles around the same galaxy. At the outer circle the pull of the
stars is weaker. So is the pull of the gas. We might still find that something
moving in the outer circle goes faster. It has farther to go before it has to
turn through the same angle.

How much farther? A body moving in a circle needs an inward acceleration
$v^2/r$. Multiply each pull by $r$ **before** we compare the two circles. Now
the contributions have units of speed squared and add directly. We can check
whether going farther is enough.

## A galaxy with two measured sources

[UGCA 442](https://arxiv.org/abs/1606.09251) is a small galaxy with a lot of
gas. Here are two rows from the
[SPARC mass models](https://astroweb.cwru.edu/SPARC/MassModels_Lelli2016c.mrt).
Speeds are in kilometers per second. The last two columns are the speeds each
source would sustain on its own, with the authors' reference normalizations.

| Radius in kiloparsecs | Observed speed |   Gas | Stars |
| --------------------: | -------------: | ----: | ----: |
|                  2.11 | $41.00\pm1.74$ | 19.65 | 13.60 |
|                  6.33 | $56.50\pm0.65$ | 16.75 | 10.62 |

The two visible contributions **still decrease** after accounting for the larger
circle.

Give the gas and the stars any two nonnegative weights $a,b$. Keep them fixed
between the circles. A change of gravitational strength is included in that
freedom. So is a change in the mass we assign to a given amount of starlight.
The
[weak-field equation](../strength/source_strength.md#how-the-source-enters-the-new-rule)
would give

$$
v_{\mathrm{in}}^2=a\,19.65^2+b\,13.60^2,\qquad
v_{\mathrm{out}}^2=a\,16.75^2+b\,10.62^2.
$$

The gas contribution falls by the smaller fraction. So even if we put **all**
the weight on the gas,

$$
v_{\mathrm{out}}\leq \frac{16.75}{19.65}v_{\mathrm{in}}.
$$

From 41 we can get at most **34.95**. The measured speed is **56.50**. Even
raising the first speed by three quoted errors gives a ceiling of 39.40.
Lowering the second by three gives 54.55.

We can also say how much pull must be missing. Suppose the extra contribution
pulls inward at both radii. Giving the visible components credit for _all_ of
the inner motion can only overestimate their contribution at the outer radius.
There the extra fraction must be at least

$$
1-\left(\frac{16.75}{19.65}\frac{41}{56.5}\right)^2
=0.617.
$$

That's **62% of the inward acceleration** using the central values, or at least
48% with both speeds moved by three errors. These are bounds under the profile
assumptions. No gravitational constant, distance scale, or common inclination
correction appears in them. The original profiles were computed using the
inverse-square law and the observed distributions. We are testing the shapes
that law produces.

![Two speed profiles normalized to 41 km/s at 2.11 kpc both fall below 35 at 6.33 kpc. The observation is 56.5.](../../figures/galaxy_speeds.svg)

_Assign the whole 41 km/s at 2.11 kiloparsecs to each source in turn. Any fixed
nonnegative mixture matching that speed has to lie between the two curves at
every measured radius. The dots show the eight SPARC speeds with one quoted
error. Lines join the sampled radii._

## How good are the two profiles?

[Côté, Carignan and Freeman](https://iopscience.iop.org/article/10.1086/316883/fulltext/990477.text.html)
inferred the rotation from velocities along the line of sight. They considered
differences between the two sides and corrected for the internal motion of the
gas. SPARC used its own photometry and error estimates. The listed speed errors
exclude systematic inclination errors. A change in tilt with radius could
matter. So could a varying stellar population, missing gas, departures from
circular motion or an error in the gas map.

Try making the gas contribution to squared speed 20% larger at the outer circle
and 20% smaller at the inner one. Let every other contribution vary as
favorably. Also give the observations another 5% of speed in either direction on
top of the three errors. Our minimum extra fraction for UGCA 442 drops to
**5%**. These allowances are choices for testing sensitivity. They aren't
measured error bars.

## How often does this happen?

Take all 175 disks in SPARC. Follow the authors' cuts on inclination and
quality, leaving 153. Use **every measured radius**. For this test each galaxy
gets its own weights for gas, disk and bulge where present. A gas ring can pull
outward on a point inside it. SPARC gives the corresponding speed a negative
sign, so we add $v|v|$ for each component. The question is whether any choice of
weights works simultaneously at every radius.

| Allowance at every radius                                  | Galaxies with no solution out of 153 | Of the 93 highest quality |
| ---------------------------------------------------------- | -----------------------------------: | ------------------------: |
| One quoted speed error                                     |                                  122 |                        80 |
| Three speed errors                                         |                                   61 |                        39 |
| Five speed errors                                          |                                   37 |                        26 |
| Three errors and 10% on each contribution to squared speed |                                   32 |                        22 |
| Three errors and 20% on each contribution                  |                                    9 |                         7 |
| Three errors, 20% on contributions and 5% on speeds        |                                    5 |                         5 |

This is an interval test. Rows can have correlated errors, and galaxies with
more measurements have more chances of a miss. These counts are not confidence
levels. The five in the last row include D631-7, for which the authors had to
assume an exponential gas distribution. Their
[paper](https://arxiv.org/abs/1606.09251) also discusses the general omission of
molecular gas. The [calculation](../checks/galaxies.md) lists the five by name.

We can discard a simple idea. More Entities per unit of starlight everywhere in
a galaxy, or a stronger pull per Entity everywhere, cannot generally account for
these curves. We need a different distribution of sources, a change in how the
pull depends on that distribution, or a failure of the other assumptions in the
comparison.

## What can we do with one extra source?

Try a sphere of unseen material. In the same weak-field limit its contribution
to $v^2$ is $M(r)/r$, where $M(r)$ is the strength inside the circle. Material
outside it makes no contribution. Try three increasingly permissive guesses.

1. **A flat contribution.** Give the sphere the same contribution to squared
   speed at every measured radius. This requires $M(r)$ proportional to $r$ over
   that range.
2. **Density never increases outward.** The amount added per unit of volume can
   decrease. Thus $M$ must be nondecreasing and concave when plotted against
   $r^3$. Join consecutive measurements with straight lines on this plot. Each
   slope describes the average density in a shell.
3. **Any nonnegative density.** Now the slopes can increase too. We need only
   that $M$ never decreases.

We can test every profile in each class at once. For the second class, stack
uniform balls of different radii. A ball ending at $R$ with total strength one
contributes $\min((r/R)^3,1)/r$ to squared speed. Use one possible ending at
each measured radius. Any decreasing sequence of shell densities can be made by
adding these balls with nonnegative weights. The weight of each ball divided by
its volume gives the drop in density at its edge. For the third class, stack
shells instead.

| Additional contribution                      | Galaxies with no solution within three speed errors |
| -------------------------------------------- | --------------------------------------------------: |
| None                                         |                                                  61 |
| Flat                                         |                                                  48 |
| Sphere with density never increasing outward |                                                   1 |
| Sphere with arbitrary nonnegative density    |                                                   0 |

The one miss is UGC 06787. It disappears under the extra allowances above. Even
UGCA 442 fits with a decreasing density. But we have been extraordinarily
generous. The weights can include **zero** for the visible components. Keep the
catalog gas normalization and take the authors' illustrative stellar
mass-to-light ratios of 0.5 for disks and 0.7 for bulges. Then the last two rows
have **18 and 16** misses. An added inward pull can't fix an excess already
supplied by the visible material.

## Does that predict the outside of a galaxy?

Set aside the speed measurements in the outer quarter of each list. Keep the
radii and the visible profiles. Allow the same three errors on each retained
speed and let each visible weight vary freely again. Find the smallest and
largest possible speeds at the last point.

For UGCA 442 we use the first six speeds. The final speed has to lie in one of
the following ranges depending on the proposal.

| Extra source                                 | Allowed outer speed in km/s |
| -------------------------------------------- | --------------------------: |
| None                                         |              36.87 to 39.40 |
| Sphere with density never increasing outward |              36.87 to 88.29 |
| Sphere with arbitrary nonnegative density    |   36.87 with no upper limit |

The last row shows why adding enough material can be an empty success. We can
always put another shell beyond the last point we used.

The middle proposal gives a finite interval containing the actual final speed
for **all 153 galaxies**. But the median width divided by that speed is **83%**.
Take the midpoint as an illustrative guess and the median absolute fractional
error is 10.4%. Simply repeating the last speed we used gives **4.7%**. The
density restriction doesn't select a good point forecast by itself. We haven't
predicted how the material came to be there.

## Where is the pull when the gas separates from the stars?

In the [Bullet Cluster](https://arxiv.org/abs/astro-ph/0608407), two groups of
galaxies passed through one another. The hot gas was left behind. We have
another way to locate the pull there. It changes how light from more distant
galaxies reaches us.

In the smaller group, sum the published estimates for hot gas and stars in equal
apertures. Around the plasma peak we get $5.8+0.12=5.92$ in units of a trillion
solar masses. Around the brightest cluster galaxy we get $2.7+0.58=3.28$. **The
lensing peak is near the galaxy.** Both groups show the displacement. The
authors report an eight-standard-deviation spatial offset in their
reconstruction. Their table subtracts different backgrounds from the two lensing
measurements. One can't simply divide those entries to measure the extra
fraction.

An extra population that moves through the collision with the galaxies is a
candidate. Any alternative has to explain where the light bends as well as the
moving gas. An increase in the strength assigned to all visible matter would
leave its peaks where they were.

[Reproduction](../checks/galaxies.md) · [Source record](../verification.md)
