# Can we put the early ruler next to a nearby star?

> **[Traditional physics and experiments](../README.md)** · The early ruler is
> compared with nearby distance measurements using a cosmological model.

[Gravity](../../../README.md) ·
[Expansion and structure](../../topics/cosmology.md)

[Our earlier comparison](distance_bound.md) used supernovae at or beyond
redshift 0.510. That is how far away we had to go to find the first purely
transverse measurement in the DESI survey. But many of the best measured
exploding stars are much closer.

A [restriction on expansion](hidden_speeds.md) gives us a way to reach back to
those stars. It works for any mixture of cold matter, freely moving matter at
intermediate speeds and radiation, together with a constant background, in a
flat expanding universe.

Here is an example. Write $X$ for transverse distance in acoustic ruler lengths
and $Y=c/(Hr_d)$ for the radial measurement in the same units. In every such
universe,

$$
X(0.100)\ \ge\ 0.245752\,X(0.510)-0.025334\,Y(0.706)
$$

up to rounding the coefficients. The [survey](https://arxiv.org/abs/2503.14738)
gives **$2.846\pm0.042$** on the right. With the early estimate of 147.09
megaparsecs per ruler, the central value requires a transverse distance of at
least 419 megaparsecs. A calibrated supernova at that redshift could test the
prediction.

## Draw a line from the nearer interval to the far end

Set $x=(1+z)^4-1$. We found that $H^2$ is concave in $x$. Taking the reciprocal
square root makes $Y$ convex in $x$. Its graph lies below each chord.

A transverse measurement $X_i/z_i$ is the average of $Y$ between 0 and $z_i$ in
redshift. Write $m_i$ for the corresponding average of $x$,

$$
m_i=\frac{(1+z_i)^5-1}{5z_i}-1.
$$

Let $0<z_l\le z_i\le z_j$ and write $x_j=x(z_j)$. For the first interval from
zero through $z_l$, the mean $X_l/z_l$ is at least $Y$ at its mean position
$m_l$, by convexity. Draw a line from $(m_l,X_l/z_l)$ to $(x_j,Y_j)$. Between
$z_l$ and $z_j$ this line lies above the curve. Over the first interval its
**average** agrees with the actual average by construction. Therefore the line
at $m_i$ lies at least as high as $X_i/z_i$. Rearranging gives

$$
\boxed{\frac{X_l}{z_l}\ge
(1+r)\frac{X_i}{z_i}-rY_j,\qquad
r=\frac{m_i-m_l}{x_j-m_i}.}
$$

This gives the first example. No present expansion rate, matter fraction or
value of the uniform background entered it.

## Give the long interval less weight

There is a family of valid comparisons. Choose any $b\ge0$ and put

$$
w(z)=(1+bx)^{-1/2},\qquad v(z)=\frac{x}{1+bx},
\qquad F(v)=Y(z)/w(z).
$$

Then $F$ is convex in $v$. Indeed if $g(x)=Y^{-2}$ then
$F^{-2}=(1-bv)g(v/(1-bv))$ has second derivative $g''(x)/(1-bv)^3\le0$. Apply
the same decreasing convex reciprocal square root. Now replace $z_i$ in the
averaging denominator by $A_i=\int_0^{z_i}w\,dz$. Replace $m_i$ by the mean of
$v$ with weights $w\,dz$. Use $v_j$ and $Y_j/w_j$ at the right end. The same
line argument applies.

DESI's first point, at 0.295, is a volume distance $V=(zX^2Y)^{1/3}$. Divide by
$V_*=(z A^2 w)^{1/3}$. The result is a geometric mean of $X/A$ twice and $Y/w$
once. The corresponding arithmetic mean is at least as large. Its average
position is $(2m+v)/3$. We can use $V/V_*$ on the right of the lower bound in
place of that arithmetic mean, with this adjusted position. This uses an
additional observation without fitting an expansion history.

We use $b=1/6$ as a reference that reduces the weight at the high end. This is a
choice in the test. Every $b$ gives an inequality for **the same class of
universes**. We tried other choices as a check.

## Compare with the stellar distances

Take [Pantheon+ and the Cepheid calibration](two_distances.md). Use the same 77
calibrator entries as before. Use the reported covariance to choose nonnegative
weights of minimum variance for their mean. Use equal weights for the distant
supernovae in each row.

- Up to 0.295 average four bounds, using the volume point and the first
  transverse point, each paired with either of the first two radial measurements
  at 0.510 and 0.706.
- Through 0.510 use the two bounds from the first transverse point.
- Farther away use the [ordinary distance chord](distance_bound.md) between
  adjacent transverse measurements. In these models $H$ is nondecreasing with
  redshift, so that chord gives a lower bound too.

For each light curve we now have a lower bound on the number of rulers and an
estimate of distance in megaparsecs. Their ratio gives an upper bound on the
ruler length. We average in logarithms, keeping the common errors from the
calibration and the shared survey measurements.

| Redshift interval | Light curves | Estimated bound in Mpc | Upper limit in Mpc |
| ----------------- | -----------: | ---------------------: | -----------------: |
| 0.023 to 0.150    |          496 |                 135.99 |             145.56 |
| 0.023 to 0.510    |        1,172 |                 135.17 |             144.02 |
| 0.510 to 2.330    |          199 |                 134.63 |             142.93 |
| 0.023 to 2.330    |        1,371 |                 135.09 |             143.44 |

The last column uses the one-sided tail of three standard deviations for each
row separately. The
[error calculation](../checks/free_expansion.md#uncertainty-of-the-ruler-bound)
allows for the nonlinear logarithm, uses the survey covariances and assumes
Gaussian errors independent **between** the two surveys. The rows overlap. We
explored multiple comparisons, so these are individual limits.

## What could change the conclusion?

The [early estimate](two_distances.md) of $147.09\pm0.26$ Mpc assumes a
particular model **before** the stars formed. We have used its central value
only as a comparison. A different early inventory could change the ruler itself.

- With the simple unweighted line $b=0$ the last upper limit becomes 145.57 Mpc.
  With $b$ from 0.10 through 0.30 in steps of 0.05 the limits range from 143.44
  to 144.45. A poorly placed line can lose most of the information. For $b=1$
  the limit is 165.29.
- Exclude the volume point, keeping both radial measurements. The limit becomes
  144.12. Give the calibrators equal weights as well as the other supernovae,
  retaining all the distances, and it becomes 145.74.
- Restrict the nearby sample to the 277 light curves flagged for the SH0ES
  Hubble flow and use nonnegative weights minimizing their calibrated magnitude
  variance. Their limit is 144.55.
- If we allow arbitrary correlations between the surveys under joint Gaussian
  errors, the last limit in the table becomes **147.05**. That is effectively at
  the early value. The 199 more distant light curves alone give 145.38 with that
  precaution. Conversely, weighting all the light curves by both covariance
  models at a fixed reference gives 142.65 under independence and 145.15 with
  arbitrary correlation.

This is evidence against resolving the scale difference **solely by
redistributing the velocities** of conserved, freely moving populations during
the observed expansion. It depends on the stellar calibration, unchanging
standardized luminosity, the treatment of redshifts and photon propagation, and
the survey's distance estimates. We have also assumed flat geometry. It leaves
several possible origins of the discrepancy open.

[Reproduce the bounds](../checks/free_expansion.md) ·
[Source record](../verification.md#expansion-with-arbitrary-speeds)
