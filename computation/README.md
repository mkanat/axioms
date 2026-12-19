# Computation on a Line

[Read the paper](computation_on_a_line.md) · [PDF](computation_on_a_line.pdf) ·
[TeX](computation_on_a_line.tex)

[Mathematical formalization](formalized.md) · [PDF](formalized.pdf) ·
[TeX](formalized.tex) · [Lean proofs](lean/README.md)

Can you store the word **BAD**, change it to **DAD**, and keep both words on a
single line? Start with two Entities and the midpoint decisions from
[Space From Reason Alone](../space/space_from_reason_alone.md).

![Writing a letter with two midpoint decisions.](figures/push.svg)

Each letter takes at most two new individual Entities. Two ordinary Similarity
questions read the top letter. Undoing the placements recovers the previous word
without erasing anything. The proof establishes universal computation without
[Change](../time/relational_foundations_of_observable_time.md#22-change-and-rule-governed-creation).

Four pages of literal words suffice to reverse any word. We prove that one
finite book of such pages suffices for every partial recursive computation. The
[next paper](../computer/) shows how to recover the entire book and the current
words from the line.

## How Little Do We Need to Compute?

[Read the paper](minimal_computation.md) · [PDF](minimal_computation.pdf) ·
[TeX](minimal_computation.tex)

Can we discard the line and all four letters? Starting with three individual
Entities, the Observer forms Collections and asks Similarity questions. The same
Collection can represent two, one and zero as the Observer changes which other
Collections it is compared to.
[Section 4.3](minimal_computation.md#43-is-this-machine-turing-equivalent)
proves Turing equivalence in both directions.
