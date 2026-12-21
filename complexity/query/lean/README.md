# ReasonComplexity

Lean proofs for [The Cost of a Question](../the_cost_of_a_question.md). The
local dependencies are
[ReasonSpace](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/README.md),
[ReasonComputation](../../../computation/lean/README.md) and
[ReasonComputer](../../../computer/lean/README.md).

## Checking the proofs

From this directory with the pinned Lean toolchain, run

```sh
lake exe cache get
lake build
lake test
```

[ComplexityAudit](ComplexityAudit.lean) checks the signatures of the two lower
bounds, both upper bounds and the accounting induction. It checks transitive
axiom dependencies in `ReasonComplexity`, allowing propositional extensionality,
classical choice and quotient soundness.

To replay the individual modules in the kernel, run

```sh
for file in ReasonComplexity/*.lean; do
  lake env leanchecker -v "ReasonComplexity.$(basename "$file" .lean)" || exit 1
done
```

## From questions to bounds

- [Minimality](ReasonComplexity/Minimality.lean) checks the three pairs of
  comparison tables in §3 by finite decision. The scale factors 1, 2 and 4
  compare a length with another length, half of it or a quarter of it.
- [Accounting](ReasonComplexity/Accounting.lean) proves the exact tree bound for
  the space paper's `FiniteSearch.choose` on a full list without duplicates.
  `reduction_bound` sums allowed reads and creations over successive joins. It
  is a bound on a cost recurrence. The construction and its semantic proof come
  from [the space formalization](../../../space/formalized.md). `fresh_total`
  and `survey_growth` sum the survey counts, and `reader_run` applies the
  computer's pulse theorems to count the individuals and tape entries added.
- [Adversary](ReasonComplexity/Adversary.lean) establishes legality, reads the
  weak comparison from a representation, and proves `edge_invariance` for the
  three-way answers on widely separated points.
- [Bounds](ReasonComplexity/Bounds.lean) proves `adaptive` and `fixed_batch`.
  The set `s` is the set of candidates still allowed to win. For the initial
  family take all labels except the endpoint. `instances` supplies that family
  for every size and `board` uses the space converse to realize each drawing.
  The lower bounds allow arbitrary subjects and both elementary tests.
- [Upper](ReasonComplexity/Upper.lean) constructs a tournament and a fixed list
  with a reporting function. `Uses` and `Ordinary` restrict them to ordinary
  comparisons at the endpoint. `Best.nearest` specializes their distance
  guarantee to the ray used for the lower bounds.

The round scheduling, including §6, is proved in the paper. The Lean strategies
count questions along a path or in a single list.
