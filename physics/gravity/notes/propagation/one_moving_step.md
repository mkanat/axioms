# Can a moving source work one mark at a time?

[Gravity](../../README.md) · [Which Change reaches us?](README.md)

_Research notes, December 21, 2026_

A source was at $A$ on one mark and is at $B$ on the next. Between the two
marks, how many other marks were made? **None.** So why should we be able to do
[a calculation](moving_pull.md#what-arrives-from-a-moving-source) that treats
the source as if we had a continuous record of its whole journey?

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
the preceding ones. The [calculation with powers](twice_the_track.md) gives a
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
[the moving-source calculation](six_readings.md). For the figure, give $A$
position zero and $B$ position $0.6$. After two marks the line of motion would
reach $1.2$. Along this line the reading varies as the reciprocal of the
distance from that point. At $L$ and $R$ the distances are $3$ and $0.6$. This
is why the right-hand reading is five times as large. It would be incorrect just
to divide the signal equally by the thickness of each side.

Only the two recorded positions matter. The actual source could have turned
around and returned to zero after $B$.

## How can we use this?

For a source with a finite history and a receiver away from a front, we can find
the layer with [two comparisons per step](six_readings.md#pick-the-records).
Then we need only the six readings on that step. The spheres are drawings we
used to discover a Rule. We need no Entities stationed on their surfaces.

This proof uses continuous **spatial** patterns to compare what the Rule would
do in different arrangements. Exact choices of a new position still face the
[finite construction question](../present/finite_decisions.md). The
[polynomial version](../checks/track.md) makes a finite calculation for each
specified list of powers.

The most useful part of doing the calculation this way appears when two tracks
meet. If an encounter fails to balance, it leaves something on their common
boundary that should never have reached empty space.

[Why the pattern is forced](twice_the_track.md) ·
[What happens at the join](../field/empty_at_every_mark.md) ·
[Algebra in Lean](../checks/Track.lean)
