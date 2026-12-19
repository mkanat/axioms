# Computation

How can the Observer compute using the axioms of
[Space From Reason Alone](../space/space_from_reason_alone.md)?

- [Computation on a Line](computation_on_a_line.md) shows how to store words and
  run a program by creating points on a line.
- [How Little Do We Need to Compute?](minimal_computation.md) asks which axioms
  we still need when we give up the line and the letters.

## Computation on a Line

[Read the paper](computation_on_a_line.md) · [PDF](computation_on_a_line.pdf) ·
[TeX](computation_on_a_line.tex)

[Mathematical formalization](formalized.md) · [PDF](formalized.pdf) ·
[TeX](formalized.tex) · [Lean proofs](lean/README.md)

Can you store **BAD**, change it to **DAD**, and keep both words on a single
line? Start with two individual Entities. Each of the four letters takes at most
two new points to write and two Similarity questions to read.

![Writing a letter with two midpoint decisions.](figures/push.svg)

Undoing the placements recovers the previous word without erasing anything. Four
pages of instructions suffice to reverse any word. One finite book suffices for
every partial recursive computation without
[Change](../time/relational_foundations_of_observable_time.md#22-change-and-rule-governed-creation).

## How Little Do We Need to Compute?

[Read the paper](minimal_computation.md) · [PDF](minimal_computation.pdf) ·
[TeX](minimal_computation.tex)

How can the same Collection represent two, then one, then zero? The Observer
keeps the Collection and changes what it is compared to.

Starting with three individual Entities, the Observer can keep two counts using
Collections and Similarity questions. After each instruction, the Observer can
replace every reference.
[Section 4.3](minimal_computation.md#43-is-this-machine-turing-equivalent)
proves Turing equivalence.
[Section 6](minimal_computation.md#6-which-axioms-did-the-work) shows where each
axiom enters and what goes wrong if we drop any of the four comparison laws used
in this construction.

## Related papers

- [Computing with Three Individuals](../math/reading_and_writing_collections.md)
  shows how to store and read words in Collections while keeping the three
  original individuals as references.
- [A Computer on a Line](../computer/) asks how a new Observer can recover the
  program and resume the computation from the line itself.
