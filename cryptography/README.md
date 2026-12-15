# Cryptography From Reason Alone

Read the [illustrated paper](cryptography_from_reason_alone.md)
[[PDF]](cryptography_from_reason_alone.pdf)
[[TeX]](cryptography_from_reason_alone.tex) or the
[mathematical proofs](formalized.md) [[PDF]](formalized.pdf)
[[TeX]](formalized.tex).

## A secret you can try with two mugs

Suppose I live across the street from you. A red mug in my window means we're
having dinner together. A blue one means we aren't.

Our neighbor Eve knows that, too. So, before we go home, you and I decide
privately whether to keep the meanings or swap them.

Tonight Eve sees a blue mug. Can she tell whether to expect you at my house?

![A blue mug can mean yes if we swapped the meanings or no if we kept them.](figures/same_mug.svg)

Try it with a friend. Have your friend pick one of the two rows and tell you
just the middle column. Look at the mug in the window. You can work out the
answer. Anybody who missed that private conversation can still explain the mug
either way.

The mug you meant to show is the **message**. The private instruction is the
**key**. The mug in the window is the **ciphertext**.

When we say something stays secret here, we mean that every possible message
still fits what Eve saw. If Eve knows you almost always come over on Tuesdays,
she might make an excellent guess. We're asking what she can deduce for certain.

## Now try it three evenings in a row

Keep the same private instruction. Here is Eve's notebook.

![Eve saw blue, blue, red. The possible answers are no, no, yes and yes, yes, no.](figures/one_rule.svg)

Which night did you change your plans? Eve can tell. And if you tell her you
came over on Monday, she knows the answer for all three nights.

What would fix that? Privately make a separate choice for each evening. Allow
_every_ combination, including three keeps or three swaps. Try writing down any
three answers you like. Can you find instructions that make them come out blue,
blue, red?

## Hide a spot on a map

Take two copies of a map. Mark the same public starting point O on both. You and
a friend agree on a private point K. Pick a spot M for your friend to find.

![Both diagonals have the same middle H. Sending uses M and K. Reading uses O and C.](figures/same_middle.svg)

1. **Send.** On scratch paper, find the middle of the line from M to K. Call it
   H. Go from O to H and then just as far again in the same direction. That's C.
   Show only C on the public map.
2. **Read.** Have your friend find the middle of the line from O to C. That's H
   again. Starting at K, go to H and go just as far again. Did your friend find
   M?
3. **Try Eve's problem.** Cover up K. Pick any spot you think I might have
   meant. Go from there to H and just as far again. You've found a private point
   that would make your guess work.

You can do all three steps on a single strip of paper. Here's the same public
result with three different hiding places.

![On three copies of a ruler, O and C stay put while the message M and the private point K vary.](figures/same_output.svg)

You have to be allowed to extend the paper. If Eve knows how far you could have
moved the dot, she can rule out hiding places too far away. And if I use the
same K for a second spot, she learns exactly how far and in which direction to
go from one spot to the other.

![The step from M to N is exactly the step from C to D.](figures/same_step.svg)

## Can we make the drawing harder to recognize?

Try two dials. The message is a pair of positions, one on each rim. Put a
private dot K inside the first dial.

![The compass opening from X to K goes twice around part of the other dial, from Y to H to Z.](figures/double_swing.svg)

Leave X alone. Open a compass from X to K. Starting at Y, use that opening to
step forward along the other rim twice. Show your friend X and Z.

How can your friend get Y back? X is still there. Your friend knows K. So your
friend can open the compass just as far and go backwards twice. Now try changing
the first dial using the new position on the second one.

There's a catch. If Eve ever sees where a turn started _and_ ended, she can find
the missing stop halfway around the part of the rim you used. Now she knows how
far you opened the compass.

![The middle stop H bisects the forward trip, even when that is the long way around.](figures/halfway.svg)

Three suitable examples can tell her exactly where K is. The paper shows how
this can happen even when we use a third dial and publicly pick a new starting
point each time. Being able to undo the turns proves that your friend can read
the message. How much work Eve has to do for longer chains is a separate
question.

## Why start with space?

[Space From Reason Alone](../space/space_from_reason_alone.md) starts with the
ability to tell things apart and ask which of two things a third is more like.
Just telling two things apart is enough for the mugs. Two questions about
similarity let us put a point exactly halfway between two others. That's the
whole trick behind the map.

What the geometry can't give us is a private conversation. We say explicitly
what you and I share and what Eve gets to see. These examples explore what
follows from that agreement. They give no guarantee of safety for real
correspondence.

The [Lean proofs](lean/ReasonCrypto.lean) use the current space project to check
the key-count bound, the mugs, the map, and parts of the arguments about the
dials and error correction. The [proof index](formalized.md#lean-proof-index)
lists the exact statements.

The [earlier guide and paper](archived/README.md), including the original
figures and Lean project, are preserved under `archived/`. They use the earlier
system of axioms.
