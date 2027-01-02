# Lean proofs for Inference from Similarity and Reverse Inference

Initialize the pinned ReasonSpace submodule from the repository root.

```sh
git submodule update --init space/lean/ReasonSpace
```

Run these commands from `ai/lean/` with Lean 4.37.1.

```sh
lake exe cache get
lake build
lake test
```

The first command downloads the Mathlib cache. Lake compiles the imported
ReasonSpace sources with this project's Lean and Mathlib versions. It keeps the
build products in `ai/lean/.lake/` so the submodule can also be built
independently with its own toolchain.

The four-Entity enumerations run in Lean's kernel and can take a few minutes on
the first build. The test checks the public statements and the dependencies of
the proofs and definitions, allowing only `propext`, `Classical.choice` and
`Quot.sound`.

## From the Space axioms to inference

Start with ReasonSpace's
[Rules](../../space/lean/ReasonSpace/ReasonSpace/Language/Comparisons.lean) on
descriptions of individual Entities and Collections. ReasonSpace proves that
these rules are equivalent to
[Laws](../../space/lean/ReasonSpace/ReasonSpace/Foundations/Questions.lean) on
shares. Its
[representation theorem](../../space/lean/ReasonSpace/ReasonSpace/Representation/Theorem.lean)
gives a Euclidean drawing of every such system. Conversely, every injective
drawing gives a system satisfying the rules.

- [IndividualLaws](Inference/IndividualLaws.lean) proves that every system gives
  a ranking of individual differences. ReasonSpace's `full_order` extends every
  ranking to a system satisfying the laws. Thus `Reads.forces_iff` and
  `Reads.determines_iff` justify reasoning about forcing by varying the ranks.
  See `Reads.shortest_chain`, `description_bounds`, the two attainment theorems
  and `gain_bound`.
- [StrategyLaws](Inference/StrategyLaws.lean) proves the adaptive bounds
  `lower_laws` and `upper_laws`, and `Three.rules_iff` for the triple table.
  [FourLaws](Inference/FourLaws.lean) proves that the enumeration includes
  exactly the sheets of systems satisfying the laws. `count_sheets` applies with
  any prior answers and `valid_sheets` gives the count of 3,147.
- [Records](Inference/Records.lean) translates each signed answer to a
  ReasonSpace `Entry`. Every [Question](Inference/Heights.lean) carries a proof
  of Participation. `consistent_iff_rules` states consistency directly on
  descriptions. `possible_iff` proves that the signed coordinate test gives
  exactly the possible answers, including for nested Collections.
- [CollectionLaws](Inference/CollectionLaws.lean) proves reverse Agreement from
  Agreement and totality, the midpoint preference rules and the description
  bounds `nested_lower`, `simple_upper` and `worst_case`. The examples
  `line_answers_laws` and `nine_laws` derive individual answers from nested ties
  and simple preferences respectively. [Realization](Inference/Realization.lean)
  gives the stronger squared-distance identity needed for the simplex lower
  bound.
- [Reverse Inference](Reverse/README.md) uses `Reverse.possible_iff_rank` to
  transfer both existence and uniqueness of shortest reconstructions.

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

The four-Entity decision code uses one bit per candidate. For an upper bound it
keeps every weak order and checks every branch of a strategy. For a lower bound
it uses a subset of distinct sheets where each question is either constant or
binary. The code checks the finite instances directly. There is no separate
refinement proof relating the bit operations to the abstract decision trees in
`Strategy`.

## Limits of the formalization

The general n − 1 **lower** bound for simple Collections is left open in the
[research notes](../inference/notes/collections.md#what-changes-if-collections-cannot-be-nested).
The construction proves sufficiency. The n − 2 lower bound applies to both
simple and nested Collections.

The proofs do not establish the upper bound on the number of affected triples
when more than k + 2 Entities are available, the optimality of the one- and
two-answer simple constructions, or the full lower bound on F(k).
