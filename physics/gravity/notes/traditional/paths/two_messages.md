# Does gravity have to tell anyone which path?

> **[Traditional physics and experiments](../README.md)** · The bounds depend on
> quantum measurement and the allowed communication between the two systems.

[Matter on different paths](../../topics/paths.md) · [One pair](one_pair.md) ·
[Proof and readings](../checks/two_messages.md)

An atom is taking two paths through an apparatus. A piece of the Earth pulls on
it. By how much?

A Rule could use the Similarities between the participants in a single
calculation. Or we could have the participants send one another information
about where they are. That second idea needs a little care. **Can the recipient
read the message and keep a separate copy?**

We already tried [making a copy at every mark](a_fresh_copy.md). We chose how
much information to put in a copy. This time let the Rule choose. Let the two
participants ask questions, send replies and change what they ask next. Give
them as many exchanges as they like, provided they finish.

There is a limit on what they can accomplish this way. It comes from how much of
the atom's interference they have to leave intact.

## Four ways of seeing the effect

Give A two paths. Hold B still. Let A's paths meet. Vary the phase at the last
splitter and watch the fraction coming out one exit. It goes up and down. The
larger the swing, the better the **contrast**. One means the fraction can go all
the way from zero to one.

Move B and do it again. The swing may now come earlier or later. Call that
change of angle $\Omega$. Now exchange their jobs. By the
[Rule for one shared phase](one_pair.md) we should find the same change of
angle. We have four contrasts, two with A moving and two with B moving.

How well can we keep all four? Suppose the participants start independently,
each can change its own paths' phases, and only separately readable messages
pass between them. Keep the path populations unchanged and use ordinary linear
interference with all outcomes counted. Then

$$
\boxed{\text{average of the four contrasts}
\le \frac{1}{1+|\sin(\Omega/2)|}.}
$$

For a half turn the best they can do is **one half**. We can actually reach this
limit. Each participant sends a sign that's more likely to be right than wrong
about its own path. Each uses the sign it receives to change its own phase.
There is a [precise choice](../checks/two_messages.md#how-to-attain-the-limit)
of how reliable to make the two signs.

The reason for the limit is simple. Make the sign hard to read and the recipient
often shifts the phase the wrong way. Make it easy to read and the sender leaves
a good record of its own path. That costs the sender contrast.

**If we watch only A, there is a way out.** Have B send a very good sign and A
send a very bad one. Even for a half turn A can keep over 99.9 percent contrast.
B pays almost the entire cost. An experiment with just one interferometer can't
rule that out.

## What if the same Rule acts at both ends?

Try the following proposal for the weak pull.

1. Break the interaction into exchanges between pairs of participants. The
   participants in a pair are interchangeable for this purpose. If we reverse
   the arrangement and swap who moves, the same loss applies.
2. Each exchange leaves independent records. A later exchange can't erase them.
   They act independently on different atoms in a cloud.
3. Each exchange gives its share of the mutual phase. No individual share
   exceeds half a turn in magnitude. The total may be many turns.

An atom is a Collection. Imagine moving the entire atom up by the distance
between its paths. For each contributing pair, compare with moving the other
participant down the same distance instead. These are the two choices that
should cost the same. We let the loss be different once the other participant
has moved. This calls for a
[weaker bound](../checks/two_messages.md#when-we-see-only-one-end).

What tells us the total phase we have to pay for? A uniform pull would shift the
atom's phase either way. What matters here is **how much the pull changes with
height**. Moving each end once takes a second difference of the pair's phase.
Add those differences over all the participants and we get a second difference
of the whole source's contribution.

That gives us a way to do the test without entering $G$, the length of a tick,
the mass of the Earth, or a count of Entities in an atom. We need a measurement
of the gradient and a measurement of interference.

## Two experiments in the Stanford fountain

[Asenbaum and colleagues](https://arxiv.org/pdf/1610.03832#page=3) launched
rubidium to five different heights. With two groups of atoms ten centimeters
apart they measured gradients from about $1.40$ to $2.33$ millionths per second
squared. The apparatus, the pit and the surrounding building can all contribute.
We used the readings directly.

In a [different experiment](https://doi.org/10.1038/nature16155), Kovachy and
colleagues got the paths of rubidium as far as 54 centimeters apart. They
reported about 28 percent contrast. If we use even the smallest of the five
gradients for the central part of this flight, allow only 50 centimeters of
separation at the widest point and center the two measurements together, our
proposal allows **less than four parts in a million**.

The flights differed. The gradients are averages over a volume and over time. We
have to assume how well one measurement carries over to the other. The
[comparison of the flights](../checks/two_messages.md#two-flights) allows the
gradient to change sign along a flight. It also shows when the timing and
geometry assumptions matter.

## What did they actually see?

The phase wandered between trials. If all the atoms in one launch get the same
unexpected phase, they can still interfere together. On one trial many of them
leave through the first exit. On the next trial very few may. Losing contrast
**independently for each atom** should leave the fraction much steadier from
trial to trial.

The experimenters deliberately shifted the timing enough to suppress
interference. They published
[examples with and without that shift](https://www.nature.com/articles/nature16155/figures/7).
Here is the group with the largest separation.

![Twenty trials with shifted timing span 9.5 percentage points. Twenty trials with matched timing span 27.4 percentage points.](../../figures/two_messages.svg)

The extra spread is just what would be hard to keep with independent records.
The distinction between a phase shared by a cloud and a disturbance of the
individual atoms matters in both the [comment](https://arxiv.org/abs/1607.01454)
and the [reply](https://arxiv.org/abs/1607.03485) about this experiment.

[Counting how tightly the controls cluster](../checks/two_messages.md#count-the-controls)
lets us make the comparison without assuming the wandering phase is uniform. It
requires the background fluctuations to be comparable across both sets of
trials. The examples were taken in separate groups. We don't know how they were
selected. A change in the apparatus noise could affect this comparison.

## Which Rule do we keep?

I'd drop **fresh, independent, interchangeable pairs of readable messages** for
the ordinary weak pull, given the assumptions about the flights and the
controls. The loss is too large. Even a long conversation between the two ends
of a pair doesn't fix that.

A Rule could instead calculate [one phase for a pair of paths](one_pair.md)
without making a separate record of either one. A **shared** disturbance of many
atoms would also change the test. And a Rule allowed to use the other
Collections present might treat a bound participant differently from a freely
moving one.

[Hutchison's discussion of classical signals and interference](https://github.com/lukehutch/gr-qc/blob/8e9958439c13f6d27b6e35a90c4f3454bb8612cd/03_dynamical_fields/dynamical_fields_full.tex#L1579-L1586)
suggested this question.
[Altamirano and colleagues](https://arxiv.org/abs/1612.07735) had already tested
a continuous measurement and feedback Rule with the half-meter experiment. We
used finite exchanges and a measured gradient. The result restricts how a Rule
can use information. It leaves the
[strength of gravity](../strength/source_strength.md) open.
