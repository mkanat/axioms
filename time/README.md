# Relational Foundations of Observable Time

[Read the paper](relational_foundations_of_observable_time.md) ·
[PDF](relational_foundations_of_observable_time.pdf) ·
[TeX](relational_foundations_of_observable_time.tex) ·
[Lean proofs](lean/PROOF_PLAN.md)

How can you tell whether a hand has gone away and come back if you missed the
swing? Have the Observer create a new point at the end of a line each time the
hand returns. The old endpoint is now halfway between its neighbor and the new
one. That one instruction keeps every step the same size.

![The hand moves between two stops. Each return adds a new point to the row.](figures/oscillator_stops.svg)

**Change** lets the same hand leave a stop and return. A rule makes the return
cause a creation. This gives us a clock with which to describe motion over time.

The paper builds the clock from
[Space From Reason Alone](../space/space_from_reason_alone.md). Two anchors and
one moving hand suffice at setup. An arriving reader can tell which of two
returns came earlier by comparing their marks, and which of two intervals lasted
longer by comparing the gaps.

[How far can a finite clock go?](relational_foundations_of_observable_time.md#32-finite-points-give-finite-observable-time)
With finitely many points there are only finitely many instants you can still
point to, and only finitely many ways to rank all the differences among those
points, however they move. The paper also shows what happens when a reader can
build ever more complicated Collections from the same three points. The
distinction matters whenever we ask what a clock can remember.
