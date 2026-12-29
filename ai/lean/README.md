# Lean proofs for Inference from Similarity

Run these commands from this directory with Lean 4.37.1.

```sh
lake exe cache get
lake build
lake test
```

The first command downloads the Mathlib cache. The four-Entity enumerations run
in Lean's kernel and can take a few minutes on the first build. The test checks
dependencies of the proofs and definitions, allowing only `propext`,
`Classical.choice` and `Quot.sound`.

## Model

The proofs start with the Euclidean representation used in
[Inference from Similarity](../inference.md). A pair Collection is the midpoint
of its two marks. We allow any finite dimension.
[Realization](Inference/Realization.lean) constructs distinct Euclidean points
for every weak ranking of the individual differences. Their squared distances
equal a common constant plus twice the supplied ranks. This is why a
counterexample made by changing ranks works for individual questions. Collection
questions require the geometry of the marks as well.

## Guide to the proofs

| Claim in the paper                           | Lean file and main results                                                                                                                                                                                                                                                                                                            |
| -------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Equality, favor and completeness on triples  | [Three](Inference/Three.lean) proves `sound` and `complete`, counts the 13 patterns, and rules out two ties and circular preferences.                                                                                                                                                                                                 |
| Four Entities                                | [Four](Inference/Four.lean) enumerates 4,683 weak orders and projects them to 3,147 sheets. It checks the conditional counts and the disjoint-pair example.                                                                                                                                                                           |
| Four-Entity decision tables                  | [FourBest](Inference/FourBest.lean) gives five-answer descriptions. [FourStrategy](Inference/FourStrategy.lean) checks the budgets from scratch, with prior answers and after either proposed next question.                                                                                                                          |
| Forcing a particular answer                  | [Chains](Inference/Chains.lean) proves `shortest_chain` for every budget. Leave the target out of the menu and orient it from the smaller rank to the larger. A tie works in either direction.                                                                                                                                        |
| Minimum and maximum description sizes        | [Descriptions](Inference/Descriptions.lean) proves `question_count`, `best_case` and `full_law`. [Sharp](Inference/Sharp.lean) constructs a ranking attaining the upper bound for every n ≥ 4.                                                                                                                                        |
| Adaptive strategies                          | [Strategy](Inference/Strategy.lean) gives the minimax recurrence and a lower bound of m² ⌊log₃ m⌋ for m = ⌊n/3⌋. [Sorting](Inference/Sorting.lean) constructs the decision tree for the merge-sort upper bound, including ties.                                                                                                       |
| Gain from one answer                         | [Gain](Inference/Gain.lean) proves `crosses`, `list_gain` and `gain`. The new comparisons cross a partition of each judge's list.                                                                                                                                                                                                     |
| Increasing inference                         | [Growth](Inference/Growth.lean) proves the formulas for the proportions, the strict factor-of-two bound and convergence to zero.                                                                                                                                                                                                      |
| Midpoints, preferences and reverse Agreement | [Collections](Inference/Collections.lean) proves the rules in real inner product spaces, the four-point construction and the general construction with simple pairs.                                                                                                                                                                  |
| Description bounds with Collections          | [Heights](Inference/Heights.lean) proves the n − 2 lower bound by adding a coordinate. [PairMenu](Inference/PairMenu.lean) uses simple pairs to determine the full Ordering using at most $\binom n2-1$ answers. [Simplex](Inference/Simplex.lean) proves this many are necessary for a regular simplex, even with arbitrary nesting. |
| Achievable inference with Collections        | [Examples](Inference/Examples.lean) proves `line_answers` for k nested ties on k + 2 Entities and `nine` for two simple answers on four Entities.                                                                                                                                                                                     |
| Consequences                                 | [Consequences](Inference/Consequences.lean) proves the four rules of Part IV: `unforced_entity`, `unforced_collection`, `forced_equality` and `partial_knowledge`. The Collection rules allow arbitrary nesting. `two_answers_remain` shows that exactly two answers can occur.                                                       |

The finite checks prove the outputs of the specified Lean enumerations. The
decision code uses one bit per candidate. For an upper bound it keeps every weak
order and checks every branch of a strategy. For a lower bound it uses a subset
of distinct sheets where each question is either constant or binary. The code
checks the finite instances directly. There is no separate refinement proof
relating the bit operations to the abstract decision trees in `Strategy`.

## Limits of the formalization

The general n − 1 **lower** bound for simple Collections is left open in the
[research notes](../inference/notes/collections.md#what-changes-if-collections-cannot-be-nested).
The construction proves sufficiency. The n − 2 lower bound applies to both
simple and nested Collections.

The proofs do not establish the upper bound on the number of affected triples
when more than k + 2 Entities are available, the optimality of the one- and
two-answer simple constructions, or the full lower bound on F(k). The Space
representation theorem itself is outside this project.
