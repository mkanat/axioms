# Proof guide for Reverse Inference

These proofs cover **The Laws of Shortest Paths to Forced Answers** in
[Part II of Reverse Inference](../../reverse.md#the-laws-of-shortest-paths-to-forced-answers).
They concern individual Similarity answers, including equalities and
preferences.

Start with [Minimum.lean](Minimum.lean). All the results below are in the
`Reverse` namespace and are available with `import Reverse`.

| Question                                                                | Main theorem                                                                        |
| ----------------------------------------------------------------------- | ----------------------------------------------------------------------------------- |
| How many forced answers can have exactly one shortest path?             | `maximum_forced` proves the maximum for $n \geq 4$ Entities.                        |
| Can we attain every count from two up to the maximum?                   | `possible_iff` proves that we can, and rules out every larger count.                |
| What is the smallest universe that works for $k \geq 2$ forced answers? | `exact_minimum` proves minimality. `minimum_piecewise` gives the cube-root formula. |
| Does every larger universe work too?                                    | `shortest_iff` proves that $n$ works exactly when $n \geq N(k)$.                    |

## What counts as one shortest path?

In [Laws.lean](Laws.lean), `Possible n k` means that **some** set of $k$ forced
answers in a universe of $n$ Entities has exactly one shortest path. Different
sets of the same size can have different numbers of shortest paths.

- `Reconstructs` requires the prior answers to force all the target answers
  together. A target question cannot serve as a prior question.
- `UniqueShortest` compares the proposed reconstruction with every
  reconstruction using at most as many prior answers. Each must use the same
  questions and give the same answers. The order of the questions and the
  numerical ranks used to represent the answers can vary.

A prior forces the targets when every ReasonSpace system agreeing on the prior
answers agrees on the targets. The universe consists of the first $n$ labels.
Agreement checks both weak comparisons, so it preserves ties.

[IndividualLaws.lean](../Inference/IndividualLaws.lean) proves that this
definition is equivalent to forcing over rankings. [Laws.lean](Laws.lean) proves
`possible_iff_rank` by transferring every competing reconstruction in both
directions, including its answers. The counting arguments use the equivalent
`RankPossible` in [Basic.lean](Basic.lean).

## Counting the maximum

Think of each difference as a vertex. A Similarity question connects two
differences that share an Entity. For example, asking B to compare A and C
connects $AB$ and $BC$.

[Count.lean](Count.lean) counts $D = \binom{n}{2}$ differences and
$Q = n\binom{n-1}{2}$ questions. If we remove the target questions, the
remaining questions must still connect all the differences. Otherwise the
remaining answers could not force a comparison across the disconnected parts.
Connecting $D$ vertices takes at least $D-1$ questions. Thus `target_bound` puts
an upper bound on the number of forced answers even before we require
uniqueness.

$$
Q-(D-1) = (n-3)\binom{n}{2}+1 = \frac{n(n-1)(n-3)}{2}+1.
$$

`capacity_eq` gives the counting identity and `capacity_formula` gives the last
expression. Attaining the bound requires a construction.

## Constructing every count

For a given $k$, `possible_iff` chooses the smallest number of Entities whose
capacity reaches $k$. It then uses one of three constructions.

| Smallest universe  | Forced answers | Construction                                                                                                                       |
| ------------------ | -------------- | ---------------------------------------------------------------------------------------------------------------------------------- |
| 4 Entities         | 2–7            | [Four.lean](Four.lean) gives explicit examples and proves that every shortest reconstruction agrees with the specified priors.     |
| 5–7 Entities       | 8–85           | [Small.lean](Small.lean) verifies finite lists of connections for each interval with the help of [Compute.lean](Compute.lean).     |
| 8 or more Entities | 86 and up      | [Large.lean](Large.lean) uses [Trees.lean](Trees.lean) to extend the construction and cover the gap between successive capacities. |

The last two constructions use [Interpolation.lean](Interpolation.lean). Group
the differences into three ranks. Choose disjoint sets of prior and target
questions so that each set determines the ties within each rank and the order of
adjacent ranks. We can then add or remove comparisons between the lowest and
highest ranks one at a time to reach the desired target count.

Why can't an omitted comparison give another shortest path?
[Levels.lean](Levels.lean) shows that a chain from either extreme to the middle
rank cannot use a comparison that skips over the middle. Even after discarding
those comparisons, a competing reconstruction must connect all the differences
used in the construction. That already takes its entire budget of prior answers.
[Support.lean](Support.lean) shows why the same budget also prevents a
competitor from going through an outside difference in a larger universe.

## Finding the smallest universe

[Count.lean](Count.lean) defines `minimumEntities k` as the first $n$ whose
capacity reaches $k$. In [Minimum.lean](Minimum.lean), `minimum_test` rewrites
that condition as $2(k-1) \leq n(n-1)(n-3)$.

Let $r = \lceil\sqrt[3]{2(k-1)}\rceil$. The proof uses integer arithmetic.
`ceilCubeRoot_le_iff` characterizes the rounded-up root by comparing cubes.
`cube_bounds` shows that $r$ Entities are too few and $r+2$ always suffice.
Substituting $r+1$ into the test gives `minimum_piecewise`.

$$
N(k) =
\begin{cases}
r+1 & \text{if } 2(k-1) \leq r(r+1)(r-2) \\
r+2 & \text{otherwise.}
\end{cases}
$$

For 1,002 and 1,003 forced answers, $r$ is 13 in both cases. The right side of
the test is $13 \cdot 14 \cdot 11 = 2{,}002$. The left side rises from 2,002 to
2,004, so the minimum rises from 14 Entities to 15.

## Checking the proofs

After [initializing ReasonSpace](../README.md), run these commands from
`ai/lean/`.

```sh
lake build Reverse
lake test
```

[InferenceAudit.lean](../InferenceAudit.lean) checks both libraries for
unexpected axioms. It allows only `propext`, `Classical.choice` and
`Quot.sound`.

To check the example above in Lean, use the following snippet.

```lean
import Reverse
open Reverse

example : capacity 14 = 1002 := by decide

example : minimumEntities 1002 = 14 := by
  rw [minimum_piecewise (by decide : 2 ≤ 1002)]
  decide

example : minimumEntities 1003 = 15 := by
  rw [minimum_piecewise (by decide : 2 ≤ 1003)]
  decide
```
