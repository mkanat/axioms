# Can we get the earlier positions from the last two?

[Gravity](../../README.md) · [The present and finite Changes](README.md)

_Research notes, December 21, 2026_

A source has gone from $3.6$ to $4.2$ in a tick. We are at $6$. Which of its
earlier steps matters to us now?

Suppose the source has been repeating that step since setup, at least five ticks
ago. Four ticks back the distance to us was $1.8+4(0.6)=4.2$. Five ticks back it
was $1.8+5(0.6)=4.8$. By the [arrival Rule](what_exists_now.md) we want the step
**from five ticks back to four ticks back**.

![Four ticks provide too little distance. Five provide enough. Both tests use the same two present readings.](../figures/last_two.svg)

Where did we get the other end of that distance of $4.8$? The Observer isn't
allowed to imagine a point at $1.2$.

## Ask about the two readings we have

Call the two positions $Y,X$ in that order. Suppose we have them both as
Collections of existing Entities. Let $B$ be our position and $P,T$ the last two
marks. For $j$ ticks back we want to decide

$$
\left|(B-X)+j(X-Y)\right|\le j\,|T-P|.
$$

Try it for five ticks. Make three lists.

| List   | Entries                        |
| ------ | ------------------------------ |
| Middle | Five $Y$ and five $P$          |
| Left   | One $B$, four $X$ and five $P$ |
| Right  | Five $Y$ and five $T$          |

Pad each with the same six entries, including three different Entities. Pair
down each list as in
[the gravity paper](../../../gravity_from_similarity.md#92-how-to-compare-two-sums-of-steps).
Ask the middle Collection which of the other two it favors. Its distances to
them are $4.8/16$ and $5/16$. It favors the left. **This one Similarity question
does the test.** None of the three participants represents the source five ticks
ago.

We could do this for every tick back to setup. The ruler bounds the work. When
the source moves less than one gap per tick we can also
[search for the crossing](../propagation/six_readings.md#pick-the-records).

## What if the source is falling?

Write $X$ for the positions of all the bodies at one reading. Write $Y$ for
their preceding positions and $Z$ for the following ones. Consider a whole
family of proposed Rules. Let the bodies at $X$ determine a change of step
$F(X)$. Then

$$
Z=2X-Y+F(X).
$$

Here is a fortunate consequence of repeating the last step. **The same
calculation goes backward**.

$$
Y=2X-Z+F(X).
$$

Given $Z$ and $X$ we can get $Y$. This gives us the pair $X,Y$ for the next
calculation. If a companion made the source turn we need the companion too. In
fact we can use the entire arrangement whenever that's what determines $F$. If
the Rule also uses a date, use the appropriate existing mark on each pass.

To make this an actual finite procedure, suppose $F$ uses finite comparisons of
lengths and returns rational sums of differences of the positions. For example
the [equal shares Rule](../early_rules/equal_shares.md) compares each separation
with multiples of a ruler gap to decide the fraction to take. That proposal has
[problems as a law of gravity](finite_pull.md). It's useful here because the
fractions can change as the bodies move.

Put the expression for $Y$ straight into the next calculation. Keep just the
counts of occurrences of the original participants and their rational
multipliers. We can still make every comparison as above.

1. Clear the denominators on both lengths by the same multiplier. Each
   difference now gives a list of signed counts adding to zero.
2. Make a common list with enough copies of each participant to pay for the
   larger subtraction from either list. Add three distinct reference Entities
   and pad to a power of two.
3. Use this list for the middle participant. Apply the first signed counts to
   get the left list and the second to get the right. The three lists have the
   same length. Taking their means divides both distances by the same number.

If two lists are identical, settle the matching distances or the zero distance
directly, using the
[position equality test](finding_the_body.md#how-much-of-the-setup-must-we-recognize)
if necessary. Omit a pairing of a participant with itself. With different
contribution lists we get distinct participants, each containing three
representatives. These are
[permitted questions](../../../../space/space_from_reason_alone.md#28-participation).

This gives a way to ask about an earlier position even when we can't construct a
Collection at that position. The algebra tells us **which Collections of things
we have** to compare.

## Where do $X$ and $Y$ come from?

We can keep making [one new record per body per date](finding_the_body.md). Here
is a different physical proposal with a fixed number of moving Entities.

Give a body three Entities. For each one use a different reference $A=(U_0,C_k)$
from [the list construction](finding_the_body.md#read-a-date-and-a-body). Use
the first three references for the first body, the next three for the second,
and so on. Put each Entity $R$ where $(A,R)$ gives a position on the material
level. The test for the matching reference is always the same. Does $(A,R)$ tie
$D$ and $E$? All the references use the first mark, so the heights of the moving
Entities stay fixed and distinct. Count the Entities off the clock row and
divide by three to find the number of bodies in this setup.

Label each body's three readings $0,1,2$ by their order in its group. Prepare
readings zero and one. Start the third at any allowable value. At each new
present count the marks from $U_0$ and use the remainder on division by three.

| New mark | Read the older position from | Read the newer from | Write in |
| -------- | ---------------------------: | ------------------: | -------: |
| 2        |                            0 |                   1 |        2 |
| 3        |                            1 |                   2 |        0 |
| 4        |                            2 |                   0 |        1 |
| 5        |                            0 |                   1 |        2 |

For each new position $Z_i$ require $R+A=2Z_i$. Use the signed counts and
[two ties](../../../gravity_from_similarity.md#92-how-to-compare-two-sums-of-steps)
to fix $R$. The two columns we read remain untouched throughout. Select the
first write that still disagrees with the calculation. Each Change removes one
disagreement. If every answer already agrees, we're finished. This takes at most
one Change per body, even if two bodies exchange places.

Here a body's position at a mark **is a Collection** selected by that mark.
There is no additional Entity traveling along the line in the picture. The
grouping and the selection are parts of this proposal. The axioms don't require
bodies to have three constituents or to use that arrangement. The test below
used nine moving Entities to follow three bodies through 25 dates. The only
additions were time marks.

## What would make this fail?

Suppose an unknown push $J$ was also possible. Now we have $Z=2X-Y+F(X)+J$.
Changing $Y$ and $J$ by the same amount leaves both $Z$ and $X$ alone. Reading
those two positions can no longer tell us $Y$. Finding the thing that made the
push, and learning enough from its current relationships, might settle the
question.

There is a second possibility even for a Rule with a delay. Suppose all the
inputs at setup are still given by fixed Collections in the present, and there
have been no independent choices since. We can calculate forward from those
inputs as far as the existing marks go. The same list procedure works if each
step uses the comparisons and fractions above, including comparisons involving
any earlier step. Two fixed initial readings and one changing output per body
suffice in this case too. A later independent choice needs its own present
evidence, such as [the hand](what_exists_now.md#one-hand-can-do-it).

We have to check this condition for a proposed gravity Rule. If the step depends
on what arrived from a distant body we can't simply write $F(X)$ and assume we
can go backward. That would assume the very information we set out to recover.

[Check both constructions and the reversal in Lean](../checks/current.md)
