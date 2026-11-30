# Relational Foundations of Observable Time — A Plain-English Guide

If you watch a clock hand swing away and come back, you see time pass. If you arrive just as it comes back, how could you tell this return from the one before it? Imagine that each time the hand returns, the clock leaves a new mark one step farther along a row. You can look at two marks, compare how far they are from the start, and tell which return came later. That is what this paper means by *observable time*.

This directory contains the paper [**Relational Foundations of Observable Time: How Can We Tell Which Event Came First?**](relational_foundations_of_observable_time.md), which builds on the number-free geometry in [**Relational Foundations of Space**](../space/README.md) and includes computer-checked proofs in [lean/](lean/) (written in Lean 4, a program that verifies math proofs step by step).

---

## Summary

Physics and computer science usually start with a stopwatch or a whole-number step counter already ticking in the background. Starting from [space/](../space/README.md)—where **how different two creations are plays the role of distance**, with no numbers and no outside clock—this paper adds motion and automatic rules and asks how any observer can tell which event came later or which interval lasted longer.

* **Moving a fixed set of objects can't tell every return apart.** You can build an eight-object clock whose swinging hand pushes a "witness" point strictly farther away on every swing—yet by the third and fourth returns, *every* distance comparison among those eight objects gives the exact same answer. In fact, the paper proves a general rule: for **any** clock made from a fixed handful of objects, two returns must eventually look identical. To keep telling later returns from earlier ones forever, **there can be no last creation**.
* **An automatic creation rule makes every return readable on arrival.** Keep the same swinging hand and add one rule set ahead of time: *each time the hand comes back to its starting stop, create a fresh mark* one equal step farther down a straight row. Walk up at any return and you can immediately tell which of any two completed returns came later—without counting and without having watched the hand swing.
* **Moving things around never creates new reference points.** Rearranging existing objects keeps the same stock of reference objects (a limited "conservation" of created points); only creating something new expands what a clock can distinguish.
* **The track also shows how much time passed.** Compare the gap between the marks at the start and end of each interval. The larger gap spans more returns.

---

## What Changes from Space

In [space/](../space/README.md), the observer can create things, tell them apart, and compare distances between pairs of things without numbers, building up a flat 2D plane step by step. To build clocks without smuggling in an outside stopwatch, this paper adds the remaining two rules from the [base axioms](../README.md):

* **Changing distances:** the observer can change how far apart two things are (which is how things move).
* **Automatic rules:** the observer can set a rule for itself ahead of time—when a distance changes in a particular way, the observer automatically creates something new or changes another distance.

Just as in [space/](../space/README.md), the observer inside this world never uses numbers or $(x, y)$ coordinates. Whenever a proof uses coordinates or cycle numbers to track where moving points land, those tools belong strictly to an **outside analyst** checking the math—never to the observer itself.

---

## Part 1: A Swinging Hand, a One-Way Witness, and Why Fixed Objects Hit a Wall

Can you build a clock just by moving existing objects around?

1. **The swinging hand and the one-way witness:** On the flat 2D plane from [space/](../space/README.md), start with three points at the corners of a triangle with equal sides, plus one fixed stop mark on one side. In this example the stop mark sits a third of the way along that side. Its distances from the ends set two turning stops for a **clock hand** that swings back and forth along the base of the triangle. Now use an automatic rule to drive a point the paper calls the **witness** along a parallel line, paired with a **mirror-twin** kept at the exact same distance on the opposite side of the triangle's top corner:
   * On the outward swing, the hand pulls the witness forward.
   * On the way back, the hand pulls the mirror-twin the opposite way—and because the fixed corner stays halfway between the two, pulling the mirror-twin farther out one way automatically pushes the witness farther forward again!
   * A **follower** point can stay halfway between the corner and the witness throughout, staying synced without ever checking which way the hand is swinging.
   Altogether, **eight fixed things** make up this clock (3 triangle corners, 1 stop mark, 1 hand, the witness, its mirror-twin, and the halfway follower). The witness strictly advances on every swing and never turns back.

   ![How the eight-object clock ratchet pushes the witness forward on both the outward swing and the return swing](images/clock_ratchet_explained.svg)

2. **The surprise at the third and fourth returns:** Walk up at the third return and ask every possible distance question among those eight objects: *Which pair is closer together? Are these two distances equal?* Now walk up at the fourth return and ask all the same questions again. Even though an outside analyst looking at coordinates can see the witness moved farther out, **every single answer comes back identical!** Because the observer has no saved numbers and no frozen ghost of where the witness used to sit, it can only compare distances among the eight objects sitting there right now—so it cannot tell return 3 from return 4.

3. **The general rule ("no last creation"):** This isn't just a flaw in one clever clock design. The paper proves that for **any** clock built from a fixed finite set of objects—even without assuming 2D flat geometry—there are only finitely many pairs to compare and only finitely many ways all the "shorter or equal?" answers can come out. Sooner or later, two different returns *must* produce the exact same answers, so any observer reading the clock as it stands gets the same reading at both. **If a clock is going to give a strictly later reading at every return forever, there can be no last time the observer creates something new.**

![Why a fixed handful of objects eventually hits an observability wall and why readable clocks require ongoing creation](images/finite_clock_wall.svg)

---

## Part 2: A Clock You Can Read When You Arrive

How do you fix that wall while still setting up the clock once and letting it run on its own?

Keep the exact same eight-object clock, and give the observer one more automatic rule at setup: **each time the hand comes back to its starting stop, create a fresh fixed mark** in a straight row beyond the previous last mark, one equal step farther out (matching the length of the triangle's side).

* **Triggered only by a real return:** Starting at the stop makes no mark. Sitting still at the stop makes no extra marks. Leaving the stop makes no mark. Only *coming back* to the stop triggers one new mark. The observer sets this rule once without ever supplying a cycle number, remembering a past position, or knowing how to count.
* **Reading the clock on arrival:** Walk up at any return and all the marks made so far are still there. If you recognize the starting corner and the original parts of the clock, set the other original parts aside. Compare the remaining marks with the starting corner and keep the farthest. Every earlier return's mark is still sitting strictly closer to the start, so you can tell which of any two completed returns came later using *only* the objects present right now—without counting them and without having watched the hand swing.
* **Honest limits:** The paper notes two caveats. First, if other objects were already placed along that line ahead of time, the next spot on the row can already be occupied. Second, this clock cleanly marks *completed swings*; telling apart every intermediate instant *within* a single swing remains an open question.

![An automatic rule creates one fresh fixed mark per return so an arriving observer can read the present directly from the farthest mark](images/return_track_clock.svg)

**A "conservation" takeaway:** Simply moving existing objects around never increases how many reference objects exist—distances can stretch while the same handful of objects stays fixed. Only an act of creation (including one triggered by an automatic rule) adds a new reference point. *(As the paper emphasizes, this is strictly a fact about which objects exist, not a law of physical energy conservation.)*

---

## Part 3: How Much Time Passed?

To compare two intervals, you need to know which marks go with their starts and ends. Say you see four return marks. The gap from the first mark to the third is the same as the gap from the second to the fourth. You can check that directly by comparing the two gaps. Each return added one equal step, and all four marks are still there. A pause at the far stop leaves the same gap when the hand returns, even if another clock ticked throughout the pause.

![Comparing elapsed time directly by comparing gaps between retained marks on the row, including overlapping intervals](images/elapsed_time_intervals.svg)

The clock also shows what someone arriving now can know. They can see an old mark that still exists. Whether the past event *itself* still exists is a different question. Someone who believes only the present is real and someone who believes past and future events are real can agree on exactly what the person at the clock sees.

---

## Contents of This Folder & Computer-Checked Proofs (Lean)

* [relational_foundations_of_observable_time.md](relational_foundations_of_observable_time.md) — The full technical paper with formal definitions, proofs, and literature connections.
* [figures/](figures/) — Technical vector figures embedded in the paper.
* [images/](images/) — Plain-English explanatory diagrams used in this guide.
* [lean/](lean/) — Computer-checked Lean 4 proofs verifying every major claim of the paper (indexed in the [Lean proof guide](lean/PROOF_PLAN.md)):
  * **Swinging hand, witness, and followers:** [PersistentWitness.lean](lean/RelationalTime/Models/PersistentWitness.lean)
  * **Third-vs-fourth return counterexample:** [Observability.lean](lean/RelationalTime/Models/Observability.lean)
  * **General "no last creation" theorem (for every finite set):** [FiniteReadings.lean](lean/RelationalTime/Models/FiniteReadings.lean)
  * **Automatic return-marking rule and arrival reader:** [ReturnMarkers.lean](lean/RelationalTime/Models/ReturnMarkers.lean)
  * **Elapsed time between returns:** [ReturnMarkers.lean](lean/RelationalTime/Models/ReturnMarkers.lean)

For the separate question of how much work a procedure takes, see [the cryptography paper, Section 4.1](../cryptography/relational_foundations_of_cryptography.md#41-geometric-schedules-and-oracle-query-cost).
