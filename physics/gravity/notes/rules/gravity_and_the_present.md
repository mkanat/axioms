# Could gravity come from the creation of the present?

> **[Proposed Rules](README.md)** · The trigger, the duration of a tick and the
> use of two projections to move a body are separate hypotheses.

[Gravity](../../README.md) ·
[The present and finite Changes](../topics/present.md)

_Research notes, December 20, 2026_

Suppose two Entities have been sitting still. The Observer adds one point to the
end of the time ruler. Before either Entity moves, what can the Observer ask
about the pair that it couldn't ask a moment ago?

> Gravity could be a consequence of the difference between relating two things
> to the same present and relating them to successive presents.

## What happens at a tick?

Take the
[time ruler](../../../../time/relational_foundations_of_observable_time.md) and
make two physical assumptions.

1. The Observer adds one point to the ruler every Planck time. The last point is
   the present.
2. Creating the new present causes the other deterministic Rules to act. Each
   Rule concerns the relationships of existing points and their Collections to
   that last point.

One tick can involve many Changes. Call the previous mark $P$ and the new one
$T$. Let $h=PT$ in a drawing. The time ruler gives us equal gaps. Choosing a
duration for a tick leaves open how large one of those gaps is compared with,
say, the separation of two atoms. We assume no special role for the Planck
length and no minimum distance.

## The new question

The four Collections formed from $P,T$ and $A,B$ give
[a rectangle](../axioms/rectangle.md#the-new-question) in the perpendicular
setup. We can compare its side with its diagonal before either body moves.

## How much difference does one tick make?

Write $r=AB$. The
[fraction of the squared diagonal due to the height](../axioms/rectangle.md#how-much-difference-does-one-tick-make)
is $S(r)=h^2/(r^2+h^2)$.

The Similarity question gives a preference. Choosing this particular fraction to
measure the effect of the new mark is our first guess at a physical Rule.

## How long a step does the rectangle give us?

Our first guess was to give each Entity an extra step of length $\lambda h S(r)$
toward its companion. We put in $\lambda$ so we could adjust the strength of the
attraction. Can we get a length directly from the drawing?

1. Take the full step from $P$ to $T$ on the time ruler. Project it onto the
   direction of the diagonal from $(P,A)$ to $(T,B)$.
2. Project the result back onto the direction of the time ruler.

Both projections use the same angle. Each multiplies the length by the ratio of
the rectangle's height $h/2$ to its diagonal $\sqrt{r^2+h^2}/2$. Starting with
the full ruler gap $h$, we get

$$
h\cdot\frac{h}{\sqrt{r^2+h^2}}
 \cdot\frac{h}{\sqrt{r^2+h^2}}
=\frac{h^3}{r^2+h^2}
=hS(r).
$$

The fraction of the original step that survives both projections is exactly
$S(r)$ from
[the table](../axioms/rectangle.md#how-much-difference-does-one-tick-make). Once
we choose this construction, we have a length with no adjustable multiplier. The
result still points along the time ruler. We need a physical Rule to say what
the Entities do with that length.

## How would that make anything fall?

> Each time the Observer creates a new present, let each material Entity
> continue its previous step. For every other material Entity, add a step toward
> it of the length given by the two projections.

Take all the contributions from the same arrangement, before moving anybody. If
$x_i$ is the current position of Entity $i$ in a drawing and $r_{ij}$ is its
distance from $j$, the proposed change in its step is

$$
\Delta^2 x_i
=\sum_{j\ne i}
  \frac{h^3}{r_{ij}^2+h^2}
  \frac{x_j-x_i}{r_{ij}}.
$$

The last factor points toward $j$ and has length one. As in
[the original paper](../../../gravity_from_similarity.md#6-the-rule-at-any-reading),
$\Delta^2 x_i$ is the next step minus the previous step. A body can be moving
away from its companion even as its step changes toward it.

Measure every position and distance in units of one ruler gap. In these units
$h=1$ and the equation becomes

$$
\Delta^2 x_i
=\sum_{j\ne i}\frac{x_j-x_i}{r_{ij}(1+r_{ij}^2)}.
$$

**It matters what we take a fraction of.** For distant companions the added step
has length approximately $h^3/r^2$. If we took the same fraction of the gap
between the bodies, the result would fall off as $1/r$. The inverse square
depends on both choices in the Rule.

### What if the rectangle is a square?

Release just two material Entities from rest, one ruler gap apart. Now $r=h$ and
$S(h)=1/2$. Each takes a step of $h/2$ toward the other. **Both would arrive at
their common midpoint on the first tick.** Non-Coincidence forbids that outcome.
Although the added step stays bounded by $h$ however close the Entities get, the
Rule still needs a way to handle collisions.

### What counts as a companion?

An atom is itself a Collection. We sum over the individual material Entities
that make up the atoms, counting each once. The marks on the time ruler and the
records of earlier positions have separate jobs.

Exchange $i$ and $j$ in the equation. The size of the contribution stays the
same and the direction reverses. So all the internal contributions cancel when
we add up the changes in the steps of an atom's constituents. To get the change
in the step of their arithmetic center we divide the remaining sum by the number
of constituents.

This preserves the
[argument about inertia](../../../gravity_from_similarity.md#7-how-much-inertia-does-a-pair-have).
In a uniform external field, twice as many constituents receive twice the total
contribution and we divide by twice the number. Their center falls just as fast.

## Would the middle cloud leave the midpoint?

Put a single source to one side of three equally spaced probes. Release the
probes from rest and consider just the source's contribution to the first step.

```text
    Source ───── A ───── B ───── C
             d       d       d
```

For $d\gg h$, the three steps toward the source are approximately in the
proportions $1,1/4,1/9$. The midpoint of $A$ and $C$ moves by the average of the
two outer steps, $(1+1/9)/2=5/9$. The middle probe moves only $1/4$. **The
midpoint moves farther toward the source than the middle probe does.**

We can detect the departure with two questions asked from the present itself.
Write $M=(A,C)$.

1. Does $T$ tie $B$ with $M$?
2. Does $T$ tie $B$ with $(B,M)$?

Both ties hold exactly when $B$ and $M$ occupy the same position. If $B$ and $M$
are distinct and equally far from $T$, the midpoint of the chord between them
lies closer to $T$ than either end.

### How large an effect do we have to explain?

[The 2015 three-cloud experiment](../traditional/experimental_benchmarks.md#how-large-an-effect-do-we-have-to-explain)
supplies the target and the conditional conversion to a change per Planck tick.
It measures a difference accumulated during the flights.

## What remains open?

- Why would the Observer perform these two projections? Can we derive them and
  the direction of attraction from a more fundamental Rule about Similarity and
  the creation of the present?
- Can we express the proposed change in step using finitely many permissible
  Similarity decisions, as we did for the original Rule?
- What fixes $h$ relative to material separations? Rescaling the whole drawing
  preserves the rectangle's shape. Changing only the spacing of the time marks
  changes the prediction. To predict the attraction of a measured mass, we also
  need to know how many material Entities make it up.
