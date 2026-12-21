# What if the pair is compared with its own past?

> **[Traditional physics and experiments](../README.md)** · The proposed delayed
> comparison starts with a model of orbital motion and radiation.

[Gravity](../../../README.md) ·
[Early models of orbital decay](../../topics/early_orbits.md) ·
[What failed](../overview.md#what-we-stopped-pursuing)

_Research notes, December 20, 2026_

Imagine taking a picture of the line between two stars every time the Observer
creates a new present. Lay today's picture over one made a few ticks ago. The
two lines almost coincide. Go back a quarter of an orbit. They cross at right
angles. Go back half an orbit and they coincide again.

How different is the picture now from **all** those earlier pictures? What if
the more it differs, the more sideways motion the pair gives up?

That idea led us to an approximation that comes close to the
[three timing comparisons](four_doublings.md#when-does-the-sign-change) in
GW170817. We also found two reasons to be cautious about it.

## What the equation says

For a pair slowly spiraling together in nearly circular orbits, take the
[leading time spent near each frequency](chirp_calculation.md#the-change-in-frequency)
and multiply it by

$$
\boxed{H_{\mathrm{short}}(y)=1+3y-4\pi y^{3/2}},
\qquad y=(\pi\mathcal T f)^{2/3}.
$$

Here $f$ is how many times a second the signal repeats. The line between the
stars turns half a revolution in each repetition. The scale is
$\mathcal T=(N_A+N_B)(U/h)\tau$. The counts are those of the two groups, $U$ is
the original ruler, $h$ is one gap on the time ruler, and $\tau$ is a tick in
seconds. A constant stretch of the received signal can be included in the scale.

The two corrections compete. The first gives the pair **more time** to cross a
band of frequencies. The second grows faster and eventually takes over. The
maximum of $H_{\mathrm{short}}$ is particularly simple,

$$
y_*=\frac{1}{4\pi^2},\qquad H_{\mathrm{short}}(y_*)=1+\frac{1}{4\pi^2}.
$$

In this approximation the greatest increase is about **2.53%**, whatever the
counts. Changing the counts changes where it occurs. Our fit puts it near **80
Hz**.

## What did we put in?

We had already seen the three timing comparisons. We also knew that
[Blanchet, Damour and Iyer](https://arxiv.org/pdf/gr-qc/9501029#page=31) give a
term $-4\pi y^{3/2}$ in the corresponding expansion in general relativity. Their
coefficient of $y$ is different. We used the known history term as a clue when
looking for a Rule. The fit below is exploratory.

Here are the two physical guesses that give the terms in our calculation.

**The work done by the sideways change.** Keep the
[earlier inward pull](shape_rule.md#why-three). It gives the pair a greater
sideways speed than the inverse square alone would give at the same separation.
Suppose the sideways change takes out the same amount of tangential work per
tick as before. A faster step needs a smaller change to do that much work. This
gives the $+3y$ in the time.

**The difference from earlier pictures.** For each whole number $j$ of ticks,
imagine a comparison going out for $j$ ticks and back for $j$. It returns at
this present. Compare the picture now with the one $2j$ ticks ago. Weight the
squared difference by the inverse square of $j$. Add all the contributions and
use the sum to increase that loss of work.

The [calculation](return_calculation.md) shows why this gives $4\pi$. One factor
of two comes from the picture repeating twice per turn, the other from the trip
out and back. The $\pi$ comes from adding the squared differences. The Observer
needs only records available at the present.

These choices are new proposals for Rules. The axioms alone do not say to make a
round trip or to weight the comparisons this way. We use the
[previous leading loss](shape_rule.md#why-a-fifth-derivative) as a physical
input. No measured $G$, atomic mass or value of the tick enters the timing
comparison. The recordings still have to supply the scale and the relative
counts.

## Does it have to be a round trip?

We [left the number of legs open](how_far_back.md). Within the short equation,
fits to the two recordings gave **2.06 and 1.97**. One leg gives too large an
increase in the early comparison. Three or more give the wrong direction. This
test is independent of the scale.

There is a catch. A mixture of comparisons with the same average delay would
also work to this order. Changing which powers we keep in the approximation can
change the inferred number substantially.

## How close does it come?

Use a single pair of counts for GW170817. Their sum sets the scale once the
rulers and tick are fixed. How unequal they are enters through
$\eta=N_A N_B/(N_A+N_B)^2$, a fraction with a maximum of $1/4$ at equal counts.

We fitted the short equation to the signal from 25 to 400 Hz. Each row compares
the time for the second doubling with the prediction from the first using only
the leading law. A number above one means the second doubling took longer than
expected.

| Starting frequency | From separate fits to the recording | Short approximation | Full proposal, upper limit |
| ------------------ | ----------------------------------: | ------------------: | -------------------------: |
| 25 Hz              |                             1.00372 |             1.00373 |                    1.00262 |
| 50 Hz              |                             0.99787 |             0.99762 |                    0.99553 |
| 100 Hz             |                             0.98366 |             0.97961 |                    0.97524 |

The short approximation gets all three directions and comes especially close for
the first two. Those two comparisons share a frequency interval.

**The first problem is in the last column.** If we keep all the terms generated
by those two guesses, the relative time starts falling too quickly. We even gave
the full proposal its
[favorable choice of counts](return_calculation.md#what-if-the-counts-are-different)
after matching the first duration. One close fit to the signal requires
$\eta\simeq0.32$. No two positive counts can give that value. We checked whether
[the slower turns in the past](earlier_turns.md) could account for the
discrepancy. Under the smooth speedup conditions of that check the first ratio
still cannot exceed 1.00294.

**The second problem is in the parts of the recording we left out.** We took the
short approximation fitted from 25 to 400 Hz and used it to predict the signal
from 20 to 25 Hz and from 400 to 800 Hz. In both bands the pattern is out of
step. When we repeated the exercise with simulated signals in earlier detector
noise, one of 96 trials gave a combined miss as large as this. Those trials
reuse six records. They give us a warning about extrapolating the fit. They do
not give a probability that the approximation is wrong.

We would drop the full circular proposal. We would keep the short equation as a
useful approximation in the tested middle band. It gives us a way of asking how
the present might depend on earlier positions. The data leave open whether this
is how the pair actually loses motion.

[Derivation](return_calculation.md) ·
[Testing the signal in both recordings](predicting_the_signal.md) ·
[Code and results](../checks/returns.md) ·
[What changes when the stars deform?](../waves/deforming_stars.md)
