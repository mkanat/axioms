# Why would inertia count Entities?

> **[Proposed Rules](README.md)** · The midpoint of two positions is available.
> Requiring an isolated Collection to repeat its step is a new Rule.

[Gravity](../../README.md) ·
[Source strength and inertia](../topics/strength.md)

_Research notes, December 20, 2026_

Three Entities push off a fourth. Each of the three gains one step to the right.
How much motion does the fourth pick up?

Here is a Rule that gives an answer without knowing what caused the push.

> Left alone, an Entity repeats its previous step. When two Entities change each
> other's motion, let their Collection continue the step it would have taken
> without that interaction.

## What does the Collection do?

Take two Entities at rest. In a drawing their Collection acts at the midpoint.
Move the first three units to the right. Where does the second have to go to
leave the midpoint in place? Three units to the left.

Now let the pair already be moving. Use the
[records of their positions](../../../gravity_from_similarity.md#91-how-to-keep-a-position)
to form their Collection at each reading. For an isolated pair require the
Collection **now** to act halfway between the Collection **one tick ago** and
the Collection **at the next reading**. This is the same construction we used to
[extend a ruler](../../../gravity_from_similarity.md#2-what-would-the-point-have-done-on-its-own).

If the two members gain $a$ and $b$ over their previous directed steps, their
Collection gains $(a+b)/2$. So $b=-a$. We can leave the strength and direction
of the interaction completely open and still get the recoil.

With more companions we apply the Rule to each pair's contribution. A third
Entity can change the motion of the first two taken together. We do not require
every pair's midpoint to coast through the whole tick.

## Count the recoil

Every pair contributes two changes that add to zero. Add them all. In the
opening example the fourth Entity must gain **three steps to the left**.

More generally, split an isolated system into two groups of $N$ and $M$
individuals. If each member of the first gains $a$ and each of the second gains
$b$, then

$$
Na=-Mb.
$$

That gives a meaning to twice the inertia. For the same measured recoil on the
other side, twice as many individuals moving together pick up half the change of
step. We count each distinct material Entity once. Putting the same Entity into
several Collections gives us more ways to ask questions about it.

## What if the members move differently?

An atom might turn or vibrate while it falls. Which part of the motion should we
call the step of the atom?

Ask for a way of reporting one step for the group with two properties.

- When all the steps agree, report that step.
- Leave the report unchanged by any internal pair exchange of the kind above.

Try steps of $5$, $1$ and $0$ along a line. Take two from the first and give
them to the third. Take one more from the first and give it to the second. Now
all three have $2$. The two requirements force us to report $2$ for the original
steps.

This always works. Call the sum of the steps $S$. Set one member aside. Bring
every other step to $S/N$ by exchanging the difference with that member. The
total stays $S$, so the last member must also have $S/N$. The **arithmetic
mean** is the only possible report. We used exchanges to compare lists of steps
in the proof. The atom can keep vibrating.

This matters for three members. The Collection $((A,B),C)$ gives half the weight
to $C$. An exchange between $B$ and $C$ can move its mark. We can
[compare sums](../../../gravity_from_similarity.md#92-how-to-compare-two-sums-of-steps)
without having to build a Collection that gives each member a third.

The recoil equation now works for changes in the two reported steps even if
every member moves differently. Applying it to a
[push between the tungsten loads](../traditional/laboratory/third_setting.md#can-we-test-whether-the-same-count-measures-inertia)
would test whether the same count governs their pull and their inertia.

## Does Change require this Rule?

[Change](../../../../time/relational_foundations_of_observable_time.md#22-change-and-rule-governed-creation)
lets the Observer change one Entity's Similarity relationships. It would also
allow the Observer to move the first member and leave the second alone. Our
choice to continue the motion of their Collection supplies the recoil.

In fact the midpoint can move while the Observer is partway through the Changes.
We compare complete readings. Creating a clock mark preserves every old answer.
Taking the new present as the occasion for motion is our
[working assumption](gravity_and_the_present.md#what-happens-at-a-tick). For a
clock with explicit triggers, entry into successive
[hand stops](../../../gravity_from_similarity.md#93-how-to-move-one-body-at-a-time)
can cause the individual Changes between readings.

## Can the Observer check the midpoint?

To check that two descriptions $L,R$ act at the same place, first see if they
already name the same participant. Otherwise take one Collection $Z$ containing
every existing label. Put $A=(Z,L)$ and $B=(Z,R)$. The common padding leaves the
equality question unchanged and supplies distinct representatives for the
questions below. We have at least three labels in the apparatus.

Ask $A$ whether it ties $B$ with $(A,B)$. The distances are $AB$ and $AB/2$.
They agree exactly when the two marks coincide. Or ask both questions from the
**new present** $T$.

1. Does $T$ tie $A$ with $B$?
2. Does $T$ tie $A$ with $(A,B)$?

Two distinct marks equally far from $T$ have a midpoint closer to it. So both
ties together give exactly the same test. To check coasting, use the present
Collection for $L$ and the pair of earlier and later Collections for $R$ once
the later reading exists.

[PairMotion.lean](../checks/PairMotion.lean) checks the permissible questions
and the recoil of a pair. [SharedSteps.lean](../checks/SharedSteps.lean) checks
the count and the uniqueness of the mean. Two further choices tell us
[how large a gravitational contribution could be](counting_gaps.md) and
[what to do when destinations coincide](sharing_a_step.md).
