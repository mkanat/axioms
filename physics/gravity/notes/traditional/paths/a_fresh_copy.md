# Could an atom send out a new record at every mark?

> **[Traditional physics and experiments](../README.md)** · The contrast bound
> uses quantum interference, a model of record formation and an assumed tick
> duration.

[Gravity](../../../README.md) ·
[Matter on different paths](../../topics/paths.md)

_Research notes, December 21, 2026_

In [the calculation for a moving source](../../rules/one_moving_step.md) we can
say exactly where the source was when a change left it. Should we give each
outgoing change an independent record of that position?

Consider an atom in an interferometer. We usually think of it as a probe of the
Earth. **The same atom is a source.** If it leaves a readable record of which
path it took, [its own interference suffers](before_a_reply.md). We can test a
Rule for sending the signal even before we have an instrument sensitive enough
to measure the atom's gravitational pull.

## Keep an atom in two places

[Panda and colleagues](https://doi.org/10.1038/s41567-024-02518-9) held cesium
atoms in a standing wave of light. Two parts of the matter wave were about 1.9
micrometers apart vertically. Hold them there for a little longer on one run
than another. When they rejoin, the fraction of the atoms leaving by a given
exit should go up and down.

![The difference of exit populations oscillates clearly near 15 seconds. The signal is much weaker near 70 seconds.](../../figures/minute_scan.svg)

We used [the released points](https://doi.org/10.5281/zenodo.15227841). Each dot
is an average. The error bars are the reported errors of those averages. The
curves use one frequency for all eight scans. We let the offset, amplitude and
starting angle vary from scan to scan.

The [phase Rule for a held atom](held_atoms.md) gives $g d/s$ radians per
second, where $d$ is the height difference and $s$ is the recoil speed per unit
wave number. Use four lattice spacings, the quoted recoil energy and $g=9.81$
meters per second squared. We get about **38,750 radians per second**. Letting
the first five scans choose a common frequency gives about 38,740 within the
range searched. The apparatus values are rounded. This agreement checks a rate
during a scan. We didn't count all the turns between scans.

| Hold in seconds | Contrast in percent | Approximate standard error in percentage points |
| --------------: | ------------------: | ----------------------------------------------: |
|            0.21 |               42.85 |                                            1.38 |
|            1.05 |               39.23 |                                            0.71 |
|            5.11 |               29.33 |                                            0.68 |
|           10.01 |               19.31 |                                            0.80 |
|           15.05 |                9.56 |                                            0.64 |
|           30.03 |                4.47 |                                            1.25 |
|           60.06 |                3.77 |                                            1.17 |
|           70.07 |                2.66 |                                            0.99 |

A fit can find a positive amplitude even in pure noise. We used both components
of the oscillation to test that possibility. The three longest holds are less
persuasive individually than the 15 second hold. Removing each of its points in
turn gives 9.28 to 10.05 percent contrast. Weighting by the reported errors
gives 10.31 percent. See the [calculation and assumptions](../checks/minute.md)
for the comparison with the authors' fits.

A [different test with longer paths](two_messages.md) lets the participants
choose how strong to make each record and allows replies.

## What does one copy cost?

Try an explicit Rule. Each time a mark is made, either path $i$ produces a
record

$$
r_i=\frac{e+x f_i}{\sqrt{1+x^2}}.
$$

There are three mutually distinguishable unit records. The common one, $e$,
contains no information about the path. The other two, $f_0,f_1$, identify it
perfectly. Initially leave $x$, the relative amplitude of the identifying part,
open. On a fixed path each emission starts afresh. Once the record has gone it
stays out of reach. We assume that these records neither return nor get selected
or erased as part of detection.

The overlap of the two possible records from one tick is $1/(1+x^2)$. For $N$
independent records the overlaps multiply. Even a perfect apparatus could give
at most

$$
C\le(1+x^2)^{-N}.
$$

One perfect copy would wipe out all contrast. Enough faint copies do nearly the
same thing. For a tick of duration $\tau$ seconds the loss rate is

$$
\Gamma=\frac{\log(1+x^2)}{\tau}.
$$

Allow the apparatus a starting contrast as high as one. Use the lower estimate
of 7.18 percent at 15.05 seconds from
[the joint error check](../checks/minute.md). A constant rate above about
**0.175 per second** would use up more contrast than we can afford to lose, even
if we charge _all_ losses to the records. This is conditional on the fit and on
records continuing to distinguish the paths over the hold. The apparatus itself
has an upper contrast of one half in the authors' model, which would tighten the
limit.

## A definite Rule to discard

Try using the [strength $M$ of the atom](../strength/source_strength.md),
expressed in signal gaps, as $x$. That would give a record whose identifying
amplitude is linear in the weak source strength. We have no reason from the
axioms to insist on this encoding. Its advantage as a test is that there is no
new coefficient to adjust.

Write $m$ for the measured inertia of the atom. Expressing the measured
gravitational length $Gm/c^2$ in gaps of $c\tau$ meters gives $M=Gm/(c^3\tau)$.
This is a use of measured gravity to **test** the emission Rule. The signal gap
is a choice of ruler. We need no shortest distance.

Try the [Planck tick hypothesis](../../rules/gravity_and_the_present.md). For
cesium $M$ is only about $1.0\times10^{-17}$. The loss per tick would be about
$10^{-34}$. Yet the time to reduce contrast by a factor of $e$ would be **half a
nanosecond**. The data allow a loss per tick of only about $9.4\times10^{-45}$.
Drop the proposed combination of encoding, fresh copies and tick duration.

This failure doesn't hinge on taking 1.9 micrometers as a boundary for distinct
paths. [Kovachy and colleagues](https://doi.org/10.1038/nature16155) also
reported interference at 28 percent contrast in an experiment reaching 54
centimeters of separation. We haven't assumed the atoms stayed that far apart
for a full second.

## What if each part sends its own record?

An atom is a Collection. Suppose $K$ contributors move with it and send
independent records of the same kind with amplitudes $M_k$ adding to $M$. Their
cost at one tick satisfies

$$
\prod_{k=1}^K(1+M_k^2)\ \ge\ 1+\sum_k M_k^2
\ \ge\ 1+\frac{M^2}{K}.
$$

The second inequality follows by summing the squares of the differences from the
mean. The most favorable estimate still requires about **eleven billion**
contributors for a cesium atom with the above parameters. If the counts vary, a
mixture could get its surviving contrast from only a fraction of the atoms. This
calculation cannot give us the number of Entities in any individual atom. It
gives us a reason to examine the copying assumption.

For example, suppose the second record always repeats the very same uncertain
label as the first. The alternatives could be
$(e\otimes e+x f_i\otimes f_i)/\sqrt{1+x^2}$. Their overlap is still
$1/(1+x^2)$. Repeat it a million times and the cost is still paid just once.
This example copies a label in a specified basis. It cannot supply a million
independent measurements of the amplitude.

The difference is important for our original problem. Being able to work out a
response from two positions in a history needn't mean that the Observer creates
a new, independently readable copy of that history on every mark.

## What if only the outgoing wave keeps a record?

The two paths separate. They stay apart for five seconds. Then they come back
together. Repeat the experiment, this time holding for fifteen seconds. If the
paths leave different **waves**, how much more should the second experiment
lose?

We can ask this without deciding how many Entities there are in a cesium atom,
or how strong its pull is.

Try the [wave record](before_a_reply.md#what-could-keep-the-record). Compare
what goes out on one path with what goes out on the other, including the
apparatus. A steady difference in the pull can keep shifting a phase during the
hold. A steady difference in shape emits no new
[quadrupole wave](../waves/wave_power.md#from-a-source-to-those-two-changes).
The evidence of the path in the outgoing wave comes from separating and
rejoining.

There is a catch. We have to combine those two waves before figuring out how
much information they carry. Their relative delay matters. Could we make their
effect large enough to account for the observed decline simply by increasing the
strength?

**No, for this class of motions.** Allow up to a second for each of the opening
and closing motions. Give them any smooth shapes, the same on both runs. Suppose
the difference between the two arrangements has a constant quadrupole during the
hold. Make the starting contrast the same and charge the whole change in
contrast to those waves.

| From the hold at | To the hold at | Least observed drop in percentage points | Most the waves could give |
| ---------------: | -------------: | ---------------------------------------: | ------------------------: |
|           5.11 s |        15.05 s |                                    14.87 |                   0.00337 |
|          10.01 s |        15.05 s |                                     4.40 |                  0.000270 |

We rounded the observed bounds down and the wave limits up. The first column of
results uses the simultaneous 95% regions from the
[fringe calculation](../checks/minute.md#how-much-can-separating-two-waves-change-the-contrast).
The last holds even for a mixture of atoms with **different strengths** and
different fixed offsets of their fringes. It requires the mixture to stay the
same, with a common frequency fixed in the fit.

The one-second allowance is a test condition. The
[paper](https://arxiv.org/pdf/2210.07289) reports 0.267 milliseconds between the
pulses that separate the packets. We don't know the entire motion of each part
of the apparatus.

This rules out explaining the decay by these two waves alone. It leaves the wave
Rule itself open. The experimenters saw changes with the temperature of the
sample and the tilt of the light trap. Atoms can acquire different phases during
a hold, and the population that stays trapped can change.

There is a different timing test for the wave proposal. Keep the distances the
same and take twice as long to perform **every** part of a slow experiment. The
wave contribution to minus the logarithm of the contrast should fall to **one
sixteenth** of its former value. An independent record at each tick would
accumulate twice as many copies over the longer hold.

## Do we have to know the fringe frequency?

We can drop the assumed **value** of the frequency. The
[finite wave Rule](before_a_reply.md#what-can-one-new-mark-add) gives a new way
to check the same cesium experiment, even if its effect varies from one reading
to the next during a scan.

Each scan has 20 readings spaced by 20 microseconds. Pair the first with the
last, the second with the next to last and so on. A sinusoidal fringe sampled
about its middle has two parts.

- In the differences of paired readings, we see only the sine part.
- In the sums, after removing the constant offset, we see only the cosine part.

Take a fixed weighted average of each part. Whatever the actual frequency, we
have multiplied the sine coefficient by one factor and the cosine coefficient by
another. If the frequency stays the same across scans, so do those two factors.
The starting angle can change. It can trade some of one part for the other. **It
cannot shrink both at once** if the contrast stays the same.

![Twenty exit readings for each of two hold times and the permitted ranges of their two projections. Both projections at 5 seconds exceed those at 15 seconds.](../../figures/wave_readings.svg)

_At right, the boxes include simultaneous measurement uncertainties and a
separate allowance for the largest effect of changing the delay between the two
waves. Each point gives the projection of the plotted data._

|    Hold | Absolute odd part | Absolute even part |
| ------: | ----------------: | -----------------: |
|  5.11 s |    At least 0.188 |     At least 0.117 |
| 15.05 s |     At most 0.120 |      At most 0.031 |

Both parts shrank. Even allowing up to one second each for the opening and
closing pulses, the underlying contrast at the later scan could be at most
**64%** of the earlier one under this analysis. We allowed any tick up to one
second in the wave bound. For a tick of at most one millisecond the limit
becomes 58%. A more conservative check on the choice of weights, treating the
tabulated errors as known, gives limits of 94% and 85% respectively.

This is a limit on how much the two separated waves could explain. It doesn't
require that contrast be lost to gravity at all. It assumes the same population,
a common frequency, a quiet hold, fixed pulse shapes, and the
[noise and timing model](../checks/minute.md#compare-the-scans-at-any-common-frequency).
A spread of frequencies that lets different atoms drift out of step can also
shrink both parts.
