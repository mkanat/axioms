# Can helium and deuterium predict a laboratory pull?

> **[Traditional physics and experiments](../README.md)** · Element yields use
> nuclear reaction rates and early expansion. This is a gravitational
> calibration.

[Expansion](../../topics/cosmology.md) ·
[Strength per kilogram](../strength/source_strength.md) ·
[Reproduce the calculation](../checks/abundances.md)

Put two clouds of rubidium atoms near some tungsten cylinders. Move the
cylinders. How much should the phase difference between the clouds change?

**About 0.525 radians** from the cylinders in the
[2014 experiment](https://arxiv.org/pdf/1412.7954#page=5). The team attributed
about 0.531 radians to them. We got our number by asking how quickly the early
universe had to expand to leave the amounts of helium and deuterium we see.

We did this without putting in a measured $G$, a Planck time or a cosmic matter
density. **We have used the early universe as a gravity experiment.** The
calculation tests whether the same strength works in two very different places.
It leaves open why gravity has that strength.

## How could the elements tell us?

Imagine turning up the strength of gravity in our
[expansion equation](expansion.md#what-does-this-rule-out). At a given energy
density, the universe expands faster. As it cools through the temperatures at
which nuclei can form, two things happen.

- There is less time to turn neutrons into protons. More neutrons survive to end
  up in helium.
- There is less time to burn up deuterium, a heavy form of hydrogen. More of it
  survives too.

Now leave gravity alone and put in more protons and neutrons per photon.
Collisions become more frequent. **More deuterium burns up.** The helium
fraction changes comparatively little. This gives us two ways of varying the
answer that we can tell apart.

Use the
[helium in fifteen regions of gas](https://arxiv.org/pdf/2601.22238#page=22) and
the [deuterium in seven absorption systems](https://arxiv.org/abs/1710.11129).
Our targets are $24.58\pm0.13$ percent helium by the usual nucleon count and
$2.527\pm0.030$ deuterium nuclei per 100,000 hydrogen nuclei. They are estimates
of the primordial composition. The way we infer that composition matters.

## Does light contribute?

A
[pulse of light](../propagation/moving_pull.md#what-if-the-source-sends-out-light)
can carry energy away from a body. In the Rule we are testing, that energy still
contributes to gravity on its way out. The early universe lets us try making a
large part of the source light.

Use a smooth, nearly flat and uniform expanding universe during the reactions.
Write $H$ for the fractional rate of expansion per second. Split the energy
density into photons and everything else. Try

$$
H=A\sqrt{u_{\mathrm{other}}+w u_\gamma}.
$$

The $u$'s are numerical energy densities in
[specified units](../checks/abundances.md#put-the-strength-in-seconds). The
other contributions here are electrons, positrons, three kinds of neutrinos and
corrections for their environment. We neglect the much smaller energy in
ordinary nuclei, any other slow matter, spatial curvature and any constant
background in this equation. The nuclei still take part in the reactions.

There is a reason to try **$w=1$**. Suppose matter gives up energy $P$ and emits
it in two opposite rays. The change in the total energy counted as a source is
$-P+wP$. If the source is to balance across this Change and nothing else takes a
share, $w=1$ follows. Pressure also enters the equation for the change of the
expansion speed. That doesn't double the photon term in $H^2$.

For comparison, remove the photons from just the source of $H^2$, or count them
twice. Leave the reactions and heat transfer alone. These are tests of
sensitivity. A full alternative Rule would have to account for the transfer of
energy between sources with different weights.

For each choice, fit $A$ and the number $b$ of protons and neutrons per ten
billion photons after the electron and positron pairs have mostly disappeared.
Use the [PRyMordial](https://arxiv.org/abs/2307.07061) reaction calculations.
All three fits reproduce both abundances.

| Photon weight $w$ |      $b$ | $A$ per second | Implied $G$ in units of $10^{-11}$ SI | 2014 cylinders | 2015 cylinders |
| ----------------- | -------: | -------------: | ------------------------------------: | -------------: | -------------: |
| 0                 |     4.76 |         0.4372 |                                  9.83 |      0.782 rad |      0.795 rad |
| **1**             | **5.97** |     **0.3584** |                              **6.61** |  **0.525 rad** |  **0.535 rad** |
| 2                 |     6.56 |         0.3150 |                                  5.11 |      0.406 rad |      0.413 rad |

Take away the photons and we need stronger gravity to get roughly the same
expansion. **The abundances by themselves don't choose the row.**

[Alvey and colleagues](https://arxiv.org/abs/1910.10730) already used abundances
alone to constrain gravitational strength.
[Barrow and Scherrer](https://arxiv.org/abs/astro-ph/0406088) varied the
relative weights of bosons and fermions with the fermion strength fixed in the
laboratory. Here we let the abundances set the strength first and take it to the
laboratory.

## Take the answer to the atoms

Assume the strength per unit energy stays the same from then to now. For each
row use [the same flights and cylinders](../laboratory/atom_experiments.md). We
keep the paths of the clouds in the Earth's field as inputs. We're asking for
the **change** due to the tungsten. With $A$ in inverse seconds, the two
predicted phases in radians are $4.09055 A^2$ and $4.16149 A^2$. Both
[factors](../checks/abundances.md#the-two-cylinder-experiments) come from the
experimental setup and the unit conversion.

- In 2014 the [total phase change](https://arxiv.org/pdf/1412.7954#page=5) was
  $0.547870\pm0.000063$ radians. The team's estimate of a 97% share gives about
  0.531 for the cylinders. The uncertainty in our strength alone gives about
  0.007 radians of uncertainty in 0.525. Changing the assumed fall by 10 mm
  moves the prediction by another 0.006. Under these assumptions the two extreme
  weights miss by much more than either effect.
- In 2015 [three clouds](https://arxiv.org/pdf/1501.01500#page=4) gave
  $0.5533\pm0.0006$ radians **in total**. We inferred the platform heights from
  the shape of a [simulated field](../laboratory/reading_the_cylinders.md).
  Lowering the upper platform by 10 mm changes 0.535 to 0.552. We don't have the
  measured heights or a separate phase for the rest of the apparatus. We can't
  claim agreement to 0.0006 radians.

## Try gold instead

Vibrate one gold sphere toward and away from another. The same calculation
predicts how hard the second sphere should be pulled at the drive frequency. At
the smallest gap we get **9.55 attonewtons**. We read **$11.70\pm1.33$** from
[Figure 4c](https://arxiv.org/pdf/2611.08619#page=5).

![Fifteen readings of the oscillating pull with three predicted curves. Counting light once follows the readings closely. Omitting it gives the largest forces.](../../figures/abundances.svg)

The earlier [shape comparison](../laboratory/gold_spheres.md) let the data set
the height of the curve. Here the height is fixed before using the gold
readings. The shaded region shows what shifting the whole response by 10% would
do. The authors estimate roughly that much systematic uncertainty. We also find
a
[difference in absolute calibration](../checks/abundances.md#the-gold-calibration)
of about 7% when reconstructing their fit. This limits how sharply we can
distinguish the curves using gold alone.

## What else could change the result?

With $w=1$, the quoted abundance and neutron errors and variations of the twelve
main nuclear rates give $G=(6.61\pm0.09)\times10^{-11}$ in SI units. A
[second calculation](../checks/abundances.md#a-second-implementation) using LINX
gives 6.60. The
[laboratory balances](../strength/source_strength.md#what-do-strength-measurements-tell-us)
give about $6.67$ in these units. The $0.09$ covers only the inputs we varied.

| Change one assumption                                                                  | New estimate |
| -------------------------------------------------------------------------------------- | -----------: |
| [Extrapolate the helium measurements](https://arxiv.org/abs/2601.22238) to zero oxygen |         6.56 |
| Use the [EMPRESS helium estimate](https://arxiv.org/abs/2506.24050)                    |         6.23 |
| Use [a wider deuterium sample](https://arxiv.org/abs/2402.05586)                       |         6.61 |
| Use [887.7 seconds](https://arxiv.org/abs/1309.2623) for the neutron lifetime          |         6.47 |
| Use [877.2 seconds](https://arxiv.org/abs/2412.19519)                                  |         6.62 |
| Change the main nuclear rates to the NACRE II set                                      |         6.60 |
| Add as much freely traveling radiation as one extra neutrino species initially         |         5.74 |

The two beam measurements of the neutron lifetime even move the answer in
opposite directions from our
[878.3 second input](https://arxiv.org/abs/2601.22239). The EMPRESS helium
estimate also has a larger uncertainty. These are alternative analyses, some
using the same observations.

**Could an unknown source hide the missing photon term?** Yes. Take the 2014
cylinder share as an input this time. With $w=0$ we can recover both element
abundances by adding freely traveling radiation with the initial energy of about
2.07 extra neutrino species and setting $b=5.06$. This rearrangement would need
other tests. It does nothing to restore the balance at emission. The laboratory
comparison distinguishes the rows when we hold the rest of the early inventory
fixed.

**Lithium gives a warning.** All three original rows predict about 5.2 lithium-7
nuclei per ten billion hydrogen nuclei, including the decay of beryllium-7. One
[analysis of old stars](https://arxiv.org/abs/1003.4510) gives about 1.6 at
their surfaces. If the stars kept their original lithium there, all three rows
fail. [Stellar destruction](https://arxiv.org/abs/2601.22239) could change that
comparison. Changing the photon weight here hardly affects it.

## What if the count changes?

Imagine a uniform gas of freely traveling photons in an expanding universe.
Follow a box that expands with it. Each photon loses energy while the average
number of photons in the box stays the same.
[Hutchison's Paper IV](https://github.com/lukehutch/gr-qc/blob/8e9958439c13f6d27b6e35a90c4f3454bb8612cd/04_planck_to_hubble/planck_to_hubble_full.tex#L1199-L1205)
makes this distinction for thermal light. Now go back to when much of the light
could turn into electrons and positrons and back again. **Which number should
the Observer use at the new present?**

Try the
[equal squares proposal](../strength/source_strength.md#count-electrons-instead-of-measuring-the-size-of-the-universe).
Each of $N$ things contributes the same squared fraction of one. Suppose the
fraction before squaring is proportional to the strength of gravity. Four times
as many things would make gravity half as strong. Keep the masses and other
material standards fixed. Writing $\ell$ for a late reading after the pairs are
gone gives

$$
\frac{G}{G_\ell}=\sqrt{\frac{N_\ell}{N}}.
$$

In a uniform universe the **ratio** is the same in a representative expanding
box and in the whole universe. We can test the change without knowing the size
of the universe. Keep all the energy in the source, including light. Now we are
changing the strength with which **everything** pulls.

### Count the electrons

Count every negative electron, including those in pairs. At a temperature of 10
MeV and $b=6$ we get over **500 million** electrons for every one left
afterwards. Gravity would be very weak. Cooling from 0.75 to 0.075 MeV takes
about 7,700 seconds instead of 227. Almost all the neutrons that could have gone
into helium disappear first.

Set the late strength from the laboratory. The predicted helium fraction at
$b=6$ is about $0.000005$ against the estimate $0.246$. We tried eleven values
of $b$ between 0.1 and 12. None came close to either the helium or the deuterium
estimate. **Drop this version** for the cases tested. This says nothing against
counting Entities that survive the conversion of pairs to light.

### Count what comes out too

One electron and one positron can turn into two photons. That particular Change
keeps the total number of particles fixed. There are
[other outcomes](../strength/counting_ions.md#can-we-keep-the-count-through-a-collision).
In a hot gas, keeping the energy balanced still lets the number change.

For each choice, use the laboratory strength after the reactions and adjust $b$
to get the measured deuterium. Then predict helium. For the last column start
over. Use **both elements** to determine the late strength, with no laboratory
gravity input. The early and late counts are taken at 10 MeV and 0.001 MeV.

| What counts                                | Early number per 100 left | Predicted helium | $10^{11}G_\ell$ from the elements in SI units |
| ------------------------------------------ | ------------------------: | ---------------: | --------------------------------------------: |
| Any fixed population                       |                       100 |           24.67% |                                          6.61 |
| Thermal photons                            |                      36.6 |           27.51% |                                          4.95 |
| Photons, electrons and positrons           |                      91.5 |           25.19% |                                          6.26 |
| All three plus neutrinos and antineutrinos |                      95.1 |           24.94% |                                          6.42 |
| Neutrinos and antineutrinos alone          |                      99.6 |           24.67% |                                          6.61 |

Compare **$24.58\pm0.13$%** and **$6.67$**. The two comparisons use the same
evidence in opposite directions. Photons alone miss badly. Including the charged
pairs helps. Including the neutrinos too puts the difference at about 2.8 times
our limited estimate of the helium error.

How decisive is that last difference? An
[imbalance between neutrinos and antineutrinos](https://arxiv.org/pdf/2506.24050#page=16)
can change how many neutrons we start with. Allowing an
[asymmetry parameter of 0.015](../checks/abundances.md#change-the-neutron-supply)
in the conversion rates lets the mixture of all five populations fit both
elements. We have no derivation of that input. The data give us a preference
under explicit assumptions, with little power to tell a fixed count from a count
of neutrinos alone.

### Does a nearly steady count give the right strength?

Try the
[phase of one electron pair](../strength/counting_ions.md#would-another-comparison-give-us-room)
as our fraction. This is a further proposed Rule,

$$
N\left(\frac{G m_e^2}{\hbar c}\right)^2=1.
$$

Try two quantities that hardly change as the gas cools. Assume the relic
populations survive and use the same
[minimum volume](../checks/supernovae.md#from-a-count-to-a-radio-prediction) as
for the radio test, a distinct flat ball of radius 10,800 Mpc at today's scale.

- **Thermal entropy** in units of $k_B$ is a numerical measure of the gas, with
  no established interpretation as a count of Entities. Even that much space
  contains enough to give $10^{11}G_\ell\le5.68$. The elements require about
  6.61. This choice fails the size test despite passing the change test.
- **Relic neutrinos and antineutrinos** would need a total volume equivalent to
  a ball of radius about 20,000 Mpc. That is above our lower bound. We got the
  required volume by using a gravity experiment. We have no independent
  measurement of the total to put into the equation.

These calculations concern a uniform expanding gas. A strength that changes
everywhere together also has to work
[where the matter is uneven](../checks/distances.md#test-a-strength-that-follows-the-expansion).

[Check the changing counts](../checks/abundances.md#follow-the-changing-populations)

## What did we learn about the tick?

Go back to the fixed strength and count photon energy once. The
[strength equation](../strength/source_strength.md#an-attempt-to-set-the-coefficient-to-one)
measures the product

$$
\sqrt{\chi}\,\tau=(5.364\pm0.038)\times10^{-44}\ \mathrm{s}.
$$

This is the duration of a tick **if** we set the conversion $\chi$ from phase to
source strength to one. Neither the clock that counts neutron decays nor the two
phase experiments separate the factors. We used measured reaction rates,
particle masses and atomic units. We learned how fast to run the gravity
calculation relative to these physical processes.

The same data let us
[test a particular count of electrons](../strength/source_strength.md#count-them-from-the-elements)
and
[check an electron-based expansion rate](../strength/source_strength.md#could-an-electron-and-the-expansion-rate-give-us-the-strength).
They don't tell us how many Entities make an atom.

[Numbers, assumptions and code](../checks/abundances.md) ·
[Source checks](../verification.md#light-elements-and-laboratory-gravity)
