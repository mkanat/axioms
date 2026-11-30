# Relational Foundations of Time — A Plain-English Guide

Imagine a clock with a hand that swings away and comes back. You walk up just as the hand returns. Can you tell this return from the one before it, just by looking at what is there?

This directory contains the paper [**Relational Foundations of Time: Instants and Duration Without Numbers**](relational_foundations_of_time.md), which builds on the number-free geometry in [**Relational Foundations of Space**](../space/README.md) and includes computer-checked proofs in [lean/](lean/) (written in Lean 4, a program that verifies math proofs step by step).

---

## Summary

Physics and computer science usually start with a stopwatch or a whole-number step counter already ticking in the background. Starting from [space/](../space/README.md)—where **how different two creations are plays the role of distance**, with no numbers and no outside clock—this paper adds motion and automatic rules and asks how a timeless observer can build a readable clock and compare how long tasks take.

* **Moving a fixed set of objects can't tell every return apart.** You can build an eight-object clock whose swinging hand pushes a "witness" point strictly farther away on every swing—yet by the third and fourth returns, *every* distance comparison among those eight objects gives the exact same answer. In fact, the paper proves a general rule: for **any** clock made from a fixed handful of objects, two returns must eventually look identical. To keep telling later returns from earlier ones forever, **there can be no last creation**.
* **An automatic creation rule makes every return readable on arrival.** Keep the same swinging hand and add one rule set ahead of time: *each time the hand comes back to its starting stop, create a fresh mark* one equal step farther down a straight row. Walk up at any return and you can immediately tell which of any two completed returns came later—without counting and without having watched the hand swing.
* **Moving things around never creates new reference points.** Rearranging existing objects keeps the same stock of reference objects (a limited "conservation" of created points); only creating something new expands what a clock can distinguish.
* **Comparing how much work two tasks take needs no clock and no 2D plane.** Charge **one tick of work** each time an observer compares two distances (simply recognizing an object you already know costs zero ticks), and picture each tick as one equal step along a straight line of dots. Task A took less time than Task B *exactly when* Task A's final mark sits **between** the starting point and Task B's mark—no numbers or counting required.

---

## What Changes from Space

In [space/](../space/README.md), the observer can create things, tell them apart, and compare distances between pairs of things without numbers, building up a flat 2D plane step by step. To build clocks without smuggling in an outside stopwatch, this paper adds the remaining two rules from the [base axioms](../README.md):

* **Changing distances:** the observer can change how far apart two things are (which is how things move).
* **Automatic rules:** the observer can set a rule for itself ahead of time—when a distance changes in a particular way, the observer automatically creates something new or changes another distance.

Just as in [space/](../space/README.md), the observer inside this world never uses numbers or $(x, y)$ coordinates. Whenever a proof uses coordinates or cycle numbers to track where moving points land, those tools belong strictly to an **outside analyst** checking the math—never to the observer itself.

---

## Part 1: A Swinging Hand, a One-Way Witness, and Why Fixed Objects Hit a Wall

Can you build a clock just by moving existing objects around?

1. **The swinging hand and the one-way witness:** On the flat 2D plane from [space/](../space/README.md), start with three points at the corners of a triangle with equal sides, plus one fixed stop mark on one side. That mark sets two turning stops for a **clock hand** that swings back and forth along the base of the triangle. Now use an automatic rule to drive a point the paper calls the **witness** along a parallel line, paired with a **mirror-twin** kept at the exact same distance on the opposite side of the triangle's top corner:
   * On the outward swing, the hand pulls the witness forward.
   * On the way back, the hand pulls the mirror-twin the opposite way—and because the fixed corner stays halfway between the two, pulling the mirror-twin farther out one way automatically pushes the witness farther forward again!
   * A **follower** point can stay halfway between the corner and the witness throughout, staying synced without ever checking which way the hand is swinging.
   Altogether, **eight fixed things** make up this clock (3 triangle corners, 1 stop mark, 1 hand, the witness, its mirror-twin, and the halfway follower). The witness strictly advances on every swing and never turns back.

2. **The surprise at the third and fourth returns:** Walk up at the third return and ask every possible distance question among those eight objects: *Which pair is closer together? Are these two distances equal?* Now walk up at the fourth return and ask all the same questions again. Even though an outside analyst looking at coordinates can see the witness moved farther out, **every single answer comes back identical!** Because the observer has no saved numbers and no frozen ghost of where the witness used to sit, it can only compare distances among the eight objects sitting there right now—so it cannot tell return 3 from return 4.

3. **The general rule ("no last creation"):** This isn't just a flaw in one clever clock design. The paper proves that for **any** clock built from a fixed finite set of objects—even without assuming 2D flat geometry—there are only finitely many pairs to compare and only finitely many ways all the "shorter or equal?" answers can come out. Sooner or later, two different returns *must* produce the exact same answers, so any observer reading the clock as it stands gets the same reading at both. **If a clock is going to give a strictly later reading at every return forever, there can be no last time the observer creates something new.**

---

## Part 2: A Clock You Can Read When You Arrive

How do you fix that wall while still setting up the clock once and letting it run on its own?

Keep the exact same eight-object clock, and give the observer one more automatic rule at setup: **each time the hand comes back to its starting stop, create a fresh fixed mark** in a straight row beyond the previous last mark, one equal step farther out (matching the length of the triangle's side).

* **Triggered only by a real return:** Starting at the stop makes no mark. Sitting still at the stop makes no extra marks. Leaving the stop makes no mark. Only *coming back* to the stop triggers one new mark. The observer sets this rule once without ever supplying a cycle number, remembering a past position, or knowing how to count.
* **Reading the clock on arrival:** Walk up at any return and all the marks made so far are still there. To find the latest mark, compare the marks' distances from the starting corner and keep the farthest one. Every earlier return's mark is still sitting strictly closer to the start, so you can tell which of any two completed returns came later using *only* the objects present right now—without counting them and without having watched the hand swing.
* **Honest limits:** The paper notes two caveats. First, if other objects were already placed along that line ahead of time, the next spot on the row can already be occupied. Second, this clock cleanly marks *completed swings*; telling apart every intermediate instant *within* a single swing remains an open question.

**A "conservation" takeaway:** Simply moving existing objects around never increases how many reference objects exist—distances can stretch while the same handful of objects stays fixed. Only an act of creation (including one triggered by an automatic rule) adds a new reference point. *(As the paper emphasizes, this is strictly a fact about which objects exist, not a law of physical energy conservation.)*

---

## Part 3: Comparing How Much Work Two Tasks Take

The paper also asks a separate question: even if nobody runs a clock or keeps a record, how can we compare how much work two finite tasks take?

* **One tick per distance check:** Each time an observer checks whether one distance is smaller than another, or checks whether two distances are equal, that counts as **one tick of work**. Simply recognizing whether two already-created objects are the same or different takes zero distance checks.
* **Comparing durations by "betweenness":** Picture two tasks starting at the same spot on a straight chain of evenly spaced dots (a number-free 1D *ruler*), taking one equal step forward for every distance check they make. Because this uses only a 1D line of dots, it doesn't even need a flat 2D plane—just consistent difference comparisons from [space/](../space/README.md). *(With a flat 2D plane, repeatedly doubling segments using parallel lines also illustrates rapid doubling growth.)*
* **No counting required:** Task A took strictly less time than Task B *exactly when* Task A's final mark sits **between** the starting point and Task B's mark (and isn't the same mark). If they stop at the same mark, they did the same amount of work. This lets us compare the work of two tasks even if nobody actually drew the ruler while running them.

![Two tasks compared on a ruler](images/witness_ray_time.svg)

---

## Contents of This Folder & Computer-Checked Proofs (Lean)

* [relational_foundations_of_time.md](relational_foundations_of_time.md) — The full technical paper with formal definitions, proofs, and literature connections.
* [figures/](figures/) — Technical diagrams illustrating the clock, ruler, and duration comparison.
* [images/](images/) — Intuitive diagram illustrating two tasks compared on a ruler.
* [lean/](lean/) — Computer-checked Lean 4 proofs verifying every major claim of the paper (indexed in the [Lean proof guide](lean/PROOF_PLAN.md)):
  * **Swinging hand, witness, and followers:** [PersistentWitness.lean](lean/RelationalTime/Models/PersistentWitness.lean)
  * **Third-vs-fourth return counterexample:** [Observability.lean](lean/RelationalTime/Models/Observability.lean)
  * **General "no last creation" theorem (for every finite set):** [FiniteReadings.lean](lean/RelationalTime/Models/FiniteReadings.lean)
  * **Automatic return-marking rule and arrival reader:** [ReturnMarkers.lean](lean/RelationalTime/Models/ReturnMarkers.lean)
  * **Comparing inspection work on a shared ruler:** [Duration.lean](lean/RelationalTime/Models/Duration.lean)

To see how this idea of inspection work is used to build and test secret codes without numbers, see [**Relational Foundations of Cryptography**](../cryptography/README.md).
