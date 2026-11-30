# Relational Foundations of Time — A Plain-English Guide

This directory contains the paper [**Relational Foundations of Time: Instants and Duration Without Numbers**](relational_foundations_of_time.md). It builds on the number-free spaces in [**Relational Foundations of Space**](../space/relational_foundations_of_space.md) (see its [plain-English guide](../space/README.md)) by adding the last two rules from the [base axioms](../README.md)—allowing differences to change (**Axiom 6: Variation**) and linking changes together (**Axiom 7: Coupled Variation**)—with computer-checked proofs in [../space/lean/](../space/lean/) and [../cryptography/lean/](../cryptography/lean/) written in Lean 4 (a proof-checking programming language).

Here is an intuitive, high-level walkthrough of how a timeless observer can build clocks, why a fixed set of objects runs into a surprising limit when telling instants apart, and how to compare durations without numbers.

---

## Summary

Physics and computer science usually start with a stopwatch or a whole-number step counter already ticking in the background. In [space/](../space/README.md), we saw how an observer with **no space, no time, and no numbers** can build flat geometry using only the first five static axioms—where **how different two creations are plays the role of distance**. This paper adds the two axioms of change (**Axiom 6** and **Axiom 7**) and asks how that timeless observer can build a clock and compare how long processes take.

* **Two axioms of change drive a "pendulum" and a one-way tracker.** Adding **Axiom 6 (Variation)**—changing the difference (distance) between two creations—and **Axiom 7 (Coupled Variation)**—setting rules for how changing one difference changes another—lets a clock hand in the flat plane swing back and forth between two stops while pushing a separate "witness" point farther and farther away on every swing, never doubling back, with other follower points staying synced to it automatically.
* **A fixed handful of objects can't tell every instant apart.** Even when an outside mathematician looking at $(x, y)$ coordinates can see that the witness moved farther out, the paper proves that two different swings of the clock can give the *exact same* answer to every possible "which pair is closer?" comparison among the clock's fixed objects. Any fixed set of objects has only finitely many possible comparison rankings, so you cannot tell arbitrarily many instants apart without creating new reference marks as you go.
* **Duration comes from marking each difference check on a growing line.** Instead of relying on a fixed clock, charge **one tick** every time an observer compares two differences (simply recognizing whether two objects are the same or different costs zero ticks), and record each tick as one equal step forward along a straight line—like adding tally marks one by one.
* **Comparing durations needs no numbers—just "betweenness."** To tell whether Process A took less time than Process B, you never count ticks: you just check whether Process A's final mark on the line lies **between** the starting point and Process B's mark.

---

## How the Two New Rules Work

In [space/](../space/README.md), Axioms 1–5 give an observer a static world: no background space or time, the ability to create things, the ability to recognize whether two creations are the same or different (Axiom 3), and the ability to compare how different any two pairs are without numbers (Axiom 4) while choosing consistent rankings for new creations (Axiom 5).

To get motion and clocks without smuggling in a hidden stopwatch, this paper adds the remaining two rules from the [base README](../README.md):

* **Axiom 6 (Variation):** The observer can change the difference between two creations (which, in space, means changing the distance between them).
* **Axiom 7 (Coupled Variation):** The observer can declare rules tying changes together—specifying how changing one difference forces another difference to change along with it.

Just as in [space/](../space/README.md), the observer inside this world never uses numbers or $(x, y)$ coordinates. Whenever a proof uses coordinates to track where moving points land, those coordinates belong strictly to an **outside analyst** checking the math—never to the observer itself.

---

## Part 1: A Pendulum, a One-Way Witness, and the Limit on Instants

Can you build a clock inside a timeless world?

1. **The pendulum (oscillator):** Working in the flat 2D plane built step by step with compass and straightedge (the *constructible Euclidean plane* from [space/](../space/README.md)), start with an equilateral triangle (3 fixed corner points) and pick 1 fixed marker point on one side to define two turning stops. Using Axioms 6 and 7, a moving **clock hand** (1 point) can slide back and forth between those two stops.
2. **The one-way witness and its follower:** On a line parallel to the hand's track, place a **witness point** $W$ (so called because its position bears witness to elapsed swings) together with a **mirror-twin** $G$ kept at the exact same distance on the opposite side of the triangle's top corner. On the hand's outward swing, tie the hand to $W$ so $W$ gets pulled forward (farther from the corner). On the hand's return swing, tie the hand to $G$ so $G$ gets pulled backward—and because the corner must stay halfway between $W$ and $G$, pulling $G$ farther out one way automatically pushes $W$ even farther out the other way! That simple ratchet forces $W$ to march strictly farther away on *every* half-swing without ever turning back. You can even add a **follower point** $F$ kept halfway between the corner and $W$, and it stays cleanly synced to $W$ without ever needing to check which way the hand is swinging.
3. **The catch — why fixed objects can't tell instants apart forever:** Count the objects in that whole clock: 3 triangle corners, 1 stop marker, 1 swinging hand, the witness $W$, its mirror-twin $G$, and the follower $F$—**eight fixed objects** in all. At any single instant, the observer has no saved numbers and no frozen ghost of where $W$ used to sit; it can *only* compare distances among those eight points sitting there right now (Axiom 4). The paper proves in Lean that once $W$ has moved far enough out, by the **third and fourth returns** of the hand, even though the outside analyst's coordinates show $W$ is farther away at return 4 than at return 3, *every single "which pair is closer?" comparison* among all eight points gives the **exact same answer**! Because a fixed handful of objects admits only finitely many possible rankings of pairwise distances (comparison tables), no fixed set of objects can distinguish arbitrarily many instants on its own—you have to create new reference marks as you go.

---

## Part 2: Time Without a Clock — Witness Ticks and Duration Comparison

Because a fixed set of clock objects eventually hits that wall, how does a timeless observer measure and compare how long a process takes—without numbers?

1. **Charge one "witness tick" per difference check:** Every time an observer asks whether pair $(a, b)$ is less different than pair $(c, d)$—or equally different—that counts as one **witness tick** (one unit of work). Simply recognizing whether two already-created objects are the same or different is basic identity, not a distance comparison, so it costs zero ticks.
2. **Grow a line of equal steps:** Record each tick by creating a **brand-new** point one equal step farther out along a half-line (like adding tally marks onto a growing number-free 1D *ruler*). Because every tick adds a fresh creation instead of reusing a fixed handful of objects, this ruler **never hits the fixed-set wall from Part 1**. Even better: because it is just a 1D line of evenly spaced points, it doesn't even need a flat 2D plane—just a basic **comparative dissimilarity space** (self-consistent difference comparisons alone, from [space/](../space/README.md))! *(If you do have a flat **Euclidean plane**, you can also illustrate rapid exponential growth—doubling over and over—by repeatedly doubling segments using parallel lines.)*
3. **Compare durations by "betweenness":** Put the marks for two finite processes onto a shared growing ruler. Process A took strictly less relational time than Process B *exactly when* Process A's final mark lies **between** the starting point and Process B's mark (defined purely from comparing differences, as in [space/](../space/README.md)) and isn't the same mark. No counting or numbers required!

![Measuring time along a witness ray without counting numbers](images/witness_ray_time.svg)

---

## What This Paper Proves

* **One-way clocks work without a background stopwatch:** In the flat constructible plane from [space/](../space/README.md), Axioms 6 and 7 support a swinging hand coupled to a strictly advancing witness point $W$ and synced follower points ($G$ and $F$) whose rankings stay completely consistent at every step.
* **Fixed clocks hit a hard observability limit:** Even when $W$ keeps advancing in an outside analyst's coordinate view, two distinct returns of the hand (the third and fourth) can be 100% indistinguishable under every pairwise difference comparison among the eight fixed clock objects—because any fixed finite set has only finitely many comparison rankings.
* **Number-free duration comparison works even without 2D geometry:** Charging one witness tick per difference check and mapping finite runs onto a growing 1D line of equal steps gives an exact betweenness-based way to compare durations (written $\prec_{\text{time}}$ in the paper)—requiring no numbers, no background clock, and only a basic comparative dissimilarity space.

To see how this relational duration measure is used to define bounded-work secrecy and analyze number-free ciphers, see [**Relational Foundations of Cryptography**](../cryptography/README.md).

---

## Contents of This Folder

* [relational_foundations_of_time.md](relational_foundations_of_time.md) — The full technical paper with formal definitions, constructions, observability limits, and Lean links.
* [figures/](figures/) — Technical vector figures referenced in the paper.
* [images/](images/) — Intuitive diagram illustrating witness-ray duration comparison in this guide.
