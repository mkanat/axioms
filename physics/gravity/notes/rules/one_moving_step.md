# Can a moving source work one mark at a time?

> **[Proposed Rules](README.md)** · Doubling a moving source step and combining
> the resulting contributions are extra requirements.

[Gravity](../../README.md) ·
[Which Change reaches us?](../topics/propagation.md)

_Research notes, December 21, 2026_

A source was at $A$ on one mark and is at $B$ on the next. Between the two
marks, how many other marks were made? **None.** So why should we be able to do
[a calculation](../traditional/propagation/moving_pull.md#what-arrives-from-a-moving-source)
that treats the source as if we had a continuous record of its whole journey?

Try to do without that record.

![The change from A comes first. Two marks after A and one after B, the step counts between a large sphere centered at A and a smaller one centered at B.](../figures/arrival_layer.svg)

The drawing is a slice through three spatial directions. It shows the share of
the signal that comes from **one step**. We are going to derive the shape of
that region and how much arrives at each place in it.

## Make a larger drawing

Suppose a step can contribute twice to the [three-mark Rule](three_marks.md).
Its start supplies something to the first update. Its finish supplies something
to the next. From there the change travels on its own. Give the two
contributions different patterns. Leave even the division of the total between
them unknown.

Now compare two experiments.

- Make one step from $A$ to $B$.
- Double the size of the drawing. Make two steps at the same speed in the same
  direction.

Ask that the answer at every second mark in the larger experiment be the first
answer enlarged. For a fixed supply per mark the total reading after doubling
the duration and the distances should be four times as large. This is how
[the held source](how_the_change_spreads.md#a-steady-input) behaves. We are
proposing that it also works during motion and after the supply stops.

There is no need to insert a half mark in the first experiment. The midpoint in
the second experiment has a mark of its own.

## How much comes from the start?

Forget the positions for a moment and add up each pattern. Call the two totals
$F$ and $B$ for the first and second contributions, using $F+B=1$. Here the
letter $B$ stands for an amount.

After one mark we have $F$. What do we have after two marks in the larger
experiment?

1. The first $F$ has had another mark to travel. The total of a freely
   [repeated change of step](how_the_change_spreads.md#what-we-put-in) has
   doubled. This accounts for $2F$.
2. At the join, the first step finishes and the second begins. This adds $B+F$.

So doubling requires $4F=2F+B+F$. **Each end supplies half.**

This recovers the first half input we used for a stationary source. Here it
comes out of the doubling test even though we never required the two ends to act
alike.

## Where does it go?

Keep the positions when we repeat the calculation. First count how much arrives,
then count it again weighted by the position along a ruler, then by the square
of that position and so on. At every power, doubling fixes both new answers from
the preceding ones. The
[calculation with powers](../traditional/propagation/twice_the_track.md) gives a
single pattern for each end, provided each has bounded range.

The result for a step that began $m$ marks ago has a simple description.

1. Draw a sphere of radius $m$ about $A$.
2. Draw one of radius $m-1$ about $B$.
3. Keep what is inside the first and outside the second.

Use the distance traveled by a signal in one tick as the unit. The source moves
less than one of these units per tick. The second sphere therefore fits inside
the first. Repeating for consecutive steps gives adjoining layers. When a source
changes direction, one layer ends exactly where the next begins.

The **amount** in the layer is the same as in
[the moving-source calculation](../traditional/propagation/six_readings.md). For
the figure, give $A$ position zero and $B$ position $0.6$. After two marks the
line of motion would reach $1.2$. Along this line the reading varies as the
reciprocal of the distance from that point. At $L$ and $R$ the distances are $3$
and $0.6$. This is why the right-hand reading is five times as large. It would
be incorrect just to divide the signal equally by the thickness of each side.

Only the two recorded positions matter. The actual source could have turned
around and returned to zero after $B$.

## How can we use this?

For a source with a finite history and a receiver away from a front, we can find
the layer with
[two comparisons per step](../traditional/propagation/six_readings.md#pick-the-records).
Then we need only the six readings on that step. The spheres are drawings we
used to discover a Rule. We need no Entities stationed on their surfaces.

This proof uses continuous **spatial** patterns to compare what the Rule would
do in different arrangements. Exact choices of a new position still face the
[finite construction question](../axioms/finite_decisions.md). The
[polynomial version](../traditional/checks/track.md) makes a finite calculation
for each specified list of powers.

The most useful part of doing the calculation this way appears when two tracks
meet. If an encounter fails to balance, it leaves something on their common
boundary that should never have reached empty space.

## A reading at a mark or a change during a step?

Hold the source and receiver at rest, $3\frac14$ gaps apart. Switch one
contribution on at mark zero and off at mark one. At mark three the
[question about arrival](what_exists_now.md) still says no. At four it says yes
and at five it says no again.

Now ask how much a mechanism accumulates in each **complete step**. Here is a
way to get an answer from marks alone.

Write $w_j(r)$ for the share earned in the step from $j$ to $j+1$ at distance
$r$. Take the shares to be nonnegative and to add to one. The whole effect of
one source step is proportional to $1/r$. Try doubling the apparatus again. Two
source steps now contribute to two receiving steps. The distance doubles,
halving the effect of each source step. The lags of the four pairs are

|                    | First receiving step | Second receiving step |
| ------------------ | -------------------: | --------------------: |
| First source step  |                 $2j$ |                $2j+1$ |
| Second source step |               $2j-1$ |                  $2j$ |

If the total accumulated over the enlarged trip is the same, then

$$
w_j(r)=w_{2j}(2r)+\frac{w_{2j-1}(2r)+w_{2j+1}(2r)}{2},
$$

where negative lags get zero. On the way back to the original drawing an even
lag goes to a single step. An odd lag contributes half to each neighbor.

Double the example twice. At distance 13 suppose all the share goes to lag 13.
In the next smaller drawing it splits between 6 and 7. Lag 6 goes entirely to 3.
Lag 7 splits between 3 and 4. We have **three quarters in the step ending at
mark four, one quarter in the step ending at five**.

We can even drop the assumption about what happens exactly at 13. Require only
that on large drawings the distance rule for travel gets the lag right to a
vanishing fraction of the scale, on average. In particular an error of a bounded
number of ticks will do. The
[calculation](../traditional/propagation/twice_the_track.md#how-a-receiver-adds-the-changes)
gives

$$
\boxed{w_j(r)=\max(0,1-|j-r|).}
$$

The Rule would compute two numbers at most. No part of the argument requires a
new present between marks. A source closer than one gap contributes in the very
step when the switch is on. We can use this answer for completed records. Using
it to decide simultaneous unknown motions would require a further construction.

## What if sending and receiving use the same comparison?

There is a second way to get those shares. It doesn't ask us to double the
experiment.

Draw a strip one gap long. Draw an identical one a quarter of a gap to its
right. How much do they have in common? Three quarters of a gap. The rest of the
shifted strip overlaps the **next** strip.

![A strip shifted by a quarter overlaps two neighbors. Four rows of strips show the shifts used to test a different division.](../figures/arrival_rows.svg)

This is one possible Rule. For any finite list of strips, cut the drawing at all
their ends. For each strip make a list. Enter the square root of a piece's
length if it belongs to the strip, zero otherwise. Multiply corresponding
entries in two lists and add. The answer is exactly their common length. All the
cuts can be specified by distances in the present drawing.

Now **forget the strips**. Allow any pattern of entries. Require only that

1. the sender and receiver use copies of the same pattern, compared by
   multiplying corresponding entries and adding,
2. the result depends only on how far the copies are offset,
3. copies a gap or more apart have nothing in common, and the two neighboring
   shares add to one.

This is an extra physical hypothesis about how to register a change. We use the
travel distance as the offset, after taking out the $1/r$ factor. The comparison
is an inner product. The entries can be separate contributions to a reading in
three-dimensional space.

Could we square the two lengths of overlap and divide by the sum of their
squares? Then a quarter-gap shift would pass only a tenth to the next step. A
half-gap shift would still pass half.

Try it in the four rows of the drawing. The
[check using those rows](../traditional/checks/track.md#compare-four-rows) would
require $0.27\le0.20$. In fact any departure from the strip answer fails on some
finite set of rows. **The share passed on is exactly the offset in gaps.** This
result concerns the change accumulated in a step. The yes or no answer at a mark
still works as before. Charging the entire step to that answer can
[fail a different test](../traditional/checks/pair.md#can-the-first-arrival-carry-the-whole-phase)
when the source can take several paths.

[Why the pattern is forced](../traditional/propagation/twice_the_track.md) ·
[What happens at the join](../traditional/field/empty_at_every_mark.md) ·
[Algebra in Lean](../checks/Track.lean)
