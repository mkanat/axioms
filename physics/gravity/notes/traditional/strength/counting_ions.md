# How few Entities could be in one ion?

> **[Traditional physics and experiments](../README.md)** · The count bounds
> depend on ion masses, spectroscopic or collision data and explicit assumptions
> about what a count represents.

[Gravity](../../../README.md) ·
[Source strength and inertia](../../topics/strength.md)

_Research notes, December 20–21, 2026_

We once tried
[1,000 Entities per atomic mass unit](entity_counts_and_the_2014_experiment.md).
That would give a lead-208 ion about 208,000 Entities. Adding one would increase
the count by about one part in 208,000.

Experimenters can distinguish two lead ions whose inertias differ by **less than
one part in a billion**. How could we get such a small difference with whole
Entities?

## What the experiment measures

Take two lead-208 ions, each with 41 electrons removed. One is in its ground
state. The other has a different arrangement of its remaining electrons, one
that lasts long enough to make the comparison.

In a magnetic field, the ion with more inertia circles more slowly.
[Kromer and colleagues](https://arxiv.org/pdf/2310.19365#page=3) alternated ions
in the same trap. The charges match. Interpolating between readings cancels a
steady drift of the magnetic field to first order. The ratio of the two
cyclotron frequencies gives

$$
\delta=\frac{\nu_{\mathrm{ground}}}{\nu_{\mathrm{excited}}}-1
=\frac{m_{\mathrm{excited}}-m_{\mathrm{ground}}}{m_{\mathrm{ground}}}.
$$

Their [combined result](https://arxiv.org/pdf/2310.19365#page=4) was
$\delta=(1.61\pm0.04)\times 10^{-10}$. An
[earlier experiment on rhenium ions](https://arxiv.org/pdf/2005.04892#page=3)
found a larger fractional difference, $(1.161\pm0.010)\times10^{-9}$.

## Allow the atoms to differ

Averages can fool us. Suppose one pair differs by a whole Entity and a thousand
other pairs have identical counts. Their average difference can look much
smaller than one Entity.

So we checked the **individual comparisons** in
[Figure 1c of the lead paper](https://arxiv.org/pdf/2310.19365#page=3). Each
point combines repeated readings of trapped ions. The same ions can contribute
to many points. We need just one actual pair for which

$$
0<\delta<6\times10^{-10}.
$$

How much room is there for error? We
[read the 181 vertical bars](../../checks/lead_ions.py) from the authors'
figure. Around each center, allow five times the plotted half-height on either
side, plus $1.7\times10^{-11}$ for systematics and rounding. The latter is just
over five times the larger of the two reported systematic uncertainties.

- The highest upper end is $5.33\times10^{-10}$.
- **28** intervals still lie entirely above zero, including readings from both
  traps.
- Even using six half-heights, **11** intervals stay above zero and all upper
  ends stay below $6\times10^{-10}$.

These margins illustrate sensitivity to errors. They are neither a law of nature
nor a statistical confidence level. We assume at least one of the positive
comparisons is accurate within its margin and concerns ions whose counts were
stable during the comparison.

## Count the smallest difference

Try a physical hypothesis. Let the inertia in the trap be proportional to the
same whole count as in the
[recoil Rule](../../rules/inertia.md#count-the-recoil). Write $m=\mu N$, with
the same $\mu$ for the two ions. The axioms alone don't tell us that a magnetic
field moves a Collection this way.

Write $N_g$ and $N_e$ for the two counts. A positive difference requires at
least one more Entity, so

$$
\frac{1}{N_g}\le\frac{N_e-N_g}{N_g}
=\delta<\frac{6}{10^{10}}.
$$

Thus **at least 1,666,666,667 Entities** would be needed in that ground-state
ion. Neither a mass in kilograms nor a gravitational measurement enters this
argument. It rules out our small example counts if the same proportionality
applies universally.

The experiment compares different ions. It doesn't show one ion gaining Entities
when it changes state. Another possibility is that a group's internal motion or
arrangement affects its measured inertia even at a fixed count. Then this count
bound need not hold.

## How much could one Entity pull?

Make one further assumption. Extend the same proportionality to the inertia of
the [gold source](ruler_limit.md#how-much-did-the-sphere-pull), and let all the
counted Entities contribute equally to its steady pull. We now use two
laboratory measurements.

The source had a
[mass of 0.0866 grams](https://arxiv.org/pdf/2611.08619#page=10). For a
conservative estimate take the trapped ion to have a mass below 209 grams
divided by the
[number in a mole](https://www.bipm.org/en/measurement-units/si-defining-constants).
The
[neutral lead-208 atom](https://physics.nist.gov/cgi-bin/Compositions/stand_alone.pl?ele=Pb)
has a mass of about 208 atomic mass units. We assume the measured ion is in that
mass range. The source then has at least about $2.49\times10^{20}$ times the
inertia of the ion. That requires about $4.16\times10^{29}$ Entities or more.

At distance $R$ the source produces a steady acceleration $K/R^2$. The
[gold-sphere measurements](ruler_limit.md#how-much-did-the-sphere-pull) give
$K\simeq5.84\times10^{-15}$ cubic meters per second squared. Divide by the
source count $N_s$ to bound the contribution of one Entity,

$$
\boxed{\frac{K}{N_s}=U\left(\frac h\tau\right)^2
\ \lesssim\ 1.4\times10^{-44}\ \mathrm{m^3/s^2}.}
$$

This estimate uses the weak steady pull. It does not depend on the
[failed rule for shrinking orbits](../early_orbits/two_doublings.md), a choice
of tick duration or a value of $G$. If we also keep the
[leading orbital turn and the interpretation of the pulsar distances](ruler_limit.md#what-speed-does-one-gap-per-tick-represent),
then $h/\tau$ is at least about the speed of light. That would put $U$ below
about $1.6\times10^{-61}$ meters. The estimate concerns the first ruler. We can
still subdivide it.

## Why the count is still open

Suppose all our observations agree with some set of counts. Now double every
count and halve both $\mu$ and $U$. Every inertia, recoil ratio and steady pull
we used stays the same. The same trick works with any positive integer
multiplier.

Even an exact measurement of a tiny difference would leave us asking how many
Entities made up the difference. An independent reason for **one** would turn
the inequality into an equation. A smaller error bar alone cannot do that.

[Reproduce the calculation](../../checks/lead_ions.py) ·
[Source checks](../verification.md#individual-ion-comparisons)

## Could a count tell us how long a tick lasts?

Take one reference Collection of measured inertia $m$ and unknown count $N$. Try
a Rule. Give it **one radian of rest phase in as many ticks as it has
Entities**. Suppose its source strength in signal gaps equals its phase
increment per tick. In the notation of
[the kilogram question](source_strength.md#an-attempt-to-set-the-coefficient-to-one),

$$
b=M=\frac1N,\qquad b=\frac{mc^2\tau}{\hbar},
\qquad
\boxed{G_{\mathrm{trial}}=\frac{\hbar c}{(N m)^2}.}
$$

This uses the count twice. It assigns a strength and it supplies the comparison
between ticks and material seconds. Neither the choice of reference nor the rule
for a radian follows from the axioms. We apply the reciprocal rule to **one
reference only**. Other weakly bound Collections have strength proportional to
inertia as before.

Can we limit $N$ without measuring gravity? To do that we'll try a **stronger
hypothesis** than we used with lead. Let $\mu=m/N$ and suppose that every
stationary energy difference responsible for the observed signal, **including
the interaction with its surroundings**, is an integer multiple of $\mu c^2$. If
the signal comes from these phase differences, every frequency is an integer
multiple of $\mu c^2/h$. Here $h=2\pi\hbar$ is Planck's constant.

Whatever the counts, all the phases come back together after

$$
\boxed{P=\frac h{\mu c^2}=\frac{N h}{m c^2}.}
$$

One atom may take three turns while another takes five. After $P$ seconds both
are back where they started. This test works even for a mixture of atoms with
different counts.

### Look for the return

[Wunderl and colleagues](https://arxiv.org/pdf/2606.16722#page=15) placed
polarized helium-3 in a very weak magnetic field. As the spins turned,
magnetometers recorded a changing signal. The experimenters changed the holding
field several times. We compare readings **within** each setting.

Allow a signal that fades by the same factor on each repetition. Also allow the
baseline to drift by a constant, a slope and a quadratic term, as in the paper.
How could we tell whether the pattern repeats?

Take four equally spaced readings. Subtract each from the next, then do that
twice more. A constant disappears on the first pass, a slope on the second, a
quadratic on the third. The final number can shrink when the pattern repeats.
**It can't change sign.**

![The third difference of four helium readings changes from positive to negative when we move all four dates forward by 193 seconds.](../../figures/helium.svg)

We tried **every** shift from 130 through 260 seconds. For each there is a set
of four readings whose result changes sign. A shorter period would have a
multiple in this interval. So under these conditions, $P>260$ seconds.

This uses the
[published drawing and explicit error allowances](../verification.md#looking-for-a-return).
We chose the windows after seeing the trace and knowing the period required by
laboratory gravity. We allow 0.75 seconds on either side of each date and 0.8
picotesla on either side of the resulting range of readings. These are
sensitivity checks. We don't have the raw data or a statistical confidence level
for the bound.

### How much gravity would that allow?

The energy increment would be below $h/(260\ \mathrm{s})$, about
$1.59\times10^{-17}$ electron volts. Use the
[electron](https://physics.nist.gov/cuu/Constants/Table/allascii.txt) for the
reference, assuming it too is a Collection. That would require **more than
$3.21\times10^{22}$ Entities**. Now substitute in the proposed equation,

$$
G_{\mathrm{trial}}<3.70\times10^{-11}\ \mathrm{m^3\,kg^{-1}\,s^{-2}}.
$$

A heavier reference only makes the limit smaller. The lower bound on $N$ grows
in proportion to $m$, so the upper bound on $G_{\mathrm{trial}}$ falls as
$1/m^4$.

Compare that bound with
[laboratory gravity](source_strength.md#what-do-strength-measurements-tell-us).
The experiments give about $6.67\times10^{-11}$. Run the proposed equation
backwards for the electron, and the three central laboratory values require a
return between 193.34 and 193.41 seconds. That's why we illustrated 193 seconds.

**Drop this combination of Rules under the measurement assumptions.** The helium
apparatus measures a collective magnetic signal. A changing self-field, unequal
fading of different contributions or an external drive can spoil the repetition.
Most importantly, if counting determines only the inertia of isolated pieces
while the energy of their interaction depends continuously on their arrangement,
there need be no common period. We haven't measured an electron's count.

[Check the drawing](../../checks/helium.py) ·
[Check the difference and the interval argument](../../checks/Repeat.lean)

## How many Entities would the Sun need?

Try using one count for two jobs. Give each counted Entity the same energy
$\epsilon$ in a body at rest. Use multiples of this same increment for the
helium signal, including its interaction with the apparatus. Now use the
**total** $N$ of these Entities in the universe to set the strength of gravity.

Keep the
[proton and electron comparison](source_strength.md#count-electrons-instead-of-measuring-the-size-of-the-universe)
but change what $N$ counts. Put

$$
G=\frac C{\sqrt N},\qquad C=\frac{\alpha\hbar c}{m_p m_e}.
$$

This used to count ordinary electrons. We're trying to count the contents of all
the Collections instead. How big must $N$ be just to make the Sun?

- The [helium test](#look-for-the-return) gives $\epsilon<h/(260\ \mathrm{s})$
  under the signal assumptions above.
- [Mercury's orbit](../verification.md#what-leaves-the-sun) gives the solar
  strength $\mu_\odot\simeq1.3271\times10^{20}\ \mathrm{m^3/s^2}$. Take the Sun
  to be weakly bound, with the usual pull per unit inertia. Its energy is about
  $\mu_\odot c^2/G$.

Even giving every one of the $N$ Entities to the Sun, we get

$$
\frac{\mu_\odot c^2}{G}\le N\epsilon
<\frac{C^2 h}{G^2(260\ \mathrm{s})},
\qquad
\boxed{G<4.90\times10^{-15}\ \mathrm{m^3\,kg^{-1}\,s^{-2}}.}
$$

The [laboratory pull](source_strength.md#what-do-strength-measurements-tell-us)
is over **13,000 times** this ceiling. We didn't need the size of the universe,
a count of atoms in the Sun, or a tick duration. Even a one second lower bound
on the return period would be enough. Using the laboratory strength, the Sun
alone requires $P<0.020$ seconds.

### Would another comparison give us room?

Try the
[mutual phase](../paths/one_pair.md#how-much-does-either-body-contribute) of two
electrons held apart for one light crossing of their separation. We mean the
gravitational part of the phase per crossing after the field is established. In
radians it is $\theta=\chi b_e^2=Gm_e^2/(\hbar c)$. Try $N\theta^2=1$. This
changes $C$ to $\hbar c/m_e^2$. The choice of two electrons and one radian is a
new proposal. Now the Sun fits easily.

If the same energy increment also applies to light, try just the microwave
background. Assume that the
[measured temperature](https://arxiv.org/abs/0911.1955) represents a blackbody
throughout a distinct, nearly flat ball of radius one megaparsec. Its photons
carry about $5.14\times10^{54}$ joules. At the laboratory strength the new Rule
would supply $3.26\times10^{89}$ Entities in all. The photons in this ball alone
would need over $2.01\times10^{90}$. The largest radius we could fill is about
**0.545 megaparsecs**. This comparison assumes we can add the local energies in
the frame of the radiation on a single present. The temperature measured here
doesn't establish that volume.

**Set aside the common energy increment in both trials** under these
assumptions. If energy depends on the arrangement of the members of a
Collection, we can still have a fixed count. Two states of one atom could have
different energies while using exactly the same Entities.

[Check both estimates](../../checks/helium.py) ·
[Conditions on the magnetic signal](../verification.md#looking-for-a-return)

## Can we keep the count through a collision?

Let an electron and a positron meet. Suppose **all** the Entities they contained
end up in the outgoing light. Give the incoming pair a fixed total count $K>0$.
If each photon always contains the same count $c$, allowing both two and three
photons requires $2c=K=3c$. That can't work.

Could the count vary with the energy of the photon? In the frame where the pair
has zero total momentum, let $f(x)$ be the whole number in one photon carrying
fraction $x$ of the incoming energy. The count must depend only on that fraction
at this fixed total energy. How many Entities would give us enough freedom?

First allow three photons of equal energy or four of equal energy. They can
balance in a triangle or in two opposing pairs. We learn

$$
f(1/3)-f(1/4)=K/3-K/4=K/12.
$$

Divide the interval from $1/4$ to $1/3$ into $n$ equal steps of size
$d=1/(12n)$. At each left endpoint $x$, try two ways the energy could come out.

| First photon | Second  | Third   |
| ------------ | ------- | ------- |
| $x$          | $1/3$   | $2/3-x$ |
| $x+d$        | $1/3-d$ | $2/3-x$ |

No photon carries less than a quarter or more than $5/12$. The three lengths can
close a triangle, so the momenta can balance. **We assume the Rule allows these
exact outcomes.** Equating total counts and canceling the last photon gives

$$
f(x+d)-f(x)=f(1/3)-f(1/3-d).
$$

Every step adds the same whole number. Taking all $n$ steps shows that **$12n$
must divide $K$**. Allow the lists for $n=1,\ldots,179$ at the same incoming
count. The smallest positive count that works for all these lists is

$$
12\,\mathrm{lcm}(1,2,\ldots,179)\simeq1.5474\times10^{79}
$$

Entities. The bound is attainable. For this $K$, use $f(x)=Kx$ on the listed
fractions. They all give whole numbers. We picked 179 to cross the
$5.15\times10^{78}$ available in the entire universe under the
[first comparison](#how-many-entities-would-the-sun-need) at laboratory
strength. This argument uses no universal energy increment. For any proposed
finite $K$, even one subdivision with $12n>K$ would be too much if all its
outcomes were required.

### Did anyone measure those exact fractions?

[OPAL](https://arxiv.org/pdf/hep-ex/0210016#page=18) selected 71 events in one
three-photon class. It also reported three events with at least four observed
photons. The detector can miss light. These observations establish neither that
all of the incoming count went into those photons nor that any particular
fraction was exact.

Take just one grid of $K=12\times179^2=384{,}492$ counts as an illustration. For
each proposed triple multiply the fractions by $K$, round down, then give the
remaining one or two counts, if any, to the largest remainders. Give each photon
its new fraction of the energy. Close the momentum triangle again. Over the
whole list, the largest change is below two millionths of the incoming energy
and the largest change of opening angle is below $0.001$ degree. Compare
[OPAL's detector scales](../verification.md#the-cost-of-one-turn) of about 2% in
energy and $0.2$ degree in polar angle for beam-energy photons in the central
detector. The angles are different quantities. This is a resolution check,
without a model of event rates or a detector fit.

So even the much smaller count can give very similar readings. A Rule could also
allow photons with the same measured energy to contain different numbers of
Entities. We have eliminated one demand for exact subdivisions. We have no
experimental lower bound of $10^{79}$.

[Check the divisibility proof](../../checks/PhotonCount.lean) ·
[Check the rounding](../../checks/photon_counts.py)
