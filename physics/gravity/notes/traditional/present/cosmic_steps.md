# How far could a charged particle get?

> **[Traditional physics and experiments](../README.md)** · The flight limit
> uses a specific dispersion law and observations of energetic particles.

[Gravity](../../../README.md) ·
[The present and finite Changes](../../topics/present.md)

[Grouping free steps](grouping_a_step.md) · [Calculations](../checks/showers.md)

On May 27, 2021 the Telescope Array in Utah saw an air shower. The team
estimated an energy of **244 EeV** for the incoming particle. One EeV is
$10^{18}$ electron volts. Its ground signal strongly disfavored a photon. The
detectors couldn't say whether a proton or a heavier nucleus had arrived.
[The event report](https://arxiv.org/abs/2311.14231)

There is an interesting way in which a choice about the present could have
prevented that particle from getting here.

## A Rule with a measurable tick

Take a mode of a free system. In reference conditions try changing its amplitude
$Y$ at each new mark by the simplest centered second difference.

$$
Y_{n+1}-2Y_n+Y_{n-1}=-\frac{x^2+\mu^2}{S^2}Y_n,\qquad
x=|p|c,\qquad S=\frac{\hbar}{\tau}.
$$

Here $\mu$ is the rest term in energy units and $\tau$ is the duration of one
tick. We have assumed the usual low-energy relation between momentum, frequency
and rest energy. We have made **no spatial grid**. Apply the same Rule to light
with $\mu=0$.

The squared frequency of a repeating sequence is easy to check. Substitute
$Y_n=\exp(-inE/S)$ and take the branch connected to low energies.

$$
4S^2\sin^2\frac{E}{2S}=x^2+\mu^2,\qquad
E=2S\arcsin\frac{\sqrt{x^2+\mu^2}}{2S}.
$$

This is a new physical guess. Repeating marks alone don't require it. Above
$\sqrt{x^2+\mu^2}=2S$ the recurrence has a growing solution. Even below the
limit its $E$ is not additive for [free copies](grouping_a_step.md). Test it
anyway for **particular carriers** to which the Rule might apply.

A packet moves at the group speed $v$. Compare it to the speed $c$ of very low
energy light.

$$
\frac vc=\frac{\partial E}{\partial x}
=\frac{x}{\sqrt{x^2+\mu^2}}\,
  \frac{1}{\sqrt{1-(x^2+\mu^2)/(4S^2)}}.
$$

At first the rest term keeps the speed below $c$. As $x$ grows the second factor
wins. The exact crossing in momentum units is

$$
x_{\mathrm{cross}}^2=2\mu S-\mu^2.
$$

A sufficiently fast charge can now shed a little energy and momentum by emitting
a photon in empty space. In the limit of a soft photon the energy lost per unit
momentum along the emission direction is $v\cos\theta$. A photon costs $c$. The
condition $v\cos\theta=c$ has a solution. Applying the same recurrence to the
photon leaves its **soft** speed unchanged.
[Maccione et al.](https://arxiv.org/abs/0902.1756)

We assume ordinary energy and momentum conservation on this branch, ordinary
soft photon emission, and that our laboratory moves slowly relative to the
reference frame of the update. A rule that conserved only a wrapped phase, for
instance, would need its own interaction calculation.

## The same nucleus, two predictions

Set $\chi=1$ in our [gravity normalization](../strength/source_strength.md) and
use the observed strength. This gives the **conditional** Planck tick and
[$S=1.220890\times10^{28}$ eV](https://arxiv.org/abs/2409.03787). We are testing
the joint guess, so it is appropriate here to use the measured strength. We have
gained no independent prediction of that strength.

For a nucleus of mass number $A$, use $\mu\simeq A m_p c^2$. For this first test
ignore binding and the proton-neutron difference. Suppose $N$ equal parts at the
same velocity carry equal shares of the rest term and momentum. Adding the $N$
energies replaces $S$ by $NS$ in the equation for the whole system. This is the
same leading suppression by $1/N^2$ that occurs in
[a nuclear calculation](https://arxiv.org/abs/1101.2903). A nucleon can itself
be a Collection. $N$ counts equal contributions in this hypothesis.

| Primary     | One update for the whole nucleus | One per nucleon |
| ----------- | -------------------------------: | --------------: |
| Proton      |                         4.79 EeV |        4.79 EeV |
| Helium-4    |                         9.57 EeV |        19.1 EeV |
| Nitrogen-14 |                         17.9 EeV |        67.0 EeV |
| Iron-56     |                         35.8 EeV |         268 EeV |
| Uranium-238 |                         73.8 EeV |       1,139 EeV |

At these momenta we can use $E\simeq x$ in the table. The small speed difference
needs the full calculation.

The quoted uncertainties on the Utah event are $\pm29$ EeV statistical and
$+51,-76$ EeV systematic. Subtract both downward amounts as a stress test. Even
**139 EeV** exceeds every entry in the middle column. Allow only the energy loss
in one narrow band of soft photons, from 0.5 to 1 GeV. Even giving the uranium
nucleus only one unit of effective charge, the estimated distance to go from 278
to 139 EeV is at most about **0.011 parsec**.
[Calculation and assumptions](../checks/showers.md#loss-of-energy)

Drop the whole-nucleus choice for ordinary charged nuclei traveling astronomical
distances. This uses a propagation assumption. We have no measured distance to
the accelerator, and the argument wouldn't cover a local secondary produced
close to Earth or an exotic neutral primary.

A 244 EeV iron nucleus in the second proposal could reach us. It would need at
least 47 equal shares to stay below threshold. A proton at the same energy would
need about 2,600. Adjusting the number after seeing the shower would give up the
prediction.

## Is the population too light?

We can test a whole set of showers without guessing the mass of each one. Let
$E_*=4.7865$ EeV. To make the long flight requires approximately

$$
E^2\le E_*^2 A N .
$$

Take logarithms and average over any set of events. The result is a bound on the
**geometric** mean number of shares. It also works if that number varies among
nuclei of the same kind.

$$
\langle\ln N\rangle \ \geq\
2\langle\ln(E/E_*)\rangle-\langle\ln A\rangle.
$$

For $N=1$ this requires a geometric mean mass number of at least
$(E_{\mathrm{geom}}/E_*)^2$. For $N=A$ it only requires $E_{\mathrm{geom}}/E_*$.
These tests are necessary. A heavy nucleus in one shower can't prevent a light
one in a different shower from radiating.

![The whole-nucleus prediction rises above the surface detector measurements. The prediction with a separate update per nucleon approaches them at the highest energies.](../../figures/air_showers.svg)

The points use the
[Pierre Auger surface detector data](https://www.auger.org/science/public-data/data-and-tables).
We took the exponential of the measured mean of $\ln A$. The two series use
different descriptions of the high-energy collisions that produce the air
shower. They use the same events.
[Mass estimates](https://arxiv.org/abs/2406.06315) ·
[Method](https://arxiv.org/abs/2406.06319)

At 97.7 EeV the requirements are **417** and **20.4** respectively. The two
estimates are **18.7** and **24.8**. Even taking 14% off the energy and
increasing each mean log mass by its upper systematic uncertainty and three
statistical errors leaves the first requirement well above either estimate. In
that stress test the minimum number of equal shares on average is still about
five to six, depending on the collision model.

The second choice is close. There are two small misses among the fifteen central
estimates for EPOS and none for Sibyll. Neither miss survives even the energy
shift alone. The [fluorescence analysis](https://arxiv.org/abs/2605.12598) also
allows the second choice by this test.

### Are there protons where none should arrive?

The [fluorescence event list](https://doi.org/10.5281/zenodo.18024023) has 3,824
of 58,453 showers above the nominal proton threshold. Even after the same energy
decrease, 3,093 remain. We need to know which incoming particles were light.

Consider the bin from 7.94 to 10 EeV. Among the 10,000 published draws for the
fraction of protons, 16 give less than 1% protons with EPOS-LHC R. With Sibyll
2.3e the count is 1,470. This is a serious difference for a proposal expecting
no surviving distant protons at all.

And the four-species fit gives a zero proton fraction zero probability **before
looking at the measurements**. The positive fitted fractions alone cannot
establish a proton detection. Identifying a cutoff would need fits which allow
that boundary explicitly, other light nuclei, migration between energy bins, a
propagation model and an air-shower calculation consistent with the changed
physics. We don't use this fit to reject the nucleon choice or to claim it
works.

## What have we decided about the present?

The timing of the marks and the way a free body changes on a mark are different
questions. A centered second difference applied to whole nuclei fails this test
at the proposed tick. The [additive free step](grouping_a_step.md) avoids the
instability, passes the grouping test and forbids this energy loss altogether.
It still leaves $\chi\tau^2$ as the quantity a strength measurement determines.

[Calculation and data credit](../checks/showers.md) ·
[Source checks](../verification.md#charged-particles-and-the-tick)
