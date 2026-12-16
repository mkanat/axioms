# Foundations of Mathematics

What can the Observer do with the individuals already here? What extra reasoning
do we use when we make a claim about every finite construction?

## Mathematics from Collections

[Read the paper](mathematics_from_creation.md) ·
[PDF](mathematics_from_creation.pdf) · [TeX](mathematics_from_creation.tex) ·
[Lean proofs](lean/README.md#mathematics-from-collections)

Start with B. Pair it with A. Pair the result with A again. These expressions
give zero, one and two, using only two existing individuals. With a third
individual a single Similarity question compares two numerals. We derive
arithmetic and then use it to interpret finite sets.

![Four numerals and the membership answers they encode.](figures/membership.svg)

## Why Does Induction Work?

[Read the paper](why_induction_works.md) · [PDF](why_induction_works.pdf) ·
[TeX](why_induction_works.tex) ·
[Lean proofs](lean/README.md#why-does-induction-work)

What forces a chain of predecessors to reach zero? One occurrence of an
individual in a finished Collection description limits every possible chain. We
derive induction, check proposed inputs and show how a proof can accompany each
pairing.

## What Can an Arithmetic Proof Do?

[Read the paper](arithmetic_proofs.md) · [PDF](arithmetic_proofs.pdf) ·
[TeX](arithmetic_proofs.tex) ·
[Lean proofs](lean/README.md#what-can-an-arithmetic-proof-do)

Two Collections can carry a claim and its proposed proof. Three individuals
suffice to read both. We check the proof, translate arithmetic proofs in both
directions and turn a proof of existence for every input into a program. One
proof gives us both halving and parity.

## Computing with Three Individuals

[Read the paper](reading_and_writing_collections.md) ·
[PDF](reading_and_writing_collections.pdf) ·
[TeX](reading_and_writing_collections.tex) ·
[Lean proofs](lean/README.md#computing-with-three-individuals)

Keep the writing and replace one of its two ends. This removes the first mark,
which one Similarity question identifies. A fixed table can now carry out any
partial recursive computation with just three current individuals. The
descriptions of the Collections can grow without a fixed bound.

## Which Finite Selections Can We Make?

[Read the paper](finite_membership.md) · [PDF](finite_membership.pdf) ·
[TeX](finite_membership.tex) ·
[Lean proofs](lean/README.md#which-finite-selections-can-we-make)

The halving proof gives a membership test. We construct finite selections,
relations, functions and the selection of all subselections. A program that
filters every input by a property is possible exactly when a program can decide
that property. Even a singleton makes the difference clear.

## How Far Must a Rule Look?

[Read the paper](how_far_must_a_rule_look.md) ·
[PDF](how_far_must_a_rule_look.pdf) · [TeX](how_far_must_a_rule_look.tex) ·
[Lean proofs](lean/README.md#how-far-must-a-rule-look)

We compute the shortest initial part of a binary input that settles a written
program's answer on all inputs. This lets us answer questions about every
predicate, even with alternating quantifiers, when number searches are bounded.
One unbounded number quantifier can change the answer.

## Analysis by Finite Requests

[Read the paper](analysis_by_finite_requests.md) ·
[PDF](analysis_by_finite_requests.pdf) · [TeX](analysis_by_finite_requests.tex)
· [Lean proofs](lean/README.md#analysis-by-finite-requests)

A finite rule gives the square root of two to any requested accuracy. We derive
arithmetic on such rules, determine when a limit or least upper bound can be
computed, and show what extra work it takes to find a term within a requested
distance of the top.

## What Changes at Infinity?

[Read the paper](what_changes_at_infinity.md) ·
[PDF](what_changes_at_infinity.pdf) · [TeX](what_changes_at_infinity.tex) ·
[Lean proofs](lean/README.md#what-changes-at-infinity)

Three individuals suffice for a yes-or-no task that always finishes and defeats
every fixed bound on the number of Similarity questions. We prove exactly which
functions of the first successful trial have bounded strategies. A second
example separates finite evidence of disagreement from proof of universal
agreement. We then compare finite constructions with the infinite families used
in conventional mathematics.

## The Requirements of a Mathematical Problem

[Read the paper](the_requirements_of_a_mathematical_problem.md) ·
[PDF](the_requirements_of_a_mathematical_problem.pdf) ·
[TeX](the_requirements_of_a_mathematical_problem.tex) ·
[Lean proofs](lean/README.md)

If we forget which of three individuals was selected, can we still meet the
goal? One final arrangement can satisfy any two of the requests. No arrangement
within the limits satisfies all three.

![A result for X1 or X2. X1 now favors A and the new individual H marks the midpoint between B and X2.](figures/two_cases.svg)

[How much do we have to remember?](the_requirements_of_a_mathematical_problem.md#4-how-much-can-we-forget)
For this family, if we can retain $k$ distinct states, change at most $d$ of the
specified answers and add at most $c$ individuals, the exact condition for $n$
possible requests is $n\leq k(d+c)$.

[What does GCD require?](the_requirements_of_a_mathematical_problem.md#6-what-does-gcd-require)
If the first number disappears before we learn whether the second number will be
6 or 10, eight states suffice for every positive first number. Seven cannot
work, however much computation we allow.

The paper begins with [Space From Reason Alone](../space/README.md). It
separates what the goal requires from the work of
[finding a result](../complexity/algorithm/the_cost_of_an_algorithm.md).

## Research note

[Can We Count Before We Have Space?](counting.md) compares two ways of telling
whether creation histories agree. We can pair the individuals left at the end,
or we can ask what a finite register could have learned along the way.
