# Which distance does a source change?

> **[Traditional physics and experiments](../README.md)** · The unit set by
> light, the division of a step and the proposed field correction are physical
> inputs.

[Gravity](../../../README.md) ·
[What changes when it arrives?](../../topics/field.md)

_Research notes, December 21, 2026_

[How far does one Change go in three ticks?](../../rules/three_marks.md) gave us
a way to carry a change from one place to another. Leave a source there and the
size of the change falls as $1/r$. What does it change when it arrives?

Try an experiment with a body sitting beside a lamp. Drop the body and turn on
the lamp. The body falls toward the Earth. A beam of light traveling across the
room falls too. How can we use the **same** Rule for both?

## Two questions about one step

Let the source be at rest. Use the distance light would travel in a tick far
from the source as our unit. A gap of this size on a ruler needn't be the
smallest possible gap. We'll also assume this is
[how far the change travels](../../rules/three_marks.md) in one tick.

Start far away. Take five ticks. Let a body go three gaps. In the drawing we
have two perpendicular directions, along the time ruler and along the motion.

![Five squared plus three squared gives 34. Five squared minus three squared gives 16.](../../figures/two_squares.svg)

**How far apart are the records?** Keep both positions and the marks for them.
Put the two pairs on the drawing as in
[Gravity and the Present](../../axioms/rectangle.md#the-new-question). By the
[Pythagorean theorem](../../../../../space/space_from_reason_alone.md#45-the-pythagorean-theorem),
the square of the diagonal is $5^2+3^2=34$. If we use midpoint Collections, each
side is halved, so we multiply the squared distance between them by four.

**How much motion can there be inside the body?** Suppose something can travel
five gaps altogether. If it goes three with the body, it could also go four at
right angles to that trip. That gives $3^2+4^2=5^2$. A light pulse going across
a moving apparatus would do just that. We're going to try using this accounting
for [other mechanisms too](ten_velocities.md#comparing-mechanisms-in-motion).

Write $t$ for the gap along the ruler and $x$ for the length of the spatial
step. Our two answers are

$$
E=t^2+x^2,\qquad D_0=t^2-x^2.
$$

The first is a squared Similarity distance in our scaled drawing. The second
tells us how much of the squared step is left for a mechanism. Light uses the
whole step for travel. It has $D_0=0$.

## A proposed Rule

> Let the source reduce the square available to the mechanism in proportion to
> the squared distance between the two records of its trip.

Call the reduction for a body at rest over a unit step $2W$. The 2 is a
convenience. We'll see what measures $W$ in a moment. To first order in a weak
disturbance the equation is

$$
\boxed{D=t^2-x^2-2W(t^2+x^2).}
$$

Why multiply by the **whole** squared distance? Suppose the source can ask just
one question about the step, how far apart are its records? Two different
rectangles with the same diagonal must then get the same correction. Double
every length in a trial step in the same surroundings and its squared allowance
quadruples. That fixes the dependence on the diagonal. Deciding that the source
gets just that comparison is the new physical guess.

Here is a difference it makes. Hold $t$ fixed at one.

| Trial                      | Left before the change | Amount taken away |
| -------------------------- | ---------------------: | ----------------: |
| Stay still                 |                    $1$ |              $2W$ |
| Move three fifths of a gap |                $16/25$ |          $68W/25$ |
| Move a whole gap           |                    $0$ |              $4W$ |

The last step is now unavailable. To find where light goes we have to find the
step for which the new answer is zero.

## Drop the body

Release the body in a place where $W$ increases toward the floor. Carry on a
[free step](the_whole_step.md#where-does-the-body-go) by the local comparison.
For a slow body, to first order,

$$
\text{change of step per tick}=\nabla W.
$$

So a measurement of the fall tells us the slope of $W$. For the stationary
source from [three marks](../../rules/three_marks.md) we have $W=B/r$. The
acceleration toward the source is $B/r^2$. We haven't predicted $B$.

## Turn on the lamp

The limiting step solves $(1-2W)t^2=(1+2W)x^2$. To first order we get

$$
\frac{t}{x}=1+2W.
$$

We can now calculate the extra marks between sending and receiving a signal
along a path. Add up **twice** $W$ times the distance for each piece of the
trip. Neighboring paths passing a source at different distances give different
delays. This also gives the bending of the beam.

We could have told the source to use $t^2$ alone. The body dropped from rest
would have fallen just as fast. The beam would have had only half the delay. We
could have used $t^2-x^2$ for both questions. Light would have gone straight
through unaffected.

A way to compare all three guesses is to give $x^2$ a weight $\lambda$ in the
amount taken away. In the convention of the radio experiments this weight is
called $\gamma$.

| What does the source use?       | Weight of $x^2$ | Extra marks per gap |
| ------------------------------- | --------------: | ------------------: |
| What's left inside              |            $-1$ |                 $0$ |
| Only the gap along the ruler    |             $0$ |                 $W$ |
| Squared distance of the records |             $1$ |                $2W$ |

[Cassini](https://www.nature.com/articles/nature01997) sent radio signals past
the Sun. The change in frequency as the path moved gave
$\gamma=1+(2.1\pm2.3)\times10^{-5}$. A separate
[comparison using distant radio sources](https://www.aanda.org/articles/aa/pdf/2009/19/aa11714-09.pdf)
gave $0.99984\pm0.00015$ in the full 1979–2008 fit. The authors put the
practical precision at about $0.0002$. Both of the first two proposals fail.

## Now move the source

A body flying past a source has a different spatial step **relative to the
source**. Suppose we always use the records as the source's own apparatus would
describe them. Then the motion of the source matters as well as how much of it
there is.

The [calculation for a moving source](the_whole_step.md) gives three further
consequences.

- The pressures inside a body contribute to its pull. We have to include the
  [walls holding the contents in](../strength/bound_sources.md).
- A current of matter changes which way a nearby free step goes.
- A disturbance traveling toward us can stretch one transverse direction and
  squeeze the other. The two ways of doing this are precisely the two patterns
  that survived the [three-receiver experiment](../waves/three_receivers.md).

Nothing in this calculation changes the rate at which the Observer makes marks.
Physical mechanisms can complete different amounts of work between the same two
marks.

## Which part came from where?

The space and time papers give us the drawings, records and ability to specify a
Rule. The [three-mark argument](../../rules/how_the_change_spreads.md) supplies
a propagation law **given its hypotheses**. Identifying its speed with light,
sharing a step between travel and internal motion and choosing what a source
does to the step are additional proposals.

Our [first attempt with seven balls](falling_probes.md) took its central
equation from an explanation of Einstein's theory. We knew that result when we
made the present guesses. This time we can get to the **weak** equation without
putting the behavior of a falling volume into the Rule. We can also identify a
[further assumption](small_squares.md) that gives the familiar strong equation.
The prediction of an absolute source strength is still open.

[The whole step](the_whole_step.md) · [Small squares](small_squares.md) ·
[Power of a wave](../waves/wave_power.md) ·
[Checking a recording](../waves/strength_of_a_wave.md)
