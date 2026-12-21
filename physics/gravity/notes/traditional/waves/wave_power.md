# How much motion does a wave carry away?

> **[Traditional physics and experiments](../README.md)** · Radiation, energy
> and angular momentum balance are physical assumptions even when the resulting
> positions are constructible.

[Gravity](../../../README.md) · [Gravitational waves](../../topics/waves.md)

[What the wave changes](../field/the_whole_step.md) ·
[How strong was the signal?](strength_of_a_wave.md)

Two stars go around one another. They disturb distant apparatus. In the
[recording of GW170817](../early_orbits/two_doublings.md) we can hear the pitch
rise as the stars get closer. Is the wave strong enough to account for the
motion the stars lost?

This question has a useful feature. If we make the wave stronger, we usually
also make the pitch rise faster. We can compare **one to the other** without
first deciding how many Entities are in a star.

## The work done by changing the comparison

Use the [weak equation](../field/the_whole_step.md#recognize-the-equation) with
the whole squared distance. In units where the signal speed is one,

$$
(\partial_t^2-\Delta)\bar h_{ab}=16\pi\chi T_{ab},\qquad
\bar h_{ab}=h_{ab}-\tfrac12\eta_{ab}h^c{}_c.
$$

What work does a change in $h$ do? One way to see the normalization is to use
the
[energy of a moving mechanism](../field/ten_velocities.md#which-step-follows-which).
Its action for a small step $s$ is $-b\sqrt{-g(s,s)}$. Varying the comparison at
fixed step gives $b\,\delta g(s,s)/(2\sqrt{-g(s,s)})$. At fixed momentum the
change of the Hamiltonian has the opposite sign. Sum over the mechanisms. Assume
the same work relation holds for stresses. The rate of change of matter energy
due to the comparison is then, to leading order,

$$
-\frac12\int T^{ab}\dot h_{ab}\,d^3x.
$$

Multiply the wave equation by $\dot h^{ab}/(32\pi\chi)$, sum the indices and
integrate over a ball. Integrate the spatial second derivative by parts. The
volume terms on the left are total time derivatives since trace subtraction is
symmetric under contraction. For steady periodic emission their averages vanish.
For slow orbital changes we average over many turns short compared with the time
for the orbit to shrink.

On a distant sphere of radius $R$, an outgoing wave has
$\partial_R\bar h=-\dot{\bar h}+O(R^{-2})$. The surviving surface term gives the
outward power

$$
P=\frac{R^2}{32\pi\chi}\int
\left\langle\dot h^{\mathrm{TT}}_{ij}\dot h^{\mathrm{TT}}_{ij}\right\rangle
\,d\Omega .
$$

TT means keep only the two
[transverse changes of shape](../field/the_whole_step.md#which-way-does-the-wave-stretch).
In the contraction $\dot{\bar h}_{ab}\dot h^{ab}$ the time and longitudinal
terms cancel by the wave constraints. Both off-diagonal entries count. This is
the usual flux. Compare [Balbus](https://arxiv.org/abs/1604.05974).

## From a source to those two changes

Keep the leading approximation for a slowly moving, compact system. Its size
should be small compared with a wavelength. In evaluating the delayed integral
we can then use the same emission date across the source to leading order.
Conservation integrated by parts twice gives

$$
I_{ij}=\int x_i x_j T^{00}\,d^3x,\qquad
\ddot I_{ij}=2\int T^{ij}\,d^3x,\qquad
h^{\mathrm{TT}}_{ij}=\frac{2\chi}{R}\ddot I^{\mathrm{TT}}_{ij}(t-R).
$$

For the first derivative move the divergence onto $x_i x_j$ to get the integral
of $x_i T^{0j}+x_j T^{0i}$. For the second derivative use momentum conservation.
The boundary terms must be negligible.

**An orbit is a bound system.** Two accelerating particles by themselves don't
have conserved momentum flux locally. We require a conserved effective source
including the binding field and its stresses. At this order we use the matter
energy alone for the dominant term in $I$. We also assume that radiation
accounts for the secular loss of orbital energy. We haven't built a finite
update of the binding stresses from the time paper.

Remove one third of the spatial trace from $I$ to get $Q$. Put $S=\dddot Q$ and
let $n$ be a unit direction. Projecting into the plane perpendicular to $n$ and
subtracting half its two-dimensional trace gives

$$
|S^{\mathrm{TT}}|^2
=|S|^2-2|Sn|^2+\tfrac12(n^{\mathsf T}Sn)^2.
$$

Use the
[spherical averages](../../rules/how_the_change_spreads.md#count-fourth-powers).
The mean of $n_1^2$ is $1/3$, of $n_1^4$ is $1/5$ and of $n_1^2 n_2^2$ is
$1/15$. Diagonalizing $S$ gives the last two averages in the formula as
$|S|^2/3$ and $2|S|^2/15$ before their multipliers. This leaves $2|S|^2/5$.
Combining the factors gives the familiar quadrupole law

$$
\boxed{P=\frac{\chi}{5}\left\langle|\dddot Q|^2\right\rangle .}
$$

## What can we test without choosing a radial pull?

Let the separation be $r$, the orbital angular speed $\omega=\pi f$, the reduced
inertia $\mu$ and the distance $D$. The wave repeats twice in a turn. The
varying entries of $Q$ in the orbital plane have amplitude $\mu r^2/2$ and
angular frequency $2\omega$. Define $h$ as the amplitude of one of the two
strains viewed from the pole of the orbit, and $J$ as the orbital angular
momentum. Then

$$
h=\frac{4\chi\mu r^2\omega^2}{D}
=\frac{4\chi\omega J}{D},\qquad
P=\frac{32}{5}\chi\mu^2r^4\omega^6
=\frac{2D^2\omega^2h^2}{5\chi}.
$$

Suppose the pair stays on a sequence of nearly circular orbits. For kinetic
energy $\mu r^2\omega^2/2$ and a time-independent central potential $V(r)$,
circular balance says $V'(r)=\mu r\omega^2$. Differentiate the energy along the
sequence. We get $dE=\omega\,dJ$, whatever the radial force law. Consequently
$\dot J=-P/\omega$. Now eliminate $J$.

$$
\boxed{\frac{d}{dt}\left(\frac{f}{h}\right)
=\frac{8\pi^2 D}{5} f^3.}
$$

In other words, plot the pitch divided by the strain against the accumulated
cube of the pitch. **It should be a straight line.** Its slope gives the
distance. Its intercept is allowed to depend on the initial state.

There is no $\chi$ and there are no masses in this equation. Even changing a
common radiation coupling in the amplitude and flux together can leave the test
unchanged. What this tests is the relation between emission, loss of motion and
the response of the instruments. Other ways for angular momentum to leave, other
modes of radiation, or corrections to $J=\mu r^2\omega$ can spoil it.

## What does the inverse square add?

Use $r^3\omega^2=\chi(b_1+b_2)$, where $\mu=b_1b_2/(b_1+b_2)$. Then
$J\propto f^{-1/3}$. Instead of fitting the intercept we can predict the
amplitude from the local slope of the pitch.

$$
\boxed{h=\frac{5}{24\pi^2 D}\frac{\dot f}{f^3}.}
$$

For comparison, writing $\mathcal T=\chi\mu^{3/5}(b_1+b_2)^{2/5}$ gives the
usual leading expressions

$$
\dot f=\frac{96}{5}\pi^{8/3}\mathcal T^{5/3}f^{11/3},\qquad
h=\frac{4\mathcal T^{5/3}(\pi f)^{2/3}}{D}.
$$

A constant overall redshift stretches observed intervals by $1+z$. Using the
usual propagation in an expanding background, replace $\mathcal T$ by
$(1+z)\mathcal T$ and $D$ by the luminosity distance. The replacement cancels
out of the same two tests with frequencies measured here. This assumes the usual
transport of amplitude to us. A different attenuation law would change the
distance we infer.

These are leading equations. The
[two doublings](../early_orbits/two_doublings.md) already show why we should be
wary of predicting the precise phase of the signal with just a first
approximation. For the amplitude check we will use the pitch **measured in the
recording**.

[Comparison with GW170817](strength_of_a_wave.md) ·
[Algebra](../checks/whole_step.md) ·
[Sources](../verification.md#the-whole-step)

## When two turns send out waves

Consider
[two collisions](../field/one_collision.md#what-happens-between-two-collisions)
separated by $X$ in space and $T$ ticks in date. Give each collision two
possible outcomes. The bodies can turn or they can keep moving straight.

What do we mean by the energy the waves carry **together**? Compare the outgoing
energy when both groups turn with the sum when each turns alone. A square of a
sum leaves twice the product. This part can have either sign.

### Which receivers see the changes together?

Far away in direction $n$, the difference between arrival dates is $T-n\cdot X$
in the limit of a very large sphere. If $|T|>|X|$, there is no direction in
which two sharp pulses overlap. If $|T|<|X|$, those directions make a circle. We
exclude the boundary case.

For a given direction use the
[permanent change](../field/what_the_tracks_require.md#check-the-part-that-can-remain)
from each turn. Define the array

$$
B^{\mu\nu}(n)=
\Delta\sum_i\frac{e_i V_i^\mu V_i^\nu}{1-n\cdot v_i},
\qquad V_i=(1,v_i).
$$

Here $\Delta$ subtracts the incoming tracks from the outgoing ones and
$e_i=b_i/\sqrt{1-|v_i|^2}$. The change in the transverse wave at large distance
$L$ is $4\chi B^{\mathrm{TT}}/L$. To isolate the product, first give the two
changes short smooth profiles of unit integral. Integrate the product of their
rates over the receiving date. As the widths shrink the result weights the
circle by $\delta(T-n\cdot X)$. This limit exists for two distinct crossing
fronts. The energy of a **single** sharp change would involve a squared impulse
and has no such finite limit.

Use the [outward power](#the-work-done-by-changing-the-comparison) integrated
over the pulses and assign momentum in direction $n$ to each outgoing energy.
With $B_1,B_2$ from the two collisions this gives the shared energy and momentum

$$
\frac{\chi}{\pi}\int(1,n)
\left(B_1^{\mathrm{TT}}:B_2^{\mathrm{TT}}\right)
\delta(T-n\cdot X)\,d\Omega .
$$

The colon here sums products of corresponding entries. We have applied the weak
wave work relation to pulses with quiet ends.

### Recover the four ends

Take the third axis along $n$. The time row of each $B$ equals its third spatial
row. Subtract them and the denominator cancels, leaving the energy and momentum
change at the collision, zero at the order we need. Consequently the contraction
of the two transverse arrays equals the four-dimensional contraction minus half
the product of the traces.

Expand the two signed sums. For a single pair of tracks, using the
[notation at the two ends](../field/empty_at_every_mark.md#one-pair-of-ends),
the numerator of the contraction supplies $q^2-sc/2$. So the corresponding term,
before applying the two signs, is

$$
\frac C{2\pi}\int\frac{(1,n)\,\delta(T-n\cdot X)}
{(1-n\cdot v)(1-n\cdot w)}\,d\Omega .
$$

It has the three projections used to obtain $R$. The product with $Z=(T,X)$
vanishes on the circle. The product with $V$ cancels the first denominator. Put
$k=T/|X|$ and split $w$ into its signed component $l$ along $X$ and its
transverse magnitude $p$. The remaining integral is

$$
\frac{C}{2\pi |X|}\int_0^{2\pi}
\frac{d\phi}{1-kl-p\sqrt{1-k^2}\cos\phi}
=\frac C{|X|\sqrt{(1-kl)^2-p^2(1-k^2)}}=\frac C h .
$$

For the middle equality substitute $\tan(\phi/2)$ on the two halves of the
circle. Exchanging the velocities gives $C/r$ for the third projection. The
integral lies in the span of $V,W,Z$. To see this, combine the two denominators
by $1/(ab)=\int_0^1 du/[ua+(1-u)b]^2$. Put $v_*=uv+(1-u)w$ and use the following
identity for each $u$,

$$
\frac1{2\pi}\int \frac{(1,n)\,\delta(T-n\cdot X)}
{(1-n\cdot v_*)^2}\,d\Omega
=\frac{Y V_*+(V_*\cdot Z) Z}
{[Y(V_*\cdot V_*)+(V_*\cdot Z)^2]^{3/2}},
\qquad V_*=(1,v_*).
$$

It follows by differentiating the preceding single-denominator integral with
respect to all four components of $V_*$, treating its time component as a
variable before setting it back to one.

The three projections now give exactly $R$. The signs from subtracting incoming
from outgoing tracks at **both** collisions are the same as those from finishing
and starting the pieces there. Thus the contribution from the two completed
joins in the endpoint sum is the interference in the outgoing waves. No power
has been assigned to an individual discontinuity.

In [twelve numerical examples](../checks/track.md#two-collisions) we used a
second calculation with transverse axes around the circle. For simultaneous
copies turning from $x$ to $y$ it gives $+0.27320018$ in units $\chi b^2/|X|$
with $b$ the smaller rest energy in each pair. Reverse one turn and the sign
reverses. The comparison uses no measured gravitational constant. Both
predictions still contain the same factor $\chi$.

### Can the observations distinguish this?

The two-collision example is a prediction for an ideal arrangement.
[Mitman, Isi and Farr](https://arxiv.org/abs/2605.27500v2) studied a different
permanent change, the one sourced by energy escaping from a merger. Their joint
population analysis through GWTC-5.0 gives a predicted memory amplitude
multiplier of $0.26^{+4.09}_{-4.08}$ at 68% credibility. This range contains
both zero and one. It incorporates variation across the population.

[Rosselló-Sastre and colleagues](https://arxiv.org/abs/2607.04909) obtained a
cumulative base-ten log Bayes factor of $1.38\pm0.79$ for including the full
$(2,0)$ mode in their O4a sample. That mode contains oscillations as well as
memory. The two analyses use overlapping events. Neither isolates the product of
two specified turns calculated here.

[Calculations and data limits](../verification.md#balance-through-a-turn)

## Can a whole turn take one tick?

A theory in which the present advances one mark at a time still has to say **how
much turns at each mark**. Imagine an electron going past a proton. Suppose the
entire change from the incoming motion to the outgoing motion happens in one
step. How much would that cost?

### One extra Rule

Try the simplest extension of the work calculation. On a distant sphere subtract
the wave reading one mark ago from the reading now. Square this difference to
get the power, with the same coefficient as before. We can do the subtraction
using the two arrival tests on the recorded tracks. No one has to remember a
past reading.

For a single sharp change the difference is the full jump for exactly one tick.
Count every direction once. With $B$ from
[the two turns](#which-receivers-see-the-changes-together) the energy in phase
units is

$$
E_1=\frac{\chi}{2\pi}\int |B^{\mathrm{TT}}(n)|^2\,d\Omega .
$$

There is a short way to do the entire sum. Take **all ordered pairs** of tracks
at this one turn, including a track with itself. Give an incoming track sign
$-1$ and an outgoing one $+1$. We get

$$
\boxed{E_1=\sum_{i,j}\sigma_i\sigma_j\,\Phi_{ij}(z=1).}
$$

This is the same
[phase of two ends](../field/empty_at_every_mark.md#one-phase-gives-both-changes)
that gave us the motion of two bodies. Here we use its value after arrival,
where it has stopped changing. That value dropped out of the calculation of the
push. It matters in the calculation of a single turn. The
[derivation](../checks/solar_turns.md#one-sum-over-the-tracks) uses the balance
of incoming and outgoing energy and momentum.

For two different turns look at the outgoing wave on one mark, far from both
sources. Each change occupies a strip one gap thick along a given direction.
Integrating radially gives the length for which the two strips overlap. That
[changes the previous two-turn prediction](../checks/solar_turns.md#two-different-turns)
at short distances. We haven't established exact balance between waves and
bodies under this extension. We can test how much energy it would require.

### Can we see it?

In joules the loss scales as the square of the incident energy divided by

$$
E_*=\frac{\hbar}{\chi\tau}=\frac{c^5\tau}{G}.
$$

The last equality
[uses the measured strength](../strength/source_strength.md#an-attempt-to-set-the-coefficient-to-one).
Try the conventional Planck tick, which then sets $\chi=1$ and gives $E_*=1.96$
billion joules. These are inputs to a test.

At [OPAL](https://arxiv.org/abs/hep-ex/0210016), an electron and positron could
meet with a combined energy of 200 GeV and produce two photons. Take the photons
to leave at right angles to the beam. The prediction is a loss of
[9 millionths of an electron volt](../checks/solar_turns.md#two-photons-at-right-angles).
The detector's energy resolution for one such photon in the barrel was about 2
**billion** electron volts. This comparison tells us very little.

**The Sun has far more collisions.** Just count electrons and protons in the
inner fifth of the Sun's radius. Count only deflections between 60 and 120
degrees and relative kinetic energies between four and six times the local
thermal energy $kT$. These are fast encounters with large changes in direction.
Screening by the surrounding charges has relatively little effect on them.

For a slow pair with relative kinetic energy $K$ in joules and deflection
$\theta$, the leading loss is

$$
\boxed{E_{\mathrm{wave}}=\frac{32}{5}\frac{K^2}{E_*}\sin^2\theta.}
$$

Use ordinary scattering rates, let different encounters contribute independently
on average and let these waves escape. In
[four solar models](../checks/solar_turns.md#how-many-such-turns) this small
selection alone costs **9,956 to 10,473 times the Sun's luminosity**. Even a
[deliberate reduction of the rate](../checks/solar_turns.md#reduce-the-rate)
leaves over 4,700.

What could the Sun afford?
[Gonzalez-Garcia and colleagues](https://arxiv.org/abs/2311.16226) used neutrino
observations to estimate the power available from solar reactions without
requiring it to match the light we see. Their central value is 1.038 times the
photon luminosity. The top of their wider interval is 1.208. For a Sun in
approximate energy balance this leaves about 0.21 for **all** extra losses at
that upper end.

That comparison depends on the nuclear reactions, the interpretation of the
neutrino data and the Sun staying reasonably steady over the time it takes
energy to get out. The profiles were computed for ordinary solar evolution. We
have no direct measurement of waves from these collisions. Even allowing one
whole extra solar luminosity would leave a discrepancy of thousands. **Drop the
combination of a one-tick deflection, this wave Rule and independent escaping
radiation under those conditions.**

### What does that say about the present?

Draw the same change in the wave reading over $N$ marks. If the changes at those
marks are $D_j$, their sum is fixed. The elementary inequality

$$
\sum_j |D_j|^2 \ \ge\ \frac{1}{N}\left|\sum_j D_j\right|^2
$$

says that equal increments cost the least. Even that would need about 48,000
marks for the selected collisions if all have the same duration and we give them
the whole 0.208 allowance. That sounds long. It is about $2.6\times10^{-39}$
seconds on the proposed ruler. The bound concerns the duration of the **received
change** under these assumptions. It doesn't establish an elementary duration
for any particle.

The familiar low-frequency calculation of radiation from a collision
[agrees on the coefficient](../checks/solar_turns.md#the-energy-of-one-slow-turn).
It explicitly limits the frequencies to which it applies. Our one-mark trial put
power far beyond them. A Rule that gives a small change on each of many
successive marks could have the same final deflection and a much smaller loss.

[Calculations](../checks/solar_turns.md) ·
[Data and qualifications](../verification.md#the-cost-of-one-turn)

## Let the pair pay for each emission

The one-tick calculation doesn't lose much energy **per encounter**. Why does it
go so wrong? Consider a wave of angular frequency $\omega$. Try a familiar extra
Rule from quantum physics. The smallest emission at that frequency carries
energy $\hbar\omega$. A tiny average loss can mean that very few encounters emit
anything. Each encounter that does emit must still have the energy to pay for
the whole emission.

Suppose the electron and proton arrive separately and leave separately. In their
center frame they have kinetic energy $K$ to spend. If they leave with fraction
$x$ of their original relative momentum in magnitude, then to leading order at
low speed,

$$
\hbar\omega=K(1-x^2),\qquad 0\le x\le1.
$$

No choice of the number of ticks in a collision enters that comparison. A pair
with $K=5$ keV can supply at most about $7.6\times10^{18}$ radians per second.
At a Planck tick even the fastest allowed phase advances only
$4.1\times10^{-25}$ radians per mark. Extending the low-frequency result out to
the scale of a tick made an enormous difference.

### What changes during the encounter?

Use the [same work relation](#the-work-done-by-changing-the-comparison) as for
the stars. A passing wave changes the lengths that enter the kinetic energies.
It also changes the length that enters the **electrical interaction** between
the two charges. Both changes matter for the reverse process of making a wave.

Here is the shape of the predicted emission, after averaging over the direction
in which the wave leaves. For incoming and outgoing unit directions $a,b$,
measure the squared change of momentum in units of the incoming momentum
squared,

$$
u=a\cdot b,\qquad t=|a-xb|^2=1+x^2-2xu.
$$

Write $y$ for the squared screening momentum of the surrounding plasma in the
same units. For one screened electrical interaction, the energy spectrum at that
angle is proportional to

$$
\boxed{\frac{x}{(t+y)^2}\left[
2x^2(1-u^2)+\frac{2}{3}(1-x^2)^2
\left(1+\frac{t}{t+y}\right)^2\right].}
$$

At fixed nonzero angle the second term goes away as the wave energy approaches
zero. We recover the earlier squared sine. At higher energies the $t/(t+y)$ from
the interaction becomes important. Omitting it in the unscreened calculation
leaves **only 13/25 of the energy** summed over all angles and allowed
frequencies. This is another appearance of the
[stress that binds matter](../strength/bound_sources.md#an-answer-using-three-size-readings).

### What could the Sun tell us?

Count the same incoming energies, scattering angles and solar region as before.
With the quantum Rule, a weak scattering approximation and laboratory gravity,
we get between **$1.31\times10^{-21}$ and $1.37\times10^{-21}$ of the Sun's
luminosity**. Even counting every speed and angle in that approximation, without
screening and over the whole Sun, gives less than $9\times10^{-20}$ for these
electron–proton encounters.

The
[calculation](../checks/solar_turns.md#allow-only-emissions-the-pair-can-pay-for)
recovers the screened spectrum of
[García-Cely and Ringwald](https://arxiv.org/abs/2407.18297). Both calculations
use quantum transition amplitudes. Agreement checks our treatment of the
interaction. Solar energy measurements have nowhere near the precision to verify
that spectrum. A sufficiently smooth classical deflection could also pass the
energy test.

We borrowed quantum mechanics here. We haven't specified a finite Rule that
chooses one outgoing state of the Collection at the newest mark. And the result
now depends on the usual strength $\chi\tau^2$, with no separate measurement of
a tick.

## What comes back to the orbit?

Here is our first step for the pair. We later
[changed the step](#where-did-the-angular-momentum-go) after comparing what it
removes with what the wave carries.

For two bodies passing one another slowly, we have a way to resolve a turn over
many marks. Start with the inward pull already proposed. At each mark compute
how the pair is changing shape. Use that to calculate both the **wave leaving**
and the **change in motion**. Their energies can have the same sign.

![After step 43 the orbit gains energy while the wave takes energy away. The nearby interaction supplies both.](../../figures/returning.svg)

This is an
[example calculated one mark at a time](../checks/reaction.md#follow-the-pair).
At step 50 the orbit gains 0.738 in the units of the drawing. The wave carries
away 1.996. The remaining contribution decreases by 2.734. That third number can
be computed from the same distances before doing the subtraction.

Think of the third contribution as energy temporarily available in the
interaction. How we divide the nearby energy between motion and interaction
depends on which motion Rule we use. The individual curves are predictions
inside this particular model. The loss over a complete cycle is less sensitive
to that choice.

### Start the calculation from the present

Use the present separation $x$ and relative motion $v$ ready to repeat. Write
$M_1,M_2$ for the two strengths in gaps. Put

$$
M=M_1+M_2,\qquad g=\frac{M_1M_2}{5M}.
$$

$g$ is $\chi$ times the reduced inertia divided by five, from
[the wave power](#from-a-source-to-those-two-changes). Below we divide the
energies and angular momenta by the reduced inertia too.

First construct a trial orbit that conserves energy. For one step from $(x,v)$
to $(y,w)$ with radii $r,s$ use

$$
y-x=\frac{v+w}{2},\qquad
w-v=-\frac{M(x+y)}{rs(r+s)}.
$$

The average velocity gives the displacement. Why this particular inward change?
Dot it with the displacement. The numerator then contains $s^2-r^2$ and the
answer is $M/s-M/r$. The change of kinetic energy exactly cancels the change of
potential energy. This is the
[known conservative step](../verification.md#loss-over-a-resolved-turn). It is
symmetric under reversal, so we can draw it in either direction.

Use it twice backwards and three times forwards from the same present. Together
with the starting position we have **six trial positions**. These are arithmetic
on a present state. We don't ask what actually happened before or what will
happen next.

### A Rule for how much to turn

For a trial position $x_j$ form the table of squared projections with the
direction-independent part removed,

$$
Q_j=x_jx_j^{\mathsf T}-\tfrac13 |x_j|^2 I.
$$

Let $U_j=Q_{j+1}-Q_j$. Use $\delta A_j=A_{j+1}-2A_j+A_{j-1}$ to compare each
entry to its two neighbors. Put $S=\delta U$ and $T=\delta S$. The proposed
change on the **actual** step starting at zero is

$$
\boxed{y-x=\frac{v+w}{2},\qquad
w-v=-\frac{M(x+y)}{rs(r+s)}-g\,T_0(x+y).}
$$

We have added a response to the change in the outgoing wave. The six positions
supply just enough entries to calculate it. The
[finite procedure](../checks/reaction.md#use-only-five-length-readings) solves
for the new step in a weak encounter. It asks for the lengths of $x$, $v$ and
$x+v$ and the two strengths. The answer is a rational combination of $x$ and
$v$. As always, supplying the strengths is still a problem.

Why take the difference twice? The wave calculation gives a loss $g|S_0|^2$. The
extra term in the motion gives work $-g\,U_0:T_0$ to first order. Expand the two
differences. With

$$
C_j=g(U_{j-1}:S_j-U_j:S_{j-1}),\qquad
E=\tfrac12 |v|^2-M/r,
$$

we get the balance for a **single step**,

$$
\boxed{\Delta(E+C)=-g|S_0|^2}
$$

to first order in the added response. $C$ gives the third curve in the drawing.
There is also a
[balance of angular momentum](../checks/reaction.md#two-balances). A simple
[test with two increments](../checks/reaction.md#why-use-these-five-coefficients)
fixes the coefficients in $T$ if we require a symmetric linear calculation with
the same work on every finite sequence.

### What do the pulsars distinguish?

The leading prediction for how fast the orbit shrinks
[worked well for the Double Pulsar](../early_orbits/orbit_and_shape.md). Now use
the measured shrinkage to predict how fast the orbit becomes more circular. This
tests the relation between the two losses. The masses, $\chi$ and the tick
duration cancel.

| Binary                                                    | Predicted change in eccentricity per second | Fitted change per second |
| --------------------------------------------------------- | ------------------------------------------: | -----------------------: |
| [Double Pulsar](https://arxiv.org/pdf/2112.06795#page=20) |                       $-1.27\times10^{-17}$ |  $(3\pm6)\times10^{-16}$ |
| [Hulse–Taylor](https://arxiv.org/abs/1606.02744)          |                       $-1.80\times10^{-17}$ |  $(6\pm7)\times10^{-16}$ |

Neither timing fit resolves so small a change. The viewing geometry can also
change the fitted eccentricity, especially for the second pair.
[Even keeping the angular momentum fixed](../checks/reaction.md#what-happens-to-the-eccentricity)
would give changes within two quoted uncertainties here, given the measured
period changes.

This construction applies to a slow, weak orbit whose shape changes little over
the travel time of light across it. The smooth limit of the added motion is the
familiar Burke–Thorne reaction. We knew that result. The argument here is about
what can be calculated **at a mark**. We still need the microscopic forces
during an electron collision. The
[spectrum above](#let-the-pair-pay-for-each-emission) predicts a distribution of
outgoing energies. We also need the corrections in a
[rapid inspiral](../early_orbits/two_doublings.md).

## Where did the angular momentum go?

The wave carries away energy. It can carry away some of the turn too. We can now
calculate that second amount from the
[record left in the wave](../paths/before_a_reply.md#what-can-one-new-mark-add).
Rotate a copy by a very small angle and see how its phase differs from the
original. Use the rate of change of phase under a rotation to get angular
momentum, just as we use the rate under a displacement to get momentum. This
adds a physical assumption.

We found a problem in the earlier step. Look at the two ends of a turn.

![Two ends of a chord each have a sideways displacement of one half. Their midpoint has none.](../../figures/two_ends.svg)

The earlier motion Rule put the push at the midpoint. The two sideways
displacements cancel there. In the wave calculation both displacements were
squared **before** averaging. They contribute equally. If the pair turns by
$\alpha$ on a circle, a fraction $\tan^2(\alpha/2)$ of the angular momentum the
old step removes from the orbit is missing from the wave. This fraction goes to
zero for a short enough step.

### Keep both squares

Here is a replacement to try. Write the same $T$ as above for the calculated
change of shape over six trial positions. Put $W=gT$. Split this table in the
orbital plane into a common part $h/2$ on each axis and a remainder $D$ with
trace zero. In that plane $D^2=d^2 I$. From the positions $x,y$ at the two ends
of the step and their lengths $r,s$, require

$$
\boxed{
a^2=1+\frac{2M}{rs(r+s)}+h+d^2,\quad
a y=x+v-Dx,\quad w=y-Dy-a x .
}
$$

Why this form? Try linking the two ends by the same linear calculation in either
direction when the table and distances are supplied. Require the angular
momentum taken from the pair to agree with the two squared shapes. That fixes
the part that acts differently along different axes. Requiring the correct work
fixes the rest.
[The calculation](../checks/reaction.md#use-the-shapes-at-both-ends) shows
exactly which choices this argument uses.

First take $W=0$ for the five trial moves as before. Then use their $W$ for the
actual step. Taking lengths in the middle equation gives a single increasing
equation for $s$. Once we know $s$ we have both $y$ and $w$. If nothing pulls,
$y=x+v$ and $w=v$.

The two balances for a supplied $W$ are exact. The prediction of the outgoing
wave from the trials is still a first-order approximation in the reaction. In
the [1,006-step example](../checks/reaction.md#follow-the-pair) the revised
calculation leaves less than four parts in ten million of either outgoing amount
unaccounted for.

### Could we see the difference?

The conservative part of the new step slowly turns an ellipse **backward**. It
can't explain the measured forward turn by itself. For the
[Double Pulsar](../early_orbits/orbit_and_shape.md#two-more-checks) our leading
forward estimate was 17.029 arcseconds per orbit against 17.031 measured. The
uncertainty from the size ratio of the two orbits alone was 0.018 arcseconds.

If we add the
[extra backward turn](../checks/reaction.md#how-far-does-the-ellipse-turn-in-one-step),
a one-second tick would take away another 0.170 arcseconds. A Planck tick would
take away about $5\times10^{-88}$ arcseconds. These numbers estimate what the
timing could distinguish. We haven't refitted the pulse arrivals with the new
step or accounted for all the other corrections to the orbit.

## Can the Observer move the pair?

Imagine a circular orbit. Give the pair a separation of one gap and a sideways
step of $1/16$. The strengths are $1/512$ each. We can start with every squared
distance rational. Even after we include the wave, the two-ends equation gives a
separation of **exactly one** at the next mark.

But ask how much of the original separation points along the new one. The
[answer is irrational](../checks/reaction.md#one-turn-that-cannot-be-written).
The Observer can decide which side of any rational comparison it falls on. No
finite sequence of Changes from this setup can **force** that exact turn. This
is the [diagonal problem](../present/doubling_the_diagonal.md) again.

### Let the wave set the size of a share

The six trial positions already give us **three** changes of the outgoing wave.
Each uses four consecutive positions. Square the changes and add their energy
contributions, in units of the reduced rest energy. Call the answer $P$.

We keep the part of the motion proportional to the wave reaction. The next order
involves its square. Try this physical Rule.

> Halve the shares of the present separation and the present step together. Stop
> as soon as a whole share of even the longer of their two diagonals is at most
> $P^2$ signal gaps. Use the nearest whole counts of these shares for the new
> separation and the new step.

The diagonals are $x+v$ and $x-v$. Both matter because the two counts can err in
the same direction or in opposite directions. We use the same unit for distance
and for the step repeated in one tick. In a tie take the count closer to zero.
This is one proposed way of keeping the error out of the order we are testing.
The axioms supply the halvings. They don't require this stopping Rule.

There is a risk here. What if the pair has turned around and just for this
instant its wave isn't changing? It turns out
[two consecutive changes cannot both vanish](../checks/reaction.md#why-the-halving-stops)
on these attracting trials. So $P>0$ even for release from rest.

For the circle we stop after **60 halvings**. For release from rest at the same
separation, with the same two strengths, we need **83**. A weaker wave asks for
a finer division. There is no smallest share.

We tried [a whole orbit](../checks/reaction.md#follow-the-written-positions).
This time we calculated the outgoing wave from the positions actually written.
The total errors in energy and angular momentum were both below one part in a
million of the amounts carried away. Some errors of opposite signs cancel. We
still need the two strengths, and the balance still holds only to first order in
the reaction.

[Derivation and checks](../checks/reaction.md) ·
[Source comparisons](../verification.md#loss-over-a-resolved-turn)
