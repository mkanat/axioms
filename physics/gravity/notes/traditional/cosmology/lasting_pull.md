# Are galaxies still being pulled?

> **[Traditional physics and experiments](../README.md)** · Motions are tested
> against a dynamical model of expanding matter and measured growth.

[Gravity](../../../README.md) ·
[Expansion and structure](../../topics/cosmology.md)

Give the matter in the early universe a push toward its denser regions. Let the
universe keep expanding. Could the motion we see toward concentrations of matter
today be what's left of that first push?

We can test this without knowing how hard the initial push was, what produced
the expansion or the value of $G$.

## How to recognize coasting

[Draw the expanding universe](expansion.md) with the average galaxy at rest.
Call the factor by which material distances have expanded $a$. Set it to one
today. The light we see at redshift $z$ was emitted when $a=1/(1+z)$.

Now let a galaxy move slowly through that arrangement. On each tick it takes a
step $dx/dn$ in the drawing. A nearby material ruler measures the step
$u=a\,dx/dn$. In the [proposed Rule](../field/ten_velocities.md), if nothing
pulls the galaxy sideways or along its way and the background is spatially
uniform, it keeps its momentum. At low speeds that means it keeps **$a u$**. If
the universe doubles in size the measured speed halves.

So what would we look for in a survey? The extra motions change the redshifts of
galaxies as seen along the line of sight. Survey teams compare the apparent
clustering along and across that line. They report a number $B$ that measures
how fast matter flows toward the concentrations. In the standard convention it
is called $f\sigma_8$.

We are testing a coherent flow on large scales. Take one common pattern of
density and velocity divergence with amplitudes that can change from epoch to
epoch. The test leaves out random motions within bound objects and independent
patterns of initial density and velocity.

There are two conversions to make. The survey measures the flow in units of the
expansion rate $H$ and on a scale fixed in the drawing. That scale is $a$ times
as long in material units as it is today. So the measured speed associated with
that pattern is proportional to $aHB$. Coasting would keep $a^2 HB$ constant.

The survey also reports a radial measure $y=D_H/r_d=c/(H r_d)$, using the same
[early ruler](expansion.md#use-a-ruler-of-unknown-length) $r_d$ at each
redshift. Therefore a coasting universe must keep

$$
\boxed{p(z)=\frac{B(z)}{y(z)(1+z)^2}}
$$

constant. We can try **every** starting value.

![The measured ratio falls toward earlier epochs in both surveys. The four SDSS points decrease from 10.49 to 5.68 and the DESI measurements follow a similar trend.](../../figures/lasting_pull.svg)

_Figure 1._ Earlier epochs are on the right. Points shifted slightly sideways
for readability. The bars use first-order error propagation. The tests below
work on the original measured quantities. DESI uses a different smoothing
convention. We allow a separate starting value for each survey.

## Try the measurements

Use the joint distances and velocities from the
[completed SDSS survey](https://arxiv.org/abs/2007.08991). For the four redshift
bins, the plotted numbers are 10.49, 8.97, 8.30 and 5.68. A constant near 7.71
does best. It still leaves a squared discrepancy above 16.52 including the
reported correlations.

Under the Gaussian error model in the
[released tables](https://github.com/CobayaSampler/bao_data/tree/b7b8a36e9bccb063081f811f323cada21ab5fbdd),
the probability of a discrepancy that large or larger under coasting is **at
most 0.24%**. This calculation takes the supplied galaxy and quasar blocks as
independent. If we allow arbitrary correlations between redshift bins the bound
becomes **2.03%**. With just the three galaxy measurements the test is
inconclusive.

We can check that last weakness with [DESI](https://arxiv.org/abs/2411.12021).
Their samples include two groups of galaxies at redshifts 0.510 and 1.317. With
the acoustic distances included we find 11.23 and 5.07. The two groups alone
pull the allowed values apart. Allow for having searched all six bins and for
unknown correlations among them. The probability bound is **2.60%** in their
Gaussian approximation. Dropping the extra acoustic information makes the
corresponding bound about 51%. Both treatments use the same sky. We keep their
results separate.

We set aside this version of the early push. The result depends on the linear
interpretation of the measurements, on the treatment of how galaxies trace
matter and on the survey error models. It is conditional on those choices. These
percentages are tail bounds for specific comparisons, with no survey-wide or
research-program-wide discovery significance claimed.

## What follows?

The [smooth Rule](../field/falling_probes.md) makes a stronger prediction. The
increase in $a u$ toward concentrations of matter should be related to the
bending of light by the same concentrations. We can compare those observations
[without knowing the initial strength of the motion](light_and_motion.md).

Forming the observed structures from the fluctuations seen in early radiation is
a further test. The [absolute comparison](growing_structure.md) gives a less
tidy result. In particular, the quasars that help us reject coasting also
present a problem for the size of the pull in one standard analysis.

[Calculation and data](../checks/coasting.md) ·
[Sources](../verification.md#galaxy-motions-and-light)
