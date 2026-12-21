# How few Entities could be in one ion?

[Gravity](../../README.md) · [Source strength and inertia](README.md)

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
[read the 181 vertical bars](../checks/lead_ions.py) from the authors' figure.
Around each center, allow five times the plotted half-height on either side,
plus $1.7\times10^{-11}$ for systematics and rounding. The latter is just over
five times the larger of the two reported systematic uncertainties.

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
same whole count as in the [recoil Rule](inertia.md#count-the-recoil). Write
$m=\mu N$, with the same $\mu$ for the two ions. The axioms alone don't tell us
that a magnetic field moves a Collection this way.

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

[Reproduce the calculation](../checks/lead_ions.py) ·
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

![The third difference of four helium readings changes from positive to negative when we move all four dates forward by 193 seconds.](../figures/helium.svg)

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

[Check the drawing](../checks/helium.py) ·
[Check the difference and the interval argument](../checks/Repeat.lean)
