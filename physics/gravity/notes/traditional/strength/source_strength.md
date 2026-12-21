# Can we predict how hard one kilogram pulls?

> **[Traditional physics and experiments](../README.md)** · Matching the
> response of a kilogram uses mass, phase and gravitational measurements. The
> absolute conversion remains open.

[Gravity](../../../README.md) ·
[Source strength and inertia](../../topics/strength.md)

[The proposed Rule](../field/falling_probes.md) ·
[Calculations](../../checks/field_tests.py)

Suppose we had never measured gravity. We make a kilogram, measure a meter,
arrange a source and let go of a probe. Can we say how far the probe falls in a
second?

**We still can't.** We found an equation that says much more about how different
experiments have to agree. We can also point to the exact measurement missing
from an absolute prediction.

## What should we count?

Consider a definite proposal. Every proton and neutron receives the same
gravitational pull. Use the inertia measured in nongravitational experiments to
convert that pull to acceleration. Electrons and binding affect the measured
inertia. In this proposal they contribute nothing to the pull.

Take the [MICROSCOPE experiment](https://arxiv.org/abs/2209.15487). One test
mass was an alloy of platinum and rhodium in the proportions 90 and 10. The
other was titanium, aluminum and vanadium in the proportions 90, 6 and 4. Use
those nominal percentages by mass.

For an isotope with $A$ nucleons and relative atomic mass $m$, the number of
nucleons per unit of inertia is proportional to $A/m$. Even without knowing the
isotope mixtures we can bound the result. For each element take the listed
naturally occurring isotope most favorable to the proposal. Use the greatest
$A/m$ for each ingredient of the first alloy and the smallest for the second.

| Alloy                           | Nucleon count per common mass unit |
| ------------------------------- | ---------------------------------: |
| Platinum and rhodium            |                   At most 1.000282 |
| Titanium, aluminum and vanadium |                  At least 1.001008 |

These bounds use the NIST tables for
[Pt](https://physics.nist.gov/cgi-bin/Compositions/stand_alone.pl?ele=Pt),
[Rh](https://physics.nist.gov/cgi-bin/Compositions/stand_alone.pl?ele=Rh),
[Ti](https://physics.nist.gov/cgi-bin/Compositions/stand_alone.pl?ele=Ti),
[Al](https://physics.nist.gov/cgi-bin/Compositions/stand_alone.pl?ele=Al) and
[V](https://physics.nist.gov/cgi-bin/Compositions/stand_alone.pl?ele=V). The
mass-weighted average of the ratios must lie between the extremes. We neglect
chemical binding and impurities at this accuracy.

Divide the difference in accelerations by their mean. The proposed minimum is
about **$7.26\times10^{-4}$**. MICROSCOPE measured
$(-1.5\pm2.3\ \text{stat.}\pm1.5\ \text{syst.})\times10^{-15}$. The source
strength, the Earth model's overall normalization and the tick duration all
cancel. Drop this proposal.

This test concerns the **response** of the falling bodies. It does not
independently measure the fields they produce. Nor does it decide how many
Entities each atom contains. A different proposal in which the same quantity
governs both inertia and response gives zero here.

A second test uses
[electronic motion and binding](bound_sources.md#do-electrons-make-aluminum-fall-faster-than-beryllium).
Counting the extra stress of motion alone fails. With both parts included,
[three measurements of the size](bound_sources.md#an-answer-using-three-size-readings)
show why the stress contribution can cancel even when the members are moving.

## How the source enters the new Rule

Consider a weak, slowly changing field and slow test bodies. Call their
acceleration $a$ in gaps per tick squared. The three fractional changes of
diameters in the [falling group](../field/falling_probes.md) add to
$\nabla\cdot a$. The pressure is negligible in this limit. Our proposal gives

$$
\nabla\cdot a=-4\pi\chi\rho.
$$

For a sphere surrounding a stationary spherical source, integrate over its
interior. The inward flux is the surface area $4\pi r^2$ times the inward
acceleration. Thus

$$
a_r=-\frac{M}{r^2},\qquad
M=\chi b,\qquad b=\int \rho\,d^3x.
$$

This is the reason for writing $4\pi$ in the volume equation. It makes $\chi$
the coefficient in the inverse square. The surface area explains the power of
$r$ once we assume the local volume Rule. It cannot set $\chi$.

The same limit with an isolated source and no incoming disturbances gives the
usual potential equation $\nabla^2\Phi=4\pi\chi\rho$ with $a=-\nabla\Phi$. The
weak contributions add. This carries over our
[tests of laboratory geometries](../early_rules/existing_experiments.md) and the
[two cylinder arrangements](../laboratory/atom_experiments.md), including the
uncertainties in their geometry. For a strongly bound body one has to solve the
field equations. Adding up a flat volume's worth of local rest energies will in
general give the wrong exterior strength.

## An attempt to set the coefficient to one

Use radians of action per tick for $b$. An atom is a Collection and its internal
arrangement matters. Our additional matter hypothesis is that the total rest
energy of an isolated system determines the phase of its rest state. For a
weakly self-gravitating body of measured inertia $m$ this gives

$$
b=\omega_{\mathrm{rest}}\tau=\frac{mc^2}{\hbar}\,\tau.
$$

$\tau$ is the duration of one tick in seconds. This is an action-to-phase
conversion. One doesn't see a clock hand turning at this frequency in a single
state. Differences of phases can be compared in interference experiments. The
rule for the internal energy of a given arrangement has not been derived from
the axioms.

Try making the numerical value of the source length in gaps **equal** to this
phase increment, $\chi=1$. We have fixed a normalization. Using cycles instead
of radians and imposing the same numerical equality would have given a different
physical proposal.

Let $R$ be a distance in meters. With one gap per tick for light in reference
conditions, $h=c\tau$ meters. Each step change in gaps must be multiplied by
$h/\tau^2$ to give acceleration in meters per second squared. Consequently

$$
|a_{\mathrm{lab}}|=\frac{M h^3}{R^2\tau^2}
=\left(\frac{\chi c^5\tau^2}{\hbar}\right)\frac{m}{R^2}.
$$

**The quantity a strength experiment measures is $\chi\tau^2$.** If we choose
$\chi=1$ and substitute the conventional
[Planck time](https://arxiv.org/abs/2409.03787), $\tau=\sqrt{\hbar G/c^5}$, the
coefficient is $G$ by cancellation. That's circular as a prediction of $G$. No
assumption of a minimum length, uniform atoms, atomic mass unit or fixed number
of Entities changes this calculation.

### Can another experiment separate the two?

There is a stronger obstruction in the smooth equations. Stretch the proposed
tick duration and gap by a factor $l>0$. Use the following new numbers to
describe the same laboratory history.

| Quantity                                               |            Change |
| ------------------------------------------------------ | ----------------: |
| Coordinates $n,x$ in ticks and gaps along that history |     Divide by $l$ |
| Phase increment $b$ per tick                           |   Multiply by $l$ |
| Volume of the same piece of matter in cubic gaps       |   Divide by $l^3$ |
| Local energy and stresses in these units               | Multiply by $l^4$ |
| Curvature components in the rescaled local units       | Multiply by $l^2$ |
| Strength per unit source $\chi$                        |   Divide by $l^2$ |

Keep the step comparison at corresponding events unchanged. Its first
derivatives acquire one factor of $l$ and its second derivatives two. Both sides
of the field equation therefore scale by $l^2$. The phase accumulated along a
path stays the same since $b$ multiplies the number of ticks. The light paths,
dimensionless velocities, and all the comparisons of apparatus built with the
same rescaling agree.

This is an invariance of the **continuum** description with the matter units
changed consistently. A discrete Rule that produces a measurable effect of
sampling every mark could break it. An independent nongravitational way of
counting the marks during one cycle would also break it. With $\chi=1$ fixed,
one such count and a rest phase scale would make an absolute prediction
possible. We have neither an independent tick measurement nor a derivation of
that count from a specified material arrangement.

We can
[try the count itself](counting_ions.md#could-a-count-tell-us-how-long-a-tick-lasts)
as the number of ticks per radian for one reference Collection. If the same
energy increment also governs magnetic interactions, the predicted repetition of
a helium signal fails.

If the actual material frequencies per mark change together, the multiplier
between phase increments has to
[change too](../cosmology/expansion.md#what-would-the-local-pair-do) to keep the
measured strength fixed. We can check that condition with planetary motion.

We can try a
[Rule with a measurable effect per mark](../present/cosmic_steps.md). A separate
[grouping test](../present/grouping_a_step.md) tells us when a correction of
this kind would depend on how we name a Collection.

A [wave from one turn](../waves/wave_power.md#can-a-whole-turn-take-one-tick)
would give a second combination, $\chi\tau$, if we knew independently that the
whole wave change took one tick. For a Planck tick that particular trial costs
too much in solar collisions under the assumptions there. If it takes $N$ equal
increments we get $\chi\tau/N$. Comparing with $\chi\tau^2$ then constrains the
physical duration $N\tau$.

## What do strength measurements tell us?

Run the equation backwards. Use the
[SI definitions](https://www.bipm.org/en/measurement-units/si-defining-constants)
of $c$ and the Planck constant. Each line estimates the same time
$\sqrt{\chi}\,\tau$, whether or not $\chi=1$.

| Source of strength                                                                                                                         | Measured coefficient in $10^{-11}\ \mathrm{m^3\,kg^{-1}\,s^{-2}}$ | Inferred time in $10^{-44}$ seconds |
| ------------------------------------------------------------------------------------------------------------------------------------------ | ----------------------------------------------------------------: | ----------------------------------: |
| [BIPM torsion balance, corrected](https://arxiv.org/abs/2409.03787)                                                                        |                                               $6.67554\pm0.00016$ |               $5.391747\pm0.000065$ |
| [LENS falling atoms](https://arxiv.org/abs/1412.7954)                                                                                      |                                               $6.67191\pm0.00099$ |                 $5.39028\pm0.00040$ |
| [NIST with the BIPM balance](https://tsapps.nist.gov/publication/get_pdf.cfm?pub_id=961075#page=2)                                         |                                               $6.67387\pm0.00038$ |                 $5.39107\pm0.00015$ |
| [Cosmic microwave background, galaxy distances and primordial helium](https://www.aanda.org/articles/aa/pdf/2025/05/aa51602-24.pdf#page=8) |                                                     $6.75\pm0.12$ |                     $5.422\pm0.048$ |

The first two uncertainties follow the CODATA input table. The last estimate
uses a cosmological model with cold dark matter and a cosmological constant. The
authors let the gravitational strength vary in the fit. They use the laboratory
value as a unit. The cosmic estimate agrees with the NIST value to about 0.63
combined standard uncertainties. It could serve as an independent, rough
calibration for a laboratory prediction. It still measures gravity.

We also tried
[fitting helium and deuterium ourselves](../cosmology/abundances.md). Assume the
same strength now and during the reactions. We get $6.61\pm0.09$ and
$5.364\pm0.038$ in the two columns' units without entering a laboratory strength
or a Planck time. The quoted errors cover a specific set of inputs. A different
helium analysis alone moves the first number to 6.23. With this qualification we
can make **absolute** predictions for the gold spheres and the two arrangements
of tungsten cylinders.

**The same balance gave two estimates differing by about 250 parts per
million.** Can sharing the instrument explain the size of the difference? With
correlation $\rho$ between the two reported errors, the standard uncertainty of
the difference would be

$$
s_\Delta=\sqrt{s_1^2+s_2^2-2\rho s_1s_2}.
$$

In the units of the middle column the difference is $0.00167$. Independent
errors give $4.05$ standard uncertainties. Even granting the largest possible
$s_\Delta=s_1+s_2=0.00054$, the difference is still $3.09$ of those
uncertainties. A common error of the same size and sign in both readings would
cancel.

This calculation takes both uncertainty budgets at face value. It tells us
neither the probability of a mistake nor its cause. The
[NIST investigators](https://tsapps.nist.gov/publication/get_pdf.cfm?pub_id=961075#page=29)
discuss imperfections of the masses, residual gas forces, angular readout and
unexplained variation. They found no single established cause.

Keep the discrepancy. A Rule with one universal strength must be compared with
the outcomes of **both procedures**. Requiring it to land inside every reported
interval treats those intervals as hard limits on nature. Assigning each
laboratory its own strength would remove the test. We still need to account for
what the apparatus does in each case.

## Does the Sun pull less when it shines?

Imagine that every proton and neutron in a star stays there. Some of them
combine into more tightly bound nuclei. Light and neutrinos escape. **Should the
strength of that Collection change?** Counting nucleons says no. Counting the
energy still inside says yes.

The actual Sun also loses particles in the solar wind. We can put numbers on the
two answers. Use the strength $\mu$ read from planetary motion, in
$\mathrm{m^3/s^2}$. In the units of our
[step Rule](#how-the-source-enters-the-new-rule) this is $c^3\tau M$. Define the
annual fractional **decrease** $d$ to be positive when the pull weakens. The
[planetary fit](https://arxiv.org/abs/2201.09804) gives $d=10.2\times10^{-14}$.

First find how much leaves per second. Use
[measurements of particles and light](../verification.md#what-leaves-the-sun)
without looking up the mass of the Sun in kilograms.

| What leaves | How we estimated it                                                                           | Billion kg/s |
| ----------- | --------------------------------------------------------------------------------------------- | -----------: |
| Wind        | Count protons and helium nuclei moving out through a sphere                                   |        1.455 |
| Light       | Multiply the irradiance at Earth's orbit by the sphere's area and divide by $c^2$             |        4.259 |
| Neutrinos   | For each of eight reactions multiply the flux by the mean energy, then do the same conversion |        0.107 |

Suppose the strength per unit inertia is constant, the flow is steady on average
and little comes back. Write $W$ for the wind and $R$ for the two radiation
entries together. In a year of $Y$ seconds the change in $\mu$ has magnitude
$G Y(W+R)$. Solve for the strength per kilogram,

$$
G_{\mathrm{loss}}=\frac{\mu d}{Y(W+R)}.
$$

This uses a **change** in gravitational pull. We avoided using a laboratory
value of $G$ to say how much left the Sun. The orbit is still a gravitational
measurement.

| Orbit calculation                                                                    | $d$ in $10^{-14}$ per year | $G_{\mathrm{loss}}$ in $10^{-11}$ SI | What the interval includes          |
| ------------------------------------------------------------------------------------ | -------------------------: | -----------------------------------: | ----------------------------------- |
| [EPM2019](https://arxiv.org/abs/2201.09804)                                          |               $10.2\pm1.4$ |                        $7.37\pm1.01$ | Quoted $3\sigma$ on the drift alone |
| [Mercury and MESSENGER](https://www.nature.com/articles/s41467-017-02558-1/tables/2) |              $6.13\pm1.47$ |                        $4.43\pm1.06$ | Formal $1\sigma$ on the drift alone |

Changing the orbits used for the other planets moved the Mercury answer by as
much as $3.14$ in the first numerical column, or $2.27$ in the second. Those are
differences between solutions. The two rows also share observations. We
shouldn't average them as independent measurements.

### What can we rule out?

Now use the NIST balance reading above. The wind by itself predicts $2.31$ in
the drift column. Including radiation brings that to $9.24$.

![The Sun's yearly loss of pull in parts per hundred trillion. Wind gives 2.31, wind and radiation give 9.24, and the two orbit estimates give 10.2 and 6.13.](../../figures/wind.svg)

**Drop the simple wind-only prediction for the EPM fit.** To get its central
value from departing particles alone would take 6.43 billion kg/s. Even the much
larger [wind estimate in that paper](../verification.md#what-leaves-the-sun)
gives $4.8\pm1.8$ in the drift column. Its upper end is below the lower end of
the quoted EPM interval. The Mercury fit alone makes a much weaker test.

This verdict assumes the wind has the usual pull per kilogram and the orbital
model captures the secular change. Allow the coupling to grow by a fraction $g$
per year, let $A$ kg/s fall back, and give radiation a relative weight
$\lambda$. The same comparison now measures just

$$
\mu(d+g)=G Y(W+\lambda R-A).
$$

Infall makes the wind-only shortfall larger. With the measured wind and no
infall, saving it at the EPM central value takes $g=-7.89\times10^{-14}$ per
year. Compare the
[separate linear fit to lunar ranging](https://arxiv.org/abs/2012.12032),
$(-0.50\pm0.96)\times10^{-14}$ per year. We haven't done a joint fit. There is
no precise measurement of $\lambda$ here. In particular these data don't
separate the contribution of neutrinos from that of light, or tell us when
during the escape the change reaches a planet.

[Follow the outgoing light](../propagation/moving_pull.md#what-if-the-source-sends-out-light)
to see what our Rule says about the moment of arrival.

## Could the rest of the universe set the strength?

A Rule can use every distance in the present arrangement. We have a contribution
proportional to $m/r$ from a body of inertia $m$. Could each body get **its
share of the total**?

Take the large-scale distribution as the reference for the small additional
effect of a laboratory body. Try

$$
S=\sum_i\frac{m_i}{r_i},\qquad
W_{\mathrm{lab}}=\frac{m/r}{S},\qquad
G_{\mathrm{trial}}=\frac{c^2}{S}.
$$

Here $r_i$ is a present distance in material ruler units. We would use the
background value of $S$ across the apparatus. If we divided the total reading at
each point by itself and then took its slope we would get zero everywhere. The
reciprocal sum is an old idea. See
[Unzicker on Sciama's proposal](https://arxiv.org/abs/0708.3518).

This gives us a test without knowing the total amount of matter. Let the
[expansion](../cosmology/expansion.md) increase all the large distances by one
percent while the same masses contribute. Then the strength increases by one
percent too. The fractional rate of increase is $H=\dot a/a$. Today that would
be about $7\times10^{-11}$ per year.

- [Laser ranging to the Moon](https://arxiv.org/abs/2012.12032) gives
  $(0.2\pm1.3)\times10^{-14}$ per year when the first and second derivatives are
  fitted together.
- [Planetary motion](https://arxiv.org/abs/2201.09804), with an allowance for
  changes to the Sun's mass, gives a three-standard-error range from $-2.9$ to
  $+4.6$ in units of $10^{-14}$ per year.

These tests assume ordinary local orbital dynamics apart from the drift and
stable material standards. Drop the fixed list.

### Add a body when its first signal can reach us

The new bodies work in the right direction. As the old ones move farther away
more come into reach. How closely can the two effects cancel?

For a uniform distribution let $R$ be the present radius from which a signal
could have arrived since the start. Use the flat expanding drawing. In a short
interval the old radius stretches with everything else and we gain a further
distance at speed $c$. The density $\rho$ of conserved mass falls as $1/a^3$.
Adding the shells gives

$$
\dot R=HR+c,\qquad
S=\int_0^R\frac{4\pi r^2\rho}{r}\,dr=2\pi\rho R^2,\qquad
\boxed{\frac{\dot G_{\mathrm{trial}}}{G_{\mathrm{trial}}}
=H-\frac{2c}{R}.}
$$

For exact cancellation the radius has to be $2c/H$. At the
[Planck base model](../cosmology/two_distances.md) expansion rate the planetary
interval would allow $HR/c$ from 1.9992 to 2.0013 approximately. **We can
already see farther than that.** The distance to the matter that released the
microwave background in those same samples is $(3.117\pm0.029)c/H$ today. The
radius has to be at least that large.

Could a different expansion history fix this? Try allowing the microwave
distance to fall from 94 to just 82 copies of the
[galaxy ruler](../cosmology/expansion.md#use-a-ruler-of-unknown-length). Two
[checks](../checks/supernovae.md#can-the-background-set-the-strength) place
$c/H$ below 39.1 or 36.0 such rulers under different assumptions. Even the
looser comparison requires a drift above $0.046H$. To pass the planetary test
the present expansion rate would then have to be below **one** kilometer per
second per megaparsec.

This rejects using the reachable matter in this way. The prediction of drift
even survives a fixed change in the weights of the inner and outer shells. Other
sources of inertia, a changing population per expanding volume, or physical
changes to the measuring apparatus would require another calculation.

## Could an electron and the expansion rate give us the strength?

[Luke Hutchison's Paper I](https://github.com/lukehutch/gr-qc/blob/8e9958439c13f6d27b6e35a90c4f3454bb8612cd/01_spectral_gradient_mechanics/sgm_full.tex#L1128-L1139)
starts with a frequency $\omega$ that depends on position and momentum. For a
system with energy $\hbar\omega$, Hamilton's equations give
$\dot{\boldsymbol p}=-\hbar\nabla\omega$ at fixed momentum. For instance a
supported mechanism with rate factor $\sqrt F$ gives the rest energy
$mc^2\sqrt F$. Take the slope in a weak field with $\sqrt F\simeq1-W$. The
acceleration is $c^2\nabla W$. The same $m$ cancels between the position
dependence and inertia. We still have to say what **produces** $W$.
[Paper III](https://github.com/lukehutch/gr-qc/blob/8e9958439c13f6d27b6e35a90c4f3454bb8612cd/03_dynamical_fields/dynamical_fields_full.tex#L762)
explicitly leaves a measured input equivalent to $G$.

[Paper IV](https://github.com/lukehutch/gr-qc/blob/8e9958439c13f6d27b6e35a90c4f3454bb8612cd/04_planck_to_hubble/planck_to_hubble_full.tex#L615-L634)
suggests a different experiment. Take the classical electron radius
$r_e=\alpha\hbar/(m_e c)$, a length calculated from electromagnetic
measurements. It needn't be the size of an electron. Suppose we count two
electromagnetic modes per volume of a ball of radius $r_e$ and equate the
resulting number in a ball of radius $c/H_0$ to the entropy assigned to its
boundary in natural units. Hutchison calls this **H1a**. He uses $G$ to
calculate $H_0$. Run the equality backward.

$$
2\left(\frac{c}{H_0 r_e}\right)^3
=\frac{\pi c^5}{\hbar G H_0^2}
\quad\Longrightarrow\quad
\boxed{G_{\mathrm{trial}}=\frac{\pi c^2 r_e^3 H_0}{2\hbar}.}
$$

No gravitational measurement is needed in that formula if we can measure the
expansion rate independently. In our tick units this says
$\chi\tau^2=(\pi/2) H_0 (r_e/c)^3$. We can test the product without assuming any
physical Planck length.

- The
  [Cepheid and supernova fit](../cosmology/two_distances.md#use-the-stars-to-set-the-scale)
  gives $7.14\times10^{-11}$ in SI units, about **7% too high**. Fixing the
  expansion rate required by laboratory gravity and refitting the matter
  fraction increases $\chi^2$ by 23.64.
- The [red-giant calibration](https://arxiv.org/abs/2612.05932) gives
  $(6.66\pm0.19)\times10^{-11}$, compatible with the laboratory result. More
  than the distance calibration changes between these analyses. They share some
  of the stars. We can't choose a calibration by asking which one makes the
  formula work.

There is a third way to try the equality. Use
[the strength from helium and deuterium](../cosmology/abundances.md) in place of
a laboratory measurement. Assume that strength has stayed fixed. The equality
then calls for $H_0=68.07\pm0.96$ km/s/Mpc, using the limited uncertainty
calculation there. This combines two hypotheses. The elements alone don't give
us a present expansion rate.

**What if the Rule reapplies the equality at every mark?** Let the expansion
respond to the changing strength. Then
[four readings of the galaxy survey](../cosmology/expansion.md#could-the-expansion-set-the-strength-at-each-present)
disagree with this proposal for either sign of curvature. The test allows any
mixture of freely moving matter and light under the assumptions there. It needs
no laboratory value of $G$.

We can also check the change the Rule would require **if we imposed** the usual
flat matter plus constant expansion history. With stable material standards it
gives $\dot G/G=\dot H/H=-3\Omega_m H/2$. For a matter fraction of 0.30 that is
$-3.16\times10^{-11}$ per year. The
[planetary comparison](#could-the-rest-of-the-universe-set-the-strength) allows
a decrease of about $2.9\times10^{-14}$ per year.

Hutchison restricts H1a to the present epoch and
[discusses the difficulty of extending it](https://github.com/lukehutch/gr-qc/blob/8e9958439c13f6d27b6e35a90c4f3454bb8612cd/04_planck_to_hubble/planck_to_hubble_full.tex#L1034).
Our use of “present” means the newest mark **at any stage**. Why would one stage
have a special status? Neither the rule for counting modes nor a way of
identifying that stage follows from our axioms. The
[finite comparison of spheres](../field/small_squares.md#four-radii-and-one-source)
works independently of this guess.

[Reproduce the two calibrations](../checks/supernovae.md#run-the-electron-relation-backward)

### Three volumes

A fixed group of galaxies spreads out. Can we take the part of the expansion
that stays the same, so we don't have to pick out one special present?

In the flat model take the volume of a region that expands with the matter. Let
$a$ be its relative side length and $b$ the square root of its relative volume,
$a^{3/2}$. Suppose the current arrangement contains three records of $b$,
equally spaced by $h$ seconds on the reference ruler. Use

$$
\boxed{C=\frac{b_0+b_2}{2b_1}.}
$$

Why the square root? Try the
[expansion law](../cosmology/expansion.md#try-the-whole-distance-curve)
$H^2=A/a^3+H_*^2$, with $H=\dot a/a$. The first term decreases as the matter
spreads out. The second stays fixed. Multiplying by the volume gives

$$
\dot b^2=\frac94(A+H_*^2 b^2),\qquad
\ddot b=\frac94 H_*^2 b.
$$

The matter term has disappeared from the second equation. The two solutions grow
or shrink by factors $\lambda=\exp(3H_*h/2)$ and $1/\lambda$ per step. Either
gives $2C=\lambda+1/\lambda$. So does any sum of them. Three finite readings
isolate the fixed rate exactly in this model. In a single very short tick we can
use $8(C-1)/(9h^2)$ for $H_*^2$, with fractional error of order $(H_*h)^2$. The
subtraction would be far beyond the precision of our instruments for a Planck
tick. The observation below uses distances across many epochs.

**Could another combination of the three readings do better?** Suppose a Rule
uses only their ratios for its expansion input. Keep the material inputs and the
spacing fixed. Require the answer to stay the same at every mark on every such
expanding history and to be continuous as the matter term dwindles.

At fixed $C$, one ratio $r=b_1/b_0$ tells us the other, $s=b_2/b_1$. For $H_*>0$
and nonnegative matter, $\dot b/b\ge3H_*/2$, so $r\ge\lambda>1$. At the next
mark the first ratio becomes $s$. The distance to $\lambda$ shrinks,

$$
s=2C-\frac1r,\qquad
s-\lambda=\frac{r-\lambda}{\lambda r}
\le\frac{r-\lambda}{\lambda^2}.
$$

After enough steps the ratios are as close as we please to those of pure
exponential expansion. The answer stays fixed the whole way. By continuity it
equals the answer for that pure expansion. This proof compares possible
histories. The Rule can read $C$ at the newest mark without accessing the
future. [Lean checks the argument](../../checks/Volume.lean). Including a fixed
number of extra readings at the same spacing cannot help. The recurrence
$b_{j+1}=2C b_j-b_{j-1}$ already determines all their ratios.

Now **keep Hutchison's electron relation for pure expansion**. The only answer
left under those hypotheses is to replace $H_0$ by $H_*$. This normalization is
an extra assumption. The argument would equally preserve a different relation in
pure expansion.

### What size of pull does that give?

[Hutchison already points out](https://github.com/lukehutch/gr-qc/blob/8e9958439c13f6d27b6e35a90c4f3454bb8612cd/04_planck_to_hubble/planck_to_hubble_full.tex#L1034)
the problem with this substitution at a given matter fraction. Let the data
choose that fraction afresh. We need $H_*=68.75$ km/s/Mpc to get the laboratory
strength. Fit all 1,657 selected
[Pantheon+ light curves](https://arxiv.org/abs/2202.04077) including the Cepheid
calibrators. Then add the [galaxy survey](https://arxiv.org/abs/2503.14738) with
its ruler length free.

| Distances          | Geometry       | Fitted $H_*$ in km/s/Mpc | Predicted $G$ in units of $10^{-11}$ SI | Increase in $\chi^2$ if we require laboratory strength |
| ------------------ | -------------- | -----------------------: | --------------------------------------: | -----------------------------------------------------: |
| Stars              | Flat           |      60.11 (58.87–61.35) |                                    5.84 |                                                  47.54 |
| Stars and galaxies | Flat           |      61.51 (60.58–62.45) |                                    5.97 |                                                  54.70 |
| Stars              | Curvature free |      58.08 (53.99–61.86) |                                    5.64 |                                                   8.99 |
| Stars and galaxies | Curvature free |      59.80 (58.15–61.41) |                                    5.81 |                                                  32.14 |

The intervals show where the refitted $\chi^2$ rises by one. Curvature gives the
stars alone appreciably more room. The last two rows test the same constant term
in a more general expansion law. The proof about three volumes applies only to
the flat rows.

Another way to see the size of the problem is to use just the **shape** of the
galaxy distances. In the flat model they give matter fraction 0.2975. With
laboratory gravity the relation then requires
$H_0=68.75/\sqrt{1-0.2975}\simeq82.0$ km/s/Mpc. The two stellar estimates above
give about 74 and 69. The red-giant value is a comparison of scales here. It
uses a particular low-redshift expansion and overlaps the other sample.

Drop the fixed-rate replacement for this counting prescription under these
assumptions. This test gives us no general reason to drop Rules that can also
read a count, an absolute scale or some other feature of the present.

[Refit the expansion and the strength](../checks/supernovae.md#can-the-fixed-part-of-the-expansion-set-the-strength)

## Count electrons instead of measuring the size of the universe

When the same material moves apart, a count can stay the same. Let $N$ count all
ordinary electrons, bound and free, in the present universe. Assume that this is
a finite count we can make, that the population is stable and that in our weak
regime source strength is proportional to inertia. Atoms can have different
contents.

At the same distance, compare the gravitational attraction of a proton and an
electron with their electrical attraction. Call the ratio $g$. Try one new Rule,

$$
\boxed{Ng^2=1.}
$$

In a drawing, $N$ equal perpendicular contributions of length $g$ would give a
unit diagonal. Nothing in the space paper says that electrons make such
contributions. We are testing a choice of normalization inspired by
[an old observation about large numbers](https://arxiv.org/abs/gr-qc/0405002).
The equality and the choice of what to count are ours.

This is a genuine prediction **given the count**. One can compare $g$ to a
positive rational trial value by squaring and counting. In laboratory units it
would mean

$$
G_{\mathrm{count}}=\frac{\alpha\hbar c}{m_p m_e\sqrt N}.
$$

The charges and inertias are still inputs from matter physics. We don't have a
derivation of them from Entity counts.

### Could there be that few electrons?

Use laboratory gravity only to ask what count would be needed. The answer is
$5.147\times10^{78}$. Give the proposal room and allow up to $5.5\times10^{78}$.
At that upper limit it would still give $G=6.46\times10^{-11}$ in SI units. More
electrons mean weaker gravity.

A pulse of radio waves can give us a different way to count. When the pulse
travels through ionized material, its lower frequencies arrive later. The
difference measures a weighted column of free electrons. If distant pulses
encounter more electrons on the way here, we can try to infer the mean density.
Combine that with a minimum volume. We don't need a cosmic mass density computed
from $G$.

The hard part is knowing **where the electrons are**. Gas near the source can
cause the very same delay. We compared a distant pulse with a nearby one, giving
the nearby source credit for every electron along its path. At the distant end
we allowed for a large contribution from our Galaxy. The test asks how often the
remaining difference could be so large if the two sources themselves came from
comparable environments.

### What happened?

We
[fixed the test](https://github.com/mkanat/axioms/blob/278c0d9efa291e258f701b12b66034f7d7cd44a4/physics/gravity/notes/checks/burst_count.py)
before reading the [December table](https://arxiv.org/abs/2612.16024). After
checking which sources were new and which distances had spectroscopy, we used 76
sightlines. The cutoff was 20. Under the stated assumptions the chance of
crossing it at any point is at most one in twenty.

| Comparison                                          | Highest score |
| --------------------------------------------------- | ------------: |
| All 38 pairs by distance                            |         174.6 |
| Omit two disputed associations                      |         131.5 |
| Let typical host columns grow as $1+z$              |          84.6 |
| Let them grow as $(1+z)^2$                          |          16.9 |
| Pair only within the same first reference, 28 pairs |           6.4 |

**Drop this count with the original assumptions.** The pooled test first crossed
at pair 10. Its score later fell to 0.89. The rule for stopping matters. We
report the other rows to show the dependence on our choices. Matching within
references loses both pairs and distance range. The lower score doesn't
establish that the original comparison was biased.

We have **no unconditional lower bound on the total** from this argument. The
result depends on the volume, the selected directions representing the
intervening gas, the host populations and the assignments of distances. In
particular, a column at the source can be exchanged for a column elsewhere
without changing the frequency delays. The data don't settle a Rule that counts
some other kind of Entity.

[Inputs, proof and sensitivity tests](../checks/supernovae.md#how-many-electrons-fit-the-radio-data)

### Count them from the elements

Can we get rid of the uncertainty about the gas near the source of a radio
pulse? We can count bound and free electrons together.

The [microwave temperature](https://arxiv.org/abs/0911.1955) gives about 411
million photons per cubic meter today for a blackbody spectrum. From
[helium and deuterium](../cosmology/abundances.md) we infer 5.97 protons and
neutrons per ten billion photons. Assume that ratio has survived, that the
composition is representative and that matter is electrically neutral on
average. Each hydrogen nucleus requires one electron. Four nucleons in helium
require two. For a helium fraction $Y=0.246$ by nucleon count, we get

$$
n_e\simeq(1-Y/2)\times5.97\times10^{-10}n_\gamma
\simeq0.215\ \mathrm{m}^{-3}.
$$

Use the same
[minimum volume](../checks/supernovae.md#from-a-count-to-a-radio-prediction) as
before, a distinct flat ball with radius 10,800 Mpc. This gives at least
$3.33\times10^{79}$ electrons. By the proposed count Rule, **$G$ could be at
most $2.62\times10^{-11}$** in SI units. The same element calculation requires
about $6.61\times10^{-11}$ if the strength has remained constant. No measured
laboratory gravity enters either side.

Even reducing 5.97 to 5.7 and allowing only one electron per two nucleons gives
a ceiling of $3.55\times10^{-11}$. These are sensitivity tests. We still need
the volume assumption and the reaction and expansion models.

Now
[count the electrons in temporary pairs too](../cosmology/abundances.md#count-the-electrons).
Recalculating the expansion and the reactions with that changing count gives
almost no helium. That test works without the volume assumption.

[Reproduce both counts](../checks/abundances.md#two-electron-tests)

**Could we count the Entities inside the electrons instead?** If the same count
also sets an energy increment, even
[the Sun alone](counting_ions.md#how-many-entities-would-the-sun-need) would
take more Entities than the proposed total. We can also
[test an exact transfer to light](counting_ions.md#can-we-keep-the-count-through-a-collision)
when an electron meets a positron.

[Calculations](../../checks/field_tests.py) ·
[Source checks](../verification.md)
