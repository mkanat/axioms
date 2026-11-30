# Relational Foundations of Cryptography — A Plain-English Guide

Suppose you can recognize two objects, and you want to show one of them in public while keeping your real message secret. How does secrecy even get off the ground when you have no numbers, no computer bits, and no probability?

This directory contains the paper [**Relational Foundations of Cryptography: Deriving Secrecy Without Numbers**](relational_foundations_of_cryptography.md), which builds on the number-free geometry in [**Relational Foundations of Space**](../space/README.md) and the motion and automatic-rule foundations in [**Relational Foundations of Observable Time**](../time/README.md), with computer-checked proofs in [lean/](lean/) (written in Lean 4, a program that checks math proofs step by step, indexed in the [Lean proof plan](lean/PROOF_PLAN.md)).

---

## Summary

Modern cryptography usually starts with whole numbers, computer bits (`0` and `1`), probability, and step-counting machines already built in. Starting only from the [base rules](../README.md)—an observer who can create things, tell them apart, compare differences, move things, and tie changes together with automatic rules—this paper asks what else two observers need to keep messages secret:

* **A single public output can leave both messages possible.** With just two recognizable objects and one private coin-free choice (*keep* or *swap*), an outsider who sees the object shown can explain it either way—no space, time, numbers, or probability required.
* **Simple geometric scrambling collapses.** Chain together 100 rounds of sliding, rotating, zooming, or flat slanting, and knowing where just three corners of a triangle landed lets an outsider undo the entire chain at once. On a straight line, order-preserving scrambling falls to a simple "higher or lower?" midpoint search.
* **Reversible scrambling on circles escapes those shortcuts.** Using only a compass and unmarked straightedge, the sender can scramble a pair of points around two circles (or three circles with a fresh public starting point), and the receiver can reverse every round exactly. How much work it takes an outsider to break a reusable cipher remains open.
* **Noise explains why cryptography goes digital.** Deep continuous geometric chains can squeeze completely opposite messages arbitrarily close together so tiny wobble ruins decryption. Designating a finite ring of official spots—each surrounded by its own "catch basin"—and snapping drifted points back after every round guarantees exact recovery at any depth.

---

## The Big Question

Almost all modern cryptography starts with a big toolkit already on the table: whole numbers, computer bits (`0` and `1`), probability, clock arithmetic, and computers that count steps.

This paper asks: **what if you throw all of that away?**

Starting only from the [base rules](../README.md)—an observer with no space, no time, no energy, and no numbers, who can only create things, tell them apart, compare differences, change differences, and tie changes together with automatic rules—can you still build real cryptography?

### A quick note on "without numbers" and messages

* **The observer never uses numbers.** Inside the world being constructed, the observer never counts, measures lengths in centimeters, or writes down coordinate grids. Whenever the paper uses algebra or calculus in its proofs, it explicitly treats them as an **outside analyst's ruler** for checking what the number-free observer built.
* **What is a "message" without an alphabet?** Because there are no letters or numbers here, a "message" (called a **plaintext** in cryptography) is simply a chosen creation—or later, a chosen point on a flat plane or circle. The scrambled public result is called the **ciphertext**. Keeping a message secret means hiding *which* creation or position was chosen, as well as how different messages relate to one another (such as whether two messages are equal, or which two are closer together).
* **How the earlier foundations fit in.** [Space](../space/README.md) supplies a flat 2D plane built purely from difference comparisons and compass-and-straightedge crossings. [Observable time](../time/README.md) adds changing distances and automatic rules—letting an observer specify ahead of time how one change triggers another action.

---

## Act 1: The Smallest Possible Secret (No Space, No Time)

Before building geometry or clocks, the paper asks: **do the basic observer rules by themselves guarantee that secrets exist?**

**No.** Imagine a world where every observer sees every creation and every rule. All the basic rules are satisfied, yet nothing can be hidden—anyone who sees the rule can simply run it backward.

So the paper names the first extra assumption needed for secrecy:

> **Extra assumption 1 (privately shared rules):** The sender and receiver privately agree on which scrambling rule they will use from a public menu of rules. An outsider knows the menu and the public setup, but not which rule was chosen. Before seeing an output, the outsider treats every message paired with every menu rule as possible.

### Form 0: The Two-Creation Mask

The message is one of two recognizable public objects, **A** or **B**. The private choice tells the sender what to show: **Keep** means show the message itself; **Swap** means show the other object. The sender only needs to recognize the two objects to carry this out (an automatic device presenting repeated messages would also need a trigger for each send, even when sending the same message twice).

| Message (plaintext) | Shared secret rule | Object shown (ciphertext) |
| :--- | :--- | :--- |
| Object A | Keep same | Object A |
| Object A | Swap | Object B |
| Object B | Keep same | Object B |
| Object B | Swap | Object A |

* **Exact reversal for the insider:** The receiver follows the exact same instruction—keeping twice or swapping twice always restores the original message.
* **Unconditionally secret (for one use):** Suppose an eavesdropper sees public output **A**. Could the message have been **A** (under "keep same")? Yes. Could it have been **B** (under "swap")? Also yes. Even with unlimited effort, the output rules out *neither* message. This is a number-free, probability-free version of a **one-time pad** (a secret scrambling rule used once and discarded).
* **The catch (reusing one secret rule):** Reuse the *same* rule on two messages, and the eavesdropper immediately learns whether the two messages were equal or different—same public output means same message; different public outputs mean different messages—without needing a single distance comparison.

![How the two-creation mask keeps one message completely hidden while reusing the rule leaks equality](images/two_creation_mask.svg)

### Sharing geometric positions without coordinates

When the paper moves to geometric ciphers on the flat 2D plane, everyone shares a public three-corner reference triangle (and may also build helpful public landmarks like midpoints in advance, which gives a head start without enlarging the reachable plane). Just as GPS locates a point from its distances to three known stations, any point in the plane is pinned down by its distances from the three triangle corners—provided the sender supplies enough context for the recipient to reconstruct it without leaking private intermediate steps. [Public setup and position sharing in the paper](relational_foundations_of_cryptography.md#3-minimal-non-geometric-secrecy-epistemic-partitioning-and-form-0)

---

## Act 2: Bounded Work, "What Is Still Possible," and the Collapse Theorem

### Counting work and measuring secrecy without probability

To go beyond single-use masks and study reusable ciphers, the paper names its second extra assumption:

> **Extra assumption 2 (counting the work):** Whoever runs a chain of scrambling rounds follows the chosen steps in order. Count **one inspection** each time the procedure asks whether two distances are equal or whether one is smaller than the other. If it asks a helper procedure for an answer, count the inspections that helper performs too. Someone who finds a clever shortcut only pays for the inspections the shortcut actually uses.

Recognizing an object you have already seen costs **zero inspections**. Checking whether a point lies on a circle costs **one** (comparing its distance from the center with the radius). Those counts make sense on their own even if nobody runs a clock; to display them visually, you could optionally move the [time paper's](../time/README.md) clock hand through one full return per inspection so each inspection leaves one mark along a straight row.

![An optional clock display for comparing how many difference inspections two runs perform](images/inspection_ruler.svg)

Cryptographers test ciphers against increasingly powerful outsiders: a passive eavesdropper who only sees ciphertexts, an outsider who also has a few old plaintext–ciphertext examples, or an interactive outsider who can feed chosen test inputs into the encryption or decryption machine (**forward queries** and **inverse queries**).

Because there is no probability or dice-rolling in this world, secrecy is judged purely by **what is still possible** (called *possibilistic secrecy* in the paper). An outsider can only be sure of a yes-or-no answer if *every* remaining message-and-rule explanation that fits what they saw agrees on that answer. Two levels of secrecy matter:

* **Unconditional secrecy:** Even with unlimited work, both "yes" and "no" explanations still fit the public output—just like seeing one output of the two-creation mask.
* **Bounded-work secrecy:** There *is* a way to figure out the answer in finitely many inspections, and we ask whether a given inspection budget is too small for *any* sound method to guarantee the right answer. *(The paper also distinguishes genuine hardness from fake slowdowns: simply padding an encryption call with pointless extra comparisons doesn't count as a real lower bound, whereas leaking an answer through an early public clue can settle a question before a slow call even finishes.)* [Inspection cost and pending calls in the paper](relational_foundations_of_cryptography.md#41-geometric-schedules-and-oracle-query-cost)

### Why simple geometric chains collapse

Suppose you want to hide which of two messages was closer to a public landmark, whether two distances were equal, or whether one message sat straight between two others (judged across the whole constructed plane, since looking only at a few displayed dots can mislead you).

Naturally, you might try stacking 100 rounds of simple geometric moves—slides, rotations, zooms, or flat slants. The paper's **Collapse Theorem** proves why naive chaining falls apart completely:

* **Slides, rotations, uniform zooms, and flat slants or stretches:** Knowing where just **three corners of a triangle** ended up lets an outsider reconstruct the input for *any* output directly—no matter whether the chain had 3 rounds or 10,000! For distance-preserving moves or uniform zooms, just two known pairs suffice if you know whether the move flips the sheet over. Neither shortcut needs any extra test queries.
* **Order-preserving scrambling along a line:** If a chain along a line keeps points in order (or cleanly reverses their order), two known pairs tell you which direction it runs. With test queries, an outsider can jump outward to trap the hidden input in a bracket and then test its **midpoint** over and over—a geometric "higher or lower?" search that cuts the remaining interval in half every step, narrowing it below any chosen target width. [Collapse theorem in the paper](relational_foundations_of_cryptography.md#44-the-collapse-theorem)

![Why simple geometric chains collapse: 3 triangle corners undo flat moves, and midpoint halving corners points on a line](images/collapse_shortcuts.svg)

To escape both shortcuts, a geometric cipher has to **fold space** or **wrap around circles**.

---

## Act 3: Four Geometric Constructions (Forms I–IV)

Using only compass-and-straightedge moves on the shared flat plane, the paper builds four progressively richer ways to scramble points.

### Form I: Parallelogram Displacement (Geometric One-Time Pad)
* **How it works:** Pick a secret shift point (relative to a public starting corner). To encrypt a plaintext point, slide it by that exact same shift by completing a parallelogram. To decrypt, slide back.
* **What it achieves:** **Proved unconditionally secret on a single use**—any point on the entire plane could have produced the observed ciphertext under some secret shift.
* **Its limit:** Reuse the same shift on two messages, and the exact distance and direction between them stay completely exposed.

### Form II: Iterated Bisector Folding (One-Way Ambiguity)
* **How it works:** Pick a secret dividing mirror line and fold the plane in half—points on one side stay put, while points on the other side reflect across the crease.
* **What it achieves:** Instantly destroys straight-line betweenness and ordering. Folding repeatedly across different lines splits every output into a branching tree of many possible original inputs.
* **Its limit:** Because two points land on the exact same spot, folding **loses information**. Even the authorized receiver who knows the mirror line cannot tell which side of the crease the original point came from. It is an information-losing folding step rather than a reversible cipher (and not a digital fingerprint/"hash" function either, since anyone who knows the crease can trivially unfold backward to find *a* matching input).

![Sliding versus folding space: Form I and Form II](images/forms_1_and_2.svg)

### Form III: The Dual-Circle Chord-Swing Cipher (Reversible Geometric Cipher)
This is the centerpiece of the paper: a purely compass-and-straightedge cipher that bends, folds, wraps around circles, and **still decrypts cleanly** for the insider.

![How one round of the Dual-Circle Chord-Swing Cipher works](images/form3_chord_swing.svg)

* **The setup:** A message is a pair of points sitting on two matching public circles—like two dials on a combination lock. The secret chain is a sequence of **off-center anchor points**, sitting strictly inside the two circles.
* **One round:** Hold the first dial point still on Circle 1. Open your compass to the straight-line distance (the **chord**) from that dial point to the secret anchor inside Circle 1. Carry that compass width over to Circle 2, put the compass needle on the second dial point, and mark where that width crosses Circle 2 in the forward direction—then swing **a second time** (a *double swing*, which can sweep nearly all the way around Circle 2 without ever hitting a wall).
* **Alternate:** In the next round, hold the new position on Circle 2 still, measure its chord to a secret anchor inside Circle 2, and double-swing the point on Circle 1!
* **Why the receiver can undo every swing:** Two mirror-image points on Circle 1 can produce the same compass width—so you couldn't invert Circle 1 from the swing alone. Because Circle 1's point stayed fixed during the round, the receiver still has it, measures the exact same chord, and swings Circle 2 **backward** twice.
* **What one round costs:** The paper writes out **28 geometric instructions** for the two swings together. Once the candidate spots for a swing are ready, one distance comparison picks the forward crossing (giving **two selection inspections** per round); preparing the spots can require additional comparisons, so the full inspection count per round remains open. [Form III in the paper](relational_foundations_of_cryptography.md#53-form-iii-the-dual-circle-chord-swing-cipher-minimal-reversible-geometric-cipher)
* **Why it escapes simple collapse:** Because the anchors sit off-center, each swing bends and wraps around the circles rather than sliding them linearly. The paper proves that chains of up to 4 rounds with off-center anchors can never collapse into a flat straight-line warp.
* **Why 1, 2, and 3 rounds aren't enough:**
  * *1 or 2 rounds:* Two messages that share the same first dial position keep the exact same distance between their second dial positions.
  * *3 rounds:* Even though 3 rounds fix that leak, the paper proves an exact **4-query fingerprint**—using up to 3 forward test queries and 1 decryption query—based on a simple fact about circles: rotating by A then B gives the exact same result as rotating by B then A. *Every* 3-round chord-swing cipher must obey that geometric identity, so any black box that violates it can be ruled out as a 3-round chord-swing cipher with just four queries. *(This mirrors a famous 3-round weakness in classical digital ciphers built from alternating rounds.)*

### Form IV: Difference-Controlled Modulation (Three Circles + Fresh Public Starting Point)
Bare Form III always produces the exact same ciphertext if you encrypt the exact same message twice. Trying to fix that by just adding a fresh public shift *at the end* fails, because an outsider can simply undo that public shift.

![Steering the secret anchor with a public nonce in Form IV](images/form4_modulation.svg)

* **How it works:** Add a **third circle** holding a fresh, non-repeating public point (called a **nonce**—a value used once). Before Round 1 swings Dial 2 using Dial 1, copy the public point's position onto Circle 1 and replace the secret anchor with the **midpoint** between the fixed secret anchor and that copied public point. Because the midpoint between an inside point and a rim point always stays strictly inside the circle and off-center, every swing remains valid and fully reversible.
* **Why an outsider can't trivially peel it off:** Instead of tacking the public point on at the end, it is averaged with a **secret** anchor *before* the curved chord-swing runs—and subsequent rounds mix all three circles together. Distinct public points always produce distinct Round 1 internal anchors, yet the authorized receiver can still unwind every round cleanly with compass and straightedge. *(Whether this three-circle mode actually hides whether two messages encrypted under different public points were equal remains an open proof problem.)*

### Summary of the Five Forms

| Construction | Setting | Reversible? | Reusable? | Key Takeaway |
| :--- | :--- | :--- | :--- | :--- |
| **Form 0** (Two-Creation Mask) | No space (2 objects) | Yes | No | Minimal unconditional single-use secrecy; no space or time needed |
| **Form I** (Parallelogram Displacement) | Flat plane | Yes | No | Geometric one-time pad; reuse leaks exact distances & directions |
| **Form II** (Bisector Folding) | Flat plane | No (2-to-1) | — | Breaks ordering & betweenness, but loses information |
| **Form III** (Dual-Circle Chord-Swing) | 2 circles | Yes | Yes (core) | Reversible compass-and-straightedge rounds (28 instructions; total inspection cost open) |
| **Form IV** (Difference-Controlled Modulation) | 3 circles | Yes | Yes (nonce mode) | Mixes a fresh public point directly into the secret round anchors |

---

## Act 4: Noise, Stretching, and Why Cryptography Goes Digital

So far, the receiver is assumed to work with perfect geometric precision. What happens in a slightly noisy world, where points can wobble a tiny bit?

Here the paper uncovers a deep geometric tension—and shows how **digital cryptography** naturally arises to solve it:

1. **Capped at fixed depth—but growing fast with each round:** For a two-circle cipher (Form III) of a fixed number of rounds, the paper proves an **exact, sharp worst-case error multiplier**: tiny input differences can grow by at most **3×** in 1 round, **7×** in 2 rounds, **17×** in 3 rounds, **41×** in 4 rounds, and so on (growing by roughly **2.41× per round**). Remarkably, this cap holds uniformly *no matter how close the anchors get to the rim of the circle*, and extends cleanly when the anchors themselves wobble slightly.
2. **Stretching forward means blowing up noise backward:** Every chord-swing round slides circles like kneading dough without changing its total size—wherever encryption *stretches* tiny regions in one direction, it must *squeeze* them by the exact opposite factor in the perpendicular direction. When you decrypt, that squeezed direction **stretches back out**, magnifying tiny ciphertext wobble!
3. **Deep chains can crush opposite messages together:** At a small fixed number of rounds, point 1 keeps small errors capped. But what if you stack *many* rounds? Even if you force every anchor to stay safely inside a small disk near each circle's center, the paper proves that there exists a single infinite sequence of anchors that drives two completely opposite plaintexts **arbitrarily close together**. Over enough rounds, an arbitrarily tiny wobble in the ciphertext can decrypt to the opposite side of the circle!
4. **The cure — digital snapping:** How do you survive noise at *any* depth? Using the exact same basic rules, you can designate a finite ring of official marker points around a circle, surround each marker with its own non-overlapping "catch basin" (decoding arc) wider than the per-round noise, ensure each round cleanly shuffles the official markers onto one another, and **actively snap** every slightly drifted point back to its basin's official marker after every round. Because errors are wiped out before the next round starts, exact recovery is guaranteed at **any depth**—showing how noise-immune digital symbols emerge naturally inside a purely relational world.

![Continuous area-preserving noise amplification versus discrete active snapping](images/noise_and_snapping.svg)

---

## What Is Proved vs. What Remains Open

One of the paper's core goals is keeping a bright line between what is actually proved and what remains an open question.

### Proved in the paper

* **Single-use secrecy works without numbers or probability:** Both the two-creation mask (Form 0, no space or time at all) and parallelogram displacement (Form I, on the flat plane) give unconditional secrecy for a single public output.
* **The Collapse Theorem:** Tracking three triangle corners undoes any chain of slides, rotations, zooms, or flat slants with zero extra queries; on a line in the constructed plane, two known pairs and test queries narrow an order-preserving scramble below any chosen width.
* **Exact reversibility of the two-circle and three-circle ciphers (Forms III and IV):** The receiver can undo both ciphers cleanly with a compass and straightedge, and in Form IV changing the fresh public point always changes the first round's internal anchor.
* **Short-chain weaknesses in the two-circle cipher:** 1 and 2 rounds leak distances between points that share a dial position, and 3 rounds obey an exact 4-query fingerprint that falsifies membership in the 3-round family.
* **Exact noise limits and deep collapse in the two-circle cipher:** Proves the sharp worst-case error multiplier (about 2.41× per round), proves that stretching forces noise amplification in reverse, and proves that even when anchors stay safely away from the rim, a tailored deep chain can crush opposite plaintexts arbitrarily close together.
* **Arbitrary-depth reliability once discretized:** Under a fixed per-round noise limit, shuffling a finite set of official markers and actively snapping after every round guarantees exact message recovery at any depth.

### Open questions

* **How much work does breaking a reusable cipher actually require?** The paper leaves open whether any reusable geometric cipher—such as the two-circle cipher (Form III) or the three-circle nonce cipher (Form IV)—can be proved to force *every* sound breaking method to spend many inspections (without cheating by padding encryption with pointless extra comparisons). For Form IV, proving cross-message unlinkability across distinct public nonces also remains open.
* **Do *typical* deep chains collapse?** The paper's deep-collapse proof crafts a special anchor sequence tailored to crush one pair of opposite plaintexts. Whether *typical* anchor sequences also collapse (and whether the three-circle cipher behaves the same way) is still open.
* **Easy to scramble, hard to invert with compass and straightedge?** Could the inspections needed to scramble a message grow steadily with the number of rounds while the work needed to undo it explodes dramatically (the geometric analog of a cryptographic "one-way function")?
* **Curved (saddle-shaped) space:** Flat geometry assumes parallel lines never drift apart. What if you relax that rule to saddle-curved (*hyperbolic*) space, where nearby paths naturally fan apart rapidly—could that make geometric scrambling even simpler?

---

## Contents of This Folder

* [relational_foundations_of_cryptography.md](relational_foundations_of_cryptography.md) — The full technical paper with formal definitions, theorems, and proofs.
* [figures/](figures/) — Technical vector diagrams embedded in the paper.
* [images/](images/) — Plain-English visual diagrams illustrating the main ideas in this guide.
* [lean/](lean/) — Computer-checked Lean 4 proofs verifying the paper's claims (indexed in the [Lean proof plan](lean/PROOF_PLAN.md)), along with proofs showing they match standard mathematics in `mathlib` (Lean's standard math library).
