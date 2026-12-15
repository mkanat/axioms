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
without erasing anything.

With four stack references and a fixed finite rule for the Observer to follow,
the construction can interpret every partial recursive program. The proof treats
a completed answer as a finite history and explains what happens when a program
never stops.
