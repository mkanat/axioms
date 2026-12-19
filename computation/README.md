# Computation

How can the Observer compute using the axioms of
[Space From Reason Alone](../space/space_from_reason_alone.md)?

- [Computation on a Line](computation_on_a_line.md) shows how to store words and
  run a program by creating points on a line.
- [Computing with Three Individuals](reading_and_writing_collections.md) stores
  words in Collections without creating new points.
- [How Little Do We Need to Compute?](minimal_computation.md) asks which axioms
  we still need when we give up the letters and all fixed references.

## Computation on a Line

[Read the paper](computation_on_a_line.md) · [PDF](computation_on_a_line.pdf) ·
[TeX](computation_on_a_line.tex)

[Mathematical formalization](formalized.md) · [PDF](formalized.pdf) ·
[TeX](formalized.tex) · [Lean proofs](lean/README.md#computation-on-a-line)

Can you store **BAD**, change it to **DAD**, and keep both words on a single
line? Start with two individual Entities. Each of the four letters takes at most
two new points to write and two Similarity questions to read.

![Writing a letter with two midpoint decisions.](figures/push.svg)

Undoing the placements recovers the previous word without erasing anything. Four
pages of instructions suffice to reverse any word. One finite book suffices for
every partial recursive computation without
[Change](../time/relational_foundations_of_observable_time.md#22-change-and-rule-governed-creation).

## Computing with Three Individuals

[Read the paper](reading_and_writing_collections.md) ·
[PDF](reading_and_writing_collections.pdf) ·
[TeX](reading_and_writing_collections.tex) ·
[Lean proofs](lean/README.md#computing-with-three-individuals)

A word now uses just two letters. One Similarity question identifies the first
letter. To remove it, keep the Collection representing the word and replace one
of the two ends. We can also recognize a numeral from its participant alone,
safely handling either endpoint. A fixed table can now carry out any partial
recursive computation with just three current individuals. The descriptions of
the Collections can grow without a fixed bound.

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

## A Computer on a Line

What if a new Observer has to resume the computation?
[A Computer on a Line](../computer/) shows how to recover the program and the
current words from the line itself.
