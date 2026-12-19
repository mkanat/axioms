# Computation

How can the Observer compute using the axioms of
[Space From Reason Alone](../space/space_from_reason_alone.md)?

The [computational models](#computational-models) show how to build a machine.
The [computability papers](#computability) ask which questions a program can
answer and what information it needs.

## Computational models

### How Little Do We Need to Compute?

[Read the paper](minimal_computation.md) · [PDF](minimal_computation.pdf) ·
[TeX](minimal_computation.tex)

How can the same Collection represent two, then one, then zero? The Observer
keeps the Collection and changes what it is compared to.

Starting with three individual Entities, we represent two counts by Collections.
[Where is the memory?](minimal_computation.md#33-how-much-memory-do-the-three-arguments-contain)
We bound the depth the Collections require and show why another Observer cannot
recover a lost count from the unchanged universe.
[Section 4.3](minimal_computation.md#43-is-this-machine-turing-equivalent)
proves Turing equivalence.
[Section 6](minimal_computation.md#6-which-axioms-did-the-work) shows where each
axiom enters and what goes wrong if we drop any of the four comparison laws used
in this construction.

### Computation on a Line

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

In [A Computer on a Line](../computer/) the line also records the program and
the current words so a new Observer can resume the computation.

### Computing with Three Individuals

[Read the paper](reading_and_writing_collections.md) ·
[PDF](reading_and_writing_collections.pdf) ·
[TeX](reading_and_writing_collections.tex) ·
[Lean proofs](lean/README.md#computing-with-three-individuals)

Here the Observer can read a word with two kinds of letters. One Similarity
question identifies the first letter. To remove it, keep the Collection
representing the word and replace one of the two ends. We can also recognize a
numeral from its participant alone, safely handling either endpoint. A fixed
table can now carry out any partial recursive computation with just three
current individuals. The descriptions of the Collections can grow without a
fixed bound.

## Computability

Suppose the Observer can check a proposed answer in finitely many steps. When
can the Observer also find an answer? These papers start with the
[programs extracted from arithmetic proofs](../math/arithmetic_proofs.md).

### Finite Evidence and Computation

[Read the paper](finite_evidence_and_computation.md) ·
[PDF](finite_evidence_and_computation.pdf) ·
[TeX](finite_evidence_and_computation.tex) ·
[Lean proofs](lean/README.md#finite-evidence-and-computation)

Can one arithmetic program run all the others? We prove what a program can check
and why finding the answer can require more. Searching for finite evidence gives
exactly the single-valued numerical computations of one fixed table on three
current individuals. Even its program index can stay fixed. We trace both direct
and classical proof inscriptions through extraction to the final answer.

### How Far Must a Rule Look?

[Read the paper](how_far_must_a_rule_look.md) ·
[PDF](how_far_must_a_rule_look.pdf) · [TeX](how_far_must_a_rule_look.tex) ·
[Lean proofs](lean/README.md#how-far-must-a-rule-look)

We compute the shortest initial part of a binary input that settles a written
program's answer on all inputs. This lets us answer questions about every
predicate, even with alternating quantifiers, when number searches are bounded.
One unbounded number quantifier can change the answer.

### Which Programs Name a Number?

[Read the paper](which_programs_name_a_number.md) ·
[PDF](which_programs_name_a_number.pdf) ·
[TeX](which_programs_name_a_number.tex) ·
[Lean proofs](lean/README.md#which-programs-name-a-number)

One program turns every proposed rule for approximations into a valid name,
preserving every reply whenever the rule already works. Neither arithmetic
calculus can prove the stated validity claim for one rule that always returns
zero. We can still list all the names by searching for finite evidence.

### When Can the Observer Find the Evidence?

[Read the paper](searching_without_a_prepared_table.md) ·
[PDF](searching_without_a_prepared_table.pdf) ·
[TeX](searching_without_a_prepared_table.tex) ·
[Lean proofs](lean/README.md#when-can-the-observer-find-the-evidence)

Keep the original input. When can a program find the finite evidence that a
proof says exists? We give exact criteria for recognition and decision, connect
them to the fixed control table and apply them to every question about the
number of failures before a first success.
