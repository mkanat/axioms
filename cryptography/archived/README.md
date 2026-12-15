# Relational Foundations of Cryptography — A Plain-English Guide

> **Note:** This README is a simplified plain-English summary, not the paper
> itself. For the full formal definitions, theorems, and proofs, read
> [**Relational Foundations of Cryptography: Deriving Secrecy Without Numbers**](relational_foundations_of_cryptography.md)
> ([PDF](relational_foundations_of_cryptography.pdf) ·
> [LaTeX](relational_foundations_of_cryptography.tex)).

Suppose you can recognize two objects, and you want to show one of them in
public while keeping your real message secret. How does secrecy even get off the
ground when you have no numbers, no computer bits, and no probability?

The paper builds on the number-free geometry in
[**Relational Foundations of Space**](../../space/archived/README.md) and the
motion and automatic-rule foundations in
[**Relational Foundations of Observable Time**](../../time/README.md), with
computer-checked proofs in [lean/](lean/) (written in Lean 4, a program that
checks math proofs step by step, indexed in the
[Lean proof plan](lean/PROOF_PLAN.md)).

---

## Summary

Modern cryptography usually starts with whole numbers, computer bits (`0` and
`1`), probability, and step-counting machines already built in. Starting only
from the [base rules](../../README.md)—an observer who can create things, tell
them apart, compare differences, move things, and tie changes together with
automatic rules—this paper asks what else two observers need to keep messages
secret:

- **A single public output can leave both messages possible.** With just two
  recognizable objects and one private coin-free choice (_keep_ or _swap_), an
  outsider who sees the object shown can explain it either way—no space, time,
  numbers, or probability required.
- **Simple geometric scrambling collapses.** Chain together 100 rounds of
  sliding, rotating, zooming, or flat slanting, and knowing where just three
  corners of a triangle landed lets an outsider undo the entire chain at once.
  On a straight line, order-preserving scrambling falls to a simple "higher or
  lower?" midpoint search.
- **Three known examples can expose a short cipher.** The sender can scramble
  points on circles and the receiver can reverse every swing. For one full
  three-circle block, Eve can locate all three secret anchors if the three known
  examples give her a triangle of reference points for each anchor. Different
  public starting points on the third circle can still do this.
- **Correcting a small error at every round can keep a message readable.**
  Choose a finite set of official spots. If a round sends each spot to another
  official spot and a small slip leaves it inside the right region, snapping it
  back prevents errors from building up.

---

## The Big Question

Almost all modern cryptography starts with a big toolkit already on the table:
whole numbers, computer bits (`0` and `1`), probability, clock arithmetic, and
computers that count steps.

This paper asks: **what if you throw all of that away?**

Starting only from the [base rules](../../README.md)—an observer with no space,
no time, no energy, and no numbers, who can only create things, tell them apart,
compare differences, change differences, and tie changes together with automatic
rules—can you still build real cryptography?

### A quick note on "without numbers" and messages

- **The observer never uses numbers.** Inside the world being constructed, the
  observer never counts, measures lengths in centimeters, or writes down
  coordinate grids. Whenever the paper uses algebra or calculus in its proofs,
  it explicitly treats them as an **outside analyst's ruler** for checking what
  the number-free observer built.
- **What is a "message" without an alphabet?** Because there are no letters or
  numbers here, a "message" (called a **plaintext** in cryptography) is simply a
  chosen creation—or later, a chosen point on a flat plane or circle. The
  scrambled public result is called the **ciphertext**. Keeping a message secret
  means hiding _which_ creation or position was chosen, as well as how different
  messages relate to one another (such as whether two messages are equal, or
  which two are closer together).
- **How the earlier foundations fit in.**
  [Space](../../space/archived/README.md) supplies a flat 2D plane built purely
  from difference comparisons and compass-and-straightedge crossings.
  [Observable time](../../time/README.md) adds changing distances and automatic
  rules—letting an observer specify ahead of time how one change triggers
  another action.

---

## Act 1: The Smallest Possible Secret (No Space, No Time)

Before building geometry or clocks, the paper asks: **do the basic observer
rules by themselves guarantee that secrets exist?**

**No.** Imagine a world where every observer sees every creation and every rule.
All the basic rules are satisfied, yet nothing can be hidden—anyone who sees the
rule can simply run it backward.

So the paper names the first extra assumption needed for secrecy:

> **Extra assumption 1 (privately shared rules):** The sender and receiver
> privately agree on which scrambling rule they will use from a public menu of
> rules. An outsider knows the menu and the public setup, but not which rule was
> chosen. Before seeing an output, the outsider treats every message paired with
> every menu rule as possible.

### Form 0: The Two-Creation Mask

The message is one of two recognizable public objects, **A** or **B**. The
private choice tells the sender what to show: **Keep** means show the message
itself; **Swap** means show the other object. The sender only needs to recognize
the two objects to carry this out (an automatic device presenting repeated
messages would also need a trigger for each send, even when sending the same
message twice).

| Message (plaintext) | Shared secret rule | Object shown (ciphertext) |
| :------------------ | :----------------- | :------------------------ |
| Object A            | Keep same          | Object A                  |
| Object A            | Swap               | Object B                  |
| Object B            | Keep same          | Object B                  |
| Object B            | Swap               | Object A                  |

- **Exact reversal for the insider:** The receiver follows the exact same
  instruction—keeping twice or swapping twice always restores the original
  message.
- **Unconditionally secret (for one use):** Suppose an eavesdropper sees public
  output **A**. Could the message have been **A** (under "keep same")? Yes.
  Could it have been **B** (under "swap")? Also yes. Even with unlimited effort,
  the output rules out _neither_ message. This is a number-free,
  probability-free version of a **one-time pad** (a secret scrambling rule used
  once and discarded).
- **The catch (reusing one secret rule):** Reuse the _same_ rule on two
  messages, and the eavesdropper immediately learns whether the two messages
  were equal or different—same public output means same message; different
  public outputs mean different messages—without needing a single distance
  comparison.

![How the two-creation mask keeps one message completely hidden while reusing the rule leaks equality](images/two_creation_mask.svg)

### Sharing geometric positions without coordinates

When the paper moves to geometric ciphers on the flat 2D plane, everyone shares
a public three-corner reference triangle (and may also build helpful public
landmarks like midpoints in advance, which gives a head start without enlarging
the reachable plane). Just as GPS locates a point from its distances to three
known stations, any point in the plane is pinned down by its distances from the
three triangle corners—provided the sender supplies enough context for the
recipient to reconstruct it without leaking private intermediate steps.
[Public setup and position sharing in the paper](relational_foundations_of_cryptography.md#3-minimal-non-geometric-secrecy-epistemic-partitioning-and-form-0)

![Sharing a position without coordinates using distances from three corners of a shared triangle](images/sharing_position_gps.svg)

---

## Act 2: Bounded Work, "What Is Still Possible," and the Collapse Theorem

### Counting work and measuring secrecy without probability

To go beyond single-use masks and study reusable ciphers, the paper names its
second extra assumption:

> **Extra assumption 2 (counting the work):** Whoever runs a chain of scrambling
> rounds follows the chosen steps in order. Count **one inspection** each time
> the procedure asks whether two distances are equal or whether one is smaller
> than the other. If it asks a helper procedure for an answer, count the
> inspections that helper performs too. Someone who finds a clever shortcut only
> pays for the inspections the shortcut actually uses.

Recognizing an object you have already seen costs **zero inspections**. Checking
whether a point lies on a circle costs **one** (comparing its distance from the
center with the radius). If the sender instead gives you exact drawing
instructions, you can sometimes work out the answer by copying and reading their
marks, with zero distance inspections. You may still need to create many marks
to do it. Asking the sender a question is counted separately. Those counts make
sense on their own even if nobody runs a clock; to display them visually, you
could optionally move the [time paper's](../../time/README.md) clock hand
through one full return per inspection so each inspection leaves one mark along
a straight row.

![An optional clock display for comparing how many difference inspections two runs perform](images/inspection_ruler.svg)

Cryptographers test ciphers against increasingly powerful outsiders: a passive
eavesdropper who only sees ciphertexts, an outsider who also has a few old
plaintext–ciphertext examples, or an interactive outsider who can feed chosen
test inputs into the encryption or decryption machine (**forward queries** and
**inverse queries**).

Because there is no probability or dice-rolling in this world, secrecy is judged
purely by **what is still possible** (called _possibilistic secrecy_ in the
paper). An outsider can only be sure of a yes-or-no answer if _every_ remaining
message-and-rule explanation that fits what they saw agrees on that answer. Two
levels of secrecy matter:

- **Unconditional secrecy:** Even with unlimited work, both "yes" and "no"
  explanations still fit the public output—just like seeing one output of the
  two-creation mask.
- **Bounded-work secrecy:** There _is_ a way to figure out the answer in
  finitely many inspections, and we ask whether a given inspection budget is too
  small for _any_ sound method to guarantee the right answer. _(The paper also
  distinguishes genuine hardness from fake slowdowns: simply padding an
  encryption call with pointless extra comparisons doesn't count as a real lower
  bound, whereas leaking an answer through an early public clue can settle a
  question before a slow call even finishes.)_
  [Inspection cost and pending calls in the paper](relational_foundations_of_cryptography.md#41-geometric-schedules-and-oracle-query-cost)

### Why simple geometric chains collapse

Suppose you want to hide which of two messages was closer to a public landmark,
whether two distances were equal, or whether one message sat straight between
two others (judged across the whole constructed plane, since looking only at a
few displayed dots can mislead you).

Naturally, you might try stacking 100 rounds of simple geometric moves—slides,
rotations, zooms, or flat slants. The paper's **Collapse Theorem** proves why
naive chaining falls apart completely:

- **Slides, rotations, uniform zooms, and flat slants or stretches:** Knowing
  where just **three corners of a triangle** ended up lets an outsider
  reconstruct the input for _any_ output directly—no matter whether the chain
  had 3 rounds or 10,000! For distance-preserving moves or uniform zooms, just
  two known pairs suffice if you know whether the move flips the sheet over.
  Neither shortcut needs any extra test queries.
- **Order-preserving scrambling along a line:** If a chain along a line keeps
  points in order (or cleanly reverses their order), two known pairs tell you
  which direction it runs. With test queries, an outsider can jump outward to
  trap the hidden input in a bracket and then test its **midpoint** over and
  over—a geometric "higher or lower?" search that cuts the remaining interval in
  half every step, narrowing it below any chosen target width. Even a tiny
  interval can contain both a marked point and other points. Deciding whether
  the input is exactly that point may need a different question.
  [Collapse theorem in the paper](relational_foundations_of_cryptography.md#44-the-collapse-theorem)

![Why simple geometric chains collapse: 3 triangle corners undo flat moves, and midpoint halving corners points on a line](images/collapse_shortcuts.svg)

The circle constructions use changing compass openings to leave these simple
families. The next question is what an outsider can still learn from them.

---

## Act 3: Four Geometric Constructions (Forms I–IV)

Using only compass-and-straightedge moves on the shared flat plane, the paper
builds four progressively richer ways to scramble points.

### Form I: Parallelogram Displacement (Geometric One-Time Pad)

- **How it works:** Pick a secret shift point (relative to a public starting
  corner). To encrypt a plaintext point, slide it by that exact same shift by
  completing a parallelogram. To decrypt, slide back.
- **What it achieves:** **Proved unconditionally secret on a single use**—any
  point on the entire plane could have produced the observed ciphertext under
  some secret shift.
- **Its limit:** Reuse the same shift on two messages, and the exact distance
  and direction between them stay completely exposed.

### Form II: Iterated Bisector Folding (One-Way Ambiguity)

- **How it works:** Pick a secret dividing mirror line and fold the plane in
  half—points on one side stay put, while points on the other side reflect
  across the crease.
- **What it achieves:** Instantly destroys straight-line betweenness and
  ordering across the crease. A spot on the kept side has two possible origins,
  a spot on the crease has one, and a spot on the discarded side has none.
- **Its limit:** Because two points land on the exact same spot, folding **loses
  information**. Even the authorized receiver who knows the mirror line cannot
  tell which side of the crease the original point came from. It is an
  information-losing folding step rather than a reversible cipher (and not a
  digital fingerprint/"hash" function either, since anyone who knows the crease
  can trivially unfold backward to find _a_ matching input).

![Sliding versus folding space: Form I and Form II](images/forms_1_and_2.svg)

### Form III: The Dual-Circle Chord-Swing Cipher (Reversible Geometric Cipher)

This is the centerpiece of the paper: a purely compass-and-straightedge cipher
that bends, folds, wraps around circles, and **still decrypts cleanly** for the
insider.

![How one round of the Dual-Circle Chord-Swing Cipher works](images/form3_chord_swing.svg)

- **The setup:** A message is a pair of points sitting on two matching public
  circles—like two dials on a combination lock. The secret chain is a sequence
  of **off-center anchor points**, sitting strictly inside the two circles.
- **One round:** Hold the first dial point still on Circle 1. Open your compass
  to the straight-line distance (the **chord**) from that dial point to the
  secret anchor inside Circle 1. Carry that compass width over to Circle 2, put
  the compass needle on the second dial point, and mark where that width crosses
  Circle 2 in the forward direction—then swing **a second time** (a _double
  swing_, which can sweep nearly all the way around Circle 2 without ever
  hitting a wall).
- **Alternate:** In the next round, hold the new position on Circle 2 still,
  measure its chord to a secret anchor inside Circle 2, and double-swing the
  point on Circle 1!
- **Why the receiver can undo every swing:** Two mirror-image points on Circle 1
  can produce the same compass width—so you couldn't invert Circle 1 from the
  swing alone. Because Circle 1's point stayed fixed during the round, the
  receiver still has it, measures the exact same chord, and swings Circle 2
  **backward** twice.
- **What one round costs.** Once the two candidate spots are ready, one distance
  comparison picks a crossing. Preparing those candidates also takes work. With
  the seven point descriptions supplied from the starting triangle, the paper's
  drawing procedure uses at most 145 distance inspections for one signed swing.
  In a worked example, changing which circle it checks first changes the count
  from eight to seven.
  [Form III in the paper](relational_foundations_of_cryptography.md#53-form-iii-the-dual-circle-chord-swing-cipher)
- **Why it escapes simple collapse:** Because the anchors sit off-center, each
  swing bends and wraps around the circles rather than sliding them linearly.
  The paper proves that chains of up to 4 rounds with off-center anchors can
  never collapse into a flat straight-line warp.
- **Why 1, 2, and 3 rounds aren't enough:**
  - _1 or 2 rounds:_ Two messages that share the same first dial position keep
    the exact same distance between their second dial positions. Three suitable
    known input–output pairs can also reveal the anchors. Each observed pair of
    swings gives the distance to an anchor. Distances to the three corners of a
    triangle locate it.
  - _3 rounds:_ Even though 3 rounds fix that leak, the paper proves an exact
    **4-query fingerprint**—using up to 3 forward test queries and 1 decryption
    query—based on a simple fact about circles: rotating by A then B gives the
    exact same result as rotating by B then A. _Every_ 3-round chord-swing
    cipher must obey that geometric identity, so any black box that violates it
    can be ruled out as a 3-round chord-swing cipher with just four queries. One
    encryption already gives a simpler test: after three rounds the first dial
    must move. An unchanged first dial rules the family out. _(This mirrors a
    famous 3-round weakness in classical digital ciphers built from alternating
    rounds.)_

At every fixed number of rounds, a pair of very close inputs must produce nearby
outputs. This also tells Eve something about hidden messages. If two ciphertexts
are close enough and a third is far enough away, she can tell which message was
closer to the first without asking Alice any questions. If the rules require
messages to start a fixed distance apart, this particular test eventually stops
working as the number of rounds grows.

![Why 1, 2, and 3 rounds of the two-circle cipher are not enough](images/three_round_weakness.svg)

### Form IV: Difference-Controlled Modulation (Three Circles + Fresh Public Starting Point)

Bare Form III always produces the exact same ciphertext if you encrypt the exact
same message twice. Trying to fix that by just adding a fresh public shift _at
the end_ fails, because an outsider can simply undo that public shift.

![Steering the secret anchor with a public nonce in Form IV](images/form4_modulation.svg)

- **How it works:** Add a **third circle** holding a fresh, non-repeating public
  point (called a **nonce**—a value used once). Before Round 1 swings Dial 2
  using Dial 1, copy the public point's position onto Circle 1 and replace the
  secret anchor with the **midpoint** between the fixed secret anchor and that
  copied public point. Because the midpoint between an inside point and a rim
  point always stays strictly inside the circle and off-center, every swing
  remains valid and fully reversible.
- **What the public starting point changes.** The first round uses the midpoint
  between it and a secret anchor. Later rounds move all three dials. Distinct
  public points always produce distinct Round 1 internal anchors, yet the
  authorized receiver can still unwind every round cleanly with compass and
  straightedge. At a fixed number of rounds, using two very close public points
  for the same message always gives nearby outputs. So if Eve sees widely
  separated outputs at those public points, she knows the messages differed.
- **What one block reveals.** Each dial moves exactly once in the first three
  rounds. From three known messages and their outputs, Eve can draw three
  reference points for each secret anchor. If each group of three forms a
  triangle, she can recover every anchor. Such examples exist for every key,
  even when the third dial starts at a different public point each time.

### Summary of the Five Forms

| Construction                                   | Setting              | Reversible? | Reusable?         | Key Takeaway                                                      |
| :--------------------------------------------- | :------------------- | :---------- | :---------------- | :---------------------------------------------------------------- |
| **Form 0** (Two-Creation Mask)                 | No space (2 objects) | Yes         | No                | Minimal unconditional single-use secrecy; no space or time needed |
| **Form I** (Parallelogram Displacement)        | Flat plane           | Yes         | No                | Geometric one-time pad; reuse leaks exact distances & directions  |
| **Form II** (Bisector Folding)                 | Flat plane           | No (2-to-1) | —                 | Breaks ordering & betweenness, but loses information              |
| **Form III** (Dual-Circle Chord-Swing)         | 2 circles            | Yes         | Law can be reused | Three suitable known pairs give the anchors at one or two rounds  |
| **Form IV** (Difference-Controlled Modulation) | 3 circles            | Yes         | Law can be reused | Three suitable known pairs give all the anchors of one block      |

---

## Act 4: Noise, Stretching, and Why Cryptography Goes Digital

So far, the receiver is assumed to work with perfect geometric precision. What
happens in a slightly noisy world, where points can wobble a tiny bit?

Here the paper uncovers a deep geometric tension—and shows how **digital
cryptography** naturally arises to solve it:

1. **Capped at fixed depth—but growing fast with each round:** For a two-circle
   cipher (Form III) of a fixed number of rounds, the paper proves an **exact,
   sharp worst-case error multiplier**: tiny input differences can grow by at
   most **3×** in 1 round, **7×** in 2 rounds, **17×** in 3 rounds, **41×** in 4
   rounds, and so on (growing by roughly **2.41× per round**). Remarkably, this
   cap holds uniformly _no matter how close the anchors get to the rim of the
   circle_, and extends cleanly when the anchors themselves wobble slightly.
2. **Stretching forward means blowing up noise backward:** Every chord-swing
   round slides circles like kneading dough without changing its total
   size—wherever encryption _stretches_ tiny regions in one direction, it must
   _squeeze_ them by the exact opposite factor in the perpendicular direction.
   When you decrypt, that squeezed direction **stretches back out**, magnifying
   tiny ciphertext wobble!
3. **Deep chains can crush opposite messages together:** At a small fixed number
   of rounds, point 1 keeps small errors capped. But what if you stack _many_
   rounds? Even if you force every anchor to stay safely inside a small disk
   near each circle's center, the paper proves that there exists a single
   infinite sequence of anchors that drives two completely opposite plaintexts
   **arbitrarily close together**. Over enough rounds, an arbitrarily tiny
   wobble in the ciphertext can decrypt to the opposite side of the circle!
4. **The cure — digital snapping:** How do you survive noise at _any_ depth?
   Using the exact same basic rules, you can designate a finite ring of official
   marker points around a circle, surround each marker with its own
   non-overlapping "catch basin" (decoding arc) wider than the per-round noise,
   ensure each round cleanly shuffles the official markers onto one another, and
   **actively snap** every slightly drifted point back to its basin's official
   marker after every round. Because errors are wiped out before the next round
   starts, exact recovery is guaranteed at **any depth**—showing how
   noise-immune digital symbols emerge naturally inside a purely relational
   world.

![Continuous area-preserving noise amplification versus discrete active snapping](images/noise_and_snapping.svg)

---

## Try It Yourself: Worked Real-World Examples

You don't need a computer, a calculator, or even a numbered ruler to try the
paper's ideas. Here are four concrete kitchen-table walkthroughs showing how two
people—**Alice** and **Bob**—can actually encrypt and decrypt messages while an
eavesdropper (**Eve**) watches everything done in public.

### Example 1: Sending a Yes/No Secret Across the Street (Form 0)

**What you need:** Two recognizable objects (say, a **Red Mug** and a **Blue
Mug**).

- **Public agreement (Eve knows this too):** Red Mug means **Yes** ("meet
  tonight"); Blue Mug means **No** ("cancel").
- **Private secret (only Alice and Bob know):** Earlier in private, Alice and
  Bob agreed on one of two rules: **"Show as-is"** or **"Swap."** Suppose they
  privately picked **Swap**.
- **Alice encrypts:** Alice wants to send **Yes** (Red Mug). Because their
  secret rule is **Swap**, she sets the **Blue Mug** on her windowsill.
- **Bob decrypts:** Bob walks by, sees the **Blue Mug**, applies **Swap** again,
  and reads **Red Mug = Yes**.
- **What Eve sees:** Eve sees the **Blue Mug**. Could Alice mean **No** (under
  "Show as-is")? Yes. Could Alice mean **Yes** (under "Swap")? Also yes. Even if
  Eve studies the mug as long as she likes, either message still fits. The paper
  assigns no odds to the two explanations. If they reuse the rule tomorrow and
  Eve sees Blue then Red, she immediately knows the answer changed from one
  night to the next.

### Example 2: Hiding a Treasure Spot on a Blank Map (Form I)

**What you need:** Two identical blank sheets of paper with the same public
starting triangle drawn on them (one corner marked **O**), a compass, and an
unmarked straightedge.

- **Private secret (only Alice and Bob know):** Before parting ways, Alice and
  Bob poke one secret pinhole **K** somewhere on their identical maps.
- **Alice encrypts her secret spot M:**
  1. Using the compass and straightedge, Alice finds the exact **midpoint**
     between her secret spot **M** and the secret pinhole **K** (draw two equal
     circles centered at **M** and **K** big enough to cross twice, connect the
     two crossings, and mark where that line crosses the segment **M–K**).
  2. She lays her unmarked straightedge from the public corner **O** through
     that midpoint, and uses her compass to step the exact same distance out the
     other side to mark the public ciphertext dot **C**. _(That completes a
     parallelogram, sliding **M** by the exact same shift that carries **O** to
     **K**.)_
  3. She hands the map showing **O** and **C** publicly to Bob (keeping **K**
     and **M** off the public sheet).
- **Bob decrypts:** Bob marks his private copy of **K** on the sheet, finds the
  midpoint between public **O** and public **C**, draws a straight line from
  **K** through that midpoint, and steps the same distance out the other
  side—landing squarely back on **M**.
- **What Eve sees:** Seeing only **O** and **C**, _every_ single spot on the
  entire sheet could be **M** for some secret pinhole **K**. Just never reuse
  **K** on a second map—if Alice shifts two spots with the same **K**, the
  distance and direction between the two public dots give away the exact
  distance and direction between the two real spots.

![Three-step blank-map recipe for hiding and recovering a secret spot with only a compass and unmarked straightedge](images/worked_map_shift.svg)

### Example 3: Encrypting a Two-Letter Code With a Compass (Form III)

**What you need:** Two identical sheets of paper, a compass, and an unmarked
straightedge—no protractor, no degrees, and no numbers.

- **Public board (Eve knows this too):** Draw two matching circles side by side
  (**Dial 1** and **Dial 2**), mark **clockwise** as the forward direction on
  both, and place eight evenly spaced letter dots (**A–H**) around each rim so
  you can read two-letter codes off them. _(The cipher itself never uses
  letters—only dots on circles!)_
- **Private secret (only Alice and Bob know):** Secretly poke two off-center
  pinholes: **Anchor 1** strictly inside Dial 1, and **Anchor 2** strictly
  inside Dial 2. We use two rounds so you can trace each swing by hand. The
  paper proves exact reversal at every depth. How difficult it is for an
  outsider to answer a specified question about a message remains open for
  longer chains.

![Hands-on walkthrough: Alice encrypts C-A in two compass rounds and Bob decrypts in reverse](images/worked_compass_example.svg)

- **Alice encrypts the message "C–A" (Dial 1 starts at C, Dial 2 starts at A):**
  1. **Round 1 (hold Dial 1 still; swing Dial 2 twice):** Put your compass
     needle on **C** on Dial 1, open the pencil leg to touch secret **Anchor
     1**, and lock the compass width. Lift the compass to Dial 2, put the needle
     on **A**, and mark where that width crosses the rim going **clockwise**.
     Put the needle on that landing dot and swing the **same** width clockwise
     one more time to mark **Y1**. _(Notice **Y1** doesn't have to land on a
     letter mark—it's just an exact spot on the circle! Dial 1 stays untouched
     at **C**.)_
  2. **Round 2 (hold Dial 2 still; swing Dial 1 twice):** Put your compass
     needle on **Y1** on Dial 2 and open the pencil leg to touch secret **Anchor
     2**. Carry that new width over to Dial 1, start at **C**, and swing
     **clockwise** twice to mark **X2**. _(Dial 2 stays untouched at **Y1**.)_
  3. **Publish the ciphertext:** Alice sends the pair of public dots (**X2** on
     Dial 1, **Y1** on Dial 2).
- **Bob decrypts (exact reversal—in reverse order!):**
  1. **Undo Round 2 first:** Because Dial 2 stayed untouched during Round 2, Bob
     still has **Y1** right in front of him! He sets his compass from **Y1** to
     secret **Anchor 2**, carries that width to **X2** on Dial 1, and swings
     **counter-clockwise** twice—landing right back on **C**.
  2. **Undo Round 1 next:** Now that Bob has **C** back on Dial 1, he sets his
     compass from **C** to secret **Anchor 1**, carries that width to **Y1** on
     Dial 2, and swings **counter-clockwise** twice—landing right back on **A**.
  3. **Result:** Bob reads **"C–A"** exactly—with zero numbers, zero
     protractors, and zero arithmetic.

### Example 4: Surviving Shaky Hands With Digital Snapping (Act 4)

What if your pencil lead is thick or your compass slips by half a millimeter on
each swing? Over 20 continuous rounds of Example 3, tiny slips can snowball
until Bob lands on the wrong side of the circle.

Try the same idea with official dots and a public rule for moving them:

1. **Mark the dial.** Space eight letters A–H evenly around the rim and divide
   the rim halfway between neighboring letters.
2. **Move from letter to letter.** Advance one letter clockwise each round. To
   reverse a round, go one letter counterclockwise.
3. **Snap after every round:** After each round, if your slightly shaky compass
   tip lands anywhere inside **F**'s slice, **snap your pencil right back to the
   exact official dot F** before starting the next round.

As long as each slip stays strictly inside the intended slice, every tiny error
is wiped clean before the next round starts—so Alice and Bob can chain 100 or
1,000 rounds and still recover the exact original letters every time. Eve can
reverse the public rule too. This example explains how to keep a letter
readable.

---

## What Is Proved vs. What Remains Open

One of the paper's core goals is keeping a bright line between what is actually
proved and what remains an open question.

### Proved in the paper

- **Single-use secrecy works without numbers or probability:** Both the
  two-creation mask (Form 0, no space or time at all) and parallelogram
  displacement (Form I, on the flat plane) give unconditional secrecy for a
  single public output.
- **The Collapse Theorem:** Tracking three triangle corners undoes any chain of
  slides, rotations, zooms, or flat slants with zero extra queries; on a line in
  the constructed plane, two known pairs and test queries narrow an
  order-preserving scramble below any chosen width.
- **Exact reversibility of the two-circle and three-circle ciphers (Forms III
  and IV):** The receiver can undo both ciphers cleanly with a compass and
  straightedge, and in Form IV changing the fresh public point always changes
  the first round's internal anchor.
- **What short chains reveal.** Three suitable known pairs identify all the
  anchors of one or two two-circle rounds or one three-circle block. One and two
  two-circle rounds also leak distances between points that share a dial
  position, and 3 rounds obey an exact 4-query fingerprint that falsifies
  membership in the 3-round family.
- **Exact noise limits and deep collapse in the two-circle cipher:** Proves the
  sharp worst-case error multiplier (about 2.41× per round), proves that
  stretching forces noise amplification in reverse, and proves that even when
  anchors stay safely away from the rim, a tailored deep chain can crush
  opposite plaintexts arbitrarily close together.
- **Arbitrary-depth reliability once discretized:** Under a fixed per-round
  noise limit, shuffling a finite set of official markers and actively snapping
  after every round guarantees exact message recovery at any depth.

### Open questions

- **How much work does breaking a reusable cipher actually require?** The paper
  leaves open whether any reusable geometric cipher—such as the two-circle
  cipher (Form III) or the three-circle nonce cipher (Form IV)—can be proved to
  force _every_ sound breaking method to spend many inspections (without
  cheating by padding encryption with pointless extra comparisons). A simpler
  task is settled: with a reused shift, exactly one question to the encryptor
  suffices to tell whether a repeated hidden point lay inside a public disk,
  when the disk center is excluded as a message. For the three-circle cipher, we
  also know some close public starting points reveal that the messages differed.
  What can Eve tell at other spacings?
- **Do _typical_ deep chains collapse?** The paper's deep-collapse proof crafts
  a special anchor sequence tailored to crush one pair of opposite plaintexts.
  Another sequence, obtained by moving the anchors closer to the centers,
  preserves some separation for every pair. Whether _typical_ sequences collapse
  (and whether the three-circle cipher behaves the same way) is still open.
- **Easy to scramble, hard to invert with compass and straightedge?** Could the
  inspections needed to scramble a message grow steadily with the number of
  rounds while the work needed to undo it explodes dramatically (the geometric
  analog of a cryptographic "one-way function")?
- **Curved (saddle-shaped) space:** Flat geometry assumes parallel lines never
  drift apart. What if you relax that rule to saddle-curved (_hyperbolic_)
  space, where nearby paths naturally fan apart rapidly—could that make
  geometric scrambling even simpler?

---

## Contents of This Folder

- [relational_foundations_of_cryptography.pdf](relational_foundations_of_cryptography.pdf)
  — Typeset PDF version of the full technical paper.
- [relational_foundations_of_cryptography.md](relational_foundations_of_cryptography.md)
  — Markdown source of the full technical paper (and generated
  [LaTeX source](relational_foundations_of_cryptography.tex)).
- [figures/](figures/) — Technical vector diagrams embedded in the paper.
- [images/](images/) — Plain-English visual diagrams illustrating the main ideas
  in this guide.
- [lean/](lean/) — Computer-checked Lean 4 proofs verifying the paper's claims
  (indexed in the [Lean proof plan](lean/PROOF_PLAN.md)), along with proofs
  showing they match standard mathematics in `mathlib` (Lean's standard math
  library).
