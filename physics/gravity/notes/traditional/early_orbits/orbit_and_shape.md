# Can the turn of an orbit tell us how fast it shrinks?

> **[Traditional physics and experiments](../README.md)** · The calculation uses
> a model of orbital precession and loss of energy from a pair.

[Gravity](../../../README.md) ·
[Early models of orbital decay](../../topics/early_orbits.md) ·
[What failed](../overview.md#what-we-stopped-pursuing)

_Research notes, December 20, 2026_

In the Double Pulsar, mark the place where the two stars come closest. The next
time they come closest, the line between them has turned about **17.03
arcseconds** beyond a full turn. The trip also takes about **11 nanoseconds
less**. Can we use the first measurement to predict the second?

**Yes, to a useful first approximation.** We need two other observations. How
elongated is the orbit? How much bigger is one star's orbit than the other's?
Both stars were visible as pulsars, so observers could measure both orbits.

We later tested the
[same two terms much closer to a collision](two_doublings.md). They give the
wrong rate of change there if we use them as the whole Rule.

## What to try at the next present

Imagine that the separation stays the same for one tick, but the line between
the stars turns. A Rule that sees only the distance misses the turn. The
[previous record](../early_rules/recorded_positions.md#the-geometric-choice)
lets us measure how far the pair stepped **sideways**.

Let $R$ be the distance between the two bodies, $h$ the gap between successive
presents on the time ruler, and $s_\perp$ the part of the last relative step
perpendicular to the present line. In the drawing the time ruler is also
perpendicular to that step. Pythagoras gives us $h^2+s_\perp^2$.

Try using this squared length to measure **the work gained by coming closer**.
The [calculation](shape_rule.md#why-three) gives the following inward addition
to the relative step at each new present.

$$
\boxed{\text{inward step change}=\frac{NU}{R^2}(h^2+3s_\perp^2)}
$$

Here $U$ is the [original ruler](../../rules/original_ruler.md) and $N$ counts
the material Entities in both bodies. With no sideways motion this is our
earlier inverse square. For a turning pair, halving the distance at fixed area
swept per tick doubles the sideways step. That part of the work now varies as
$1/R^3$. Taking its slope gives the three.

This part can turn the orbit forward. It keeps giving back the work it takes
out, so it cannot explain the shortening of the trip.

**What can take motion away?** A pair turning in a circle looks wider and
narrower in turn along a fixed direction. That happens even when its separation
never changes. Try letting the changing pattern of widths carry energy away.
This second hypothesis uses the
[leading quadrupole radiation law](https://arxiv.org/pdf/1403.7377#page=60) from
general relativity. The [complete proposed step](shape_rule.md) says exactly how
much motion to remove. Both physical choices go beyond the axioms.

## The equation we can test

Call the period $P$, the eccentricity $e$, and the extra turn per orbit $k$, in
**turns**. A full turn is 1,296,000 arcseconds. Let $q$ be the ratio of the
sizes of the two orbits about their common center. We can take them in either
order. Under the [recoil Rule](../../rules/inertia.md#count-the-recoil) this
gives the ratio of the two Entity counts, in reverse order.

The two parts of the proposed step give

$$
\boxed{
-\dot P \simeq \frac{192\pi}{5}\frac{q}{(1+q)^2}
\left(\frac{k}{3}\right)^{5/2}
\frac{1+\frac{73}{24}e^2+\frac{37}{96}e^4}{1-e^2}
}.
$$

Here $\dot P$ is the change in period in seconds per second. Over one revolution
the period changes by approximately $P\dot P$. The total count, both rulers and
the tick duration cancel. There is no fitted multiplier or value of $G$ in this
test. The same relation follows by combining the standard leading formulas for
[advance](https://arxiv.org/pdf/2112.06795#page=14) and
[period loss](https://arxiv.org/pdf/1403.7377#page=61).

## The Double Pulsar

[Kramer and colleagues (2006), Table 1](https://arxiv.org/pdf/astro-ph/0609417#page=21)
give $q=x_B/x_A=1.0714\pm0.0011$ from the two projected orbits. The common tilt
cancels. The [later timing fit](https://arxiv.org/pdf/2112.06795#page=20) gives
$P=0.1022515592973$ days, $e=0.087777023$ and an advance of $16.899323$ degrees
per year. Thus $k=16.899323 P/(360\times365.25)$ with $P$ in days.

| Change in period                                     | $-\dot P$ in units of $10^{-12}$ |
| ---------------------------------------------------- | -------------------------------: |
| From the extra turn, shape and orbit ratio           |                       $1.247806$ |
| From timing, corrected for relative motion           |            $1.247752\pm0.000079$ |
| Also accounting for the pulsar's estimated mass loss |            $1.247782\pm0.000079$ |

The last two rows are
[two reductions of the same data](https://arxiv.org/pdf/2112.06795#page=23). The
last row is the closer comparison to radiation alone. The uncertainty in $q$
alone changes the prediction by about $0.000044$ in the table. We used the
timing eccentricity as the orbital eccentricity and kept only the first term for
each effect. The measurements are precise enough for higher terms to matter.
This checks the size of the effects. It cannot distinguish this proposal from
other mechanisms giving the same leading laws.

**Does the three matter?** If we put $h^2+s_\perp^2$ directly in the pull, we
get a one in place of the three. Keep the same radiation Rule. At the measured
advance the predicted period loss grows by $3^{5/2}$, to **19.45** in the table.
We can drop that combination.

## Two more checks

**Can we predict the turn itself?** Suppose a light signal travels one gap per
tick. Use the fitted projected orbit of A, $x_A=1.415028603$ light-seconds, and
the timing estimate $\sin i=0.999936$ for the tilt. The relative orbit has
semimajor axis $x_A(1+q)/\sin i$ in light-seconds. Multiply that by $2\pi$ and
divide by the period in seconds.

$$
\beta=\frac{2\pi x_A(1+q)}{P\sin i}, \qquad
k\simeq\frac{3\beta^2}{1-e^2}.
$$

This gives **17.029 arcseconds per orbit** against **17.031 measured**. The
uncertainty from $q$ alone is about $0.018$ arcseconds. This check uses the
[signal propagation interpretation of the timing fit](https://arxiv.org/pdf/2112.06795#page=20).
The first test uses neither the tilt nor the identification of the gap with a
light-travel distance.

**Could any count ratio explain any decay?** No. The factor $q/(1+q)^2$ is at
most $1/4$ because $(1-q)^2\ge0$. For the Hulse–Taylor binary, the
[period, eccentricity and advance](https://arxiv.org/pdf/1403.7377#page=67) give
a maximum loss of $2.4033\times10^{-12}$. The
[corrected value in the same review](https://arxiv.org/pdf/1403.7377#page=69) is
$(2.396\pm0.005)\times10^{-12}$. It passes this one-sided test. The count ratio
remains unknown in this calculation.

## A test of one step

Different Rules can give the same average loss over a whole orbit. Here is a
[prediction specific to our choice of step](shape_rule.md#three-releases). Use
the same two bodies at the same separation $R$ in three preparations.

1. Release the pair from rest. Call the inward change of the relative step $A$.
2. Arrange for the last relative step to be sideways, of length $s$ with
   $6s^2=AR$. Measure how much the new step gains along that direction.
3. Repeat with a sideways step of $2s$.

The second preparation should give a **gain**. The third should give a **loss
four times as large**. The extra inward pull above $A$ should also quadruple.
These comparisons need no value of either ruler, the counts or the tick
duration. We have no measurement of such individual steps.

## Where the proposal fails

We can combine the orbital advance with a
[measurement using two gold spheres](../strength/ruler_limit.md). If we use the
original ruler as the clock gap and assign one Planck time to each tick, the
source could have only about **4,000** gravitating Entities. It contains about
$2.65\times10^{20}$ **atoms**. Even allowing the count to vary from atom to
atom, we have to give up that combination of assumptions if each atom has at
least one distinct material Entity.

Keeping the rulers separate leaves the strength of a single Entity's pull
unexplained. An [experiment on individual ions](../strength/counting_ions.md)
lets us put an upper estimate on that strength under an additional hypothesis
about inertia. We still lack a prediction of the absolute pull from the
arrangement of material Entities alone.

[Step and derivation](shape_rule.md) ·
[Numerical checks](../../checks/orbit_and_shape.py) ·
[Sources](../verification.md#the-turn-and-shrinkage-of-an-orbit)
