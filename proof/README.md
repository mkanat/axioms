# Proof From Reason Alone

[Read the paper](proof_from_reason_alone.md) ·
[PDF](proof_from_reason_alone.pdf) · [TeX](proof_from_reason_alone.tex)

A favors B over C. C favors A over B. How can we know what B thinks without
asking?

![Two decisions form a path from AB through AC to BC.](figures/path.svg)

On four individuals, five decisions always suffice to prove any forced answer,
even with arbitrarily nested Collections. Sometimes we need all five. The paper
gives the exact bound for any number of individuals, then asks how much work it
takes to check a proof.

[Can we always find a short proof?](proof_from_reason_alone.md#7-will-a-short-proof-always-do)
Even when every decision is a tie and the book is guaranteed consistent,
settling one question about three individuals can decide
[exact semidefinite feasibility](proof_from_reason_alone.md#84-suppose-you-already-know-my-book-is-consistent).
[Repeated squaring](proof_from_reason_alone.md#9-how-large-can-our-own-certificates-get)
shows why a proof that supplies coordinates can be expensive.

## Lean checks

[Proof.lean](lean/Proof.lean) checks path replay and the midpoint example.
[Reduction.lean](lean/Reduction.lean) checks algebraic steps in Sections 8
and 9. The full reductions and complexity bounds have written proofs. Use the
[ReasonSpace project](../space/lean/ReasonSpace/README.md) from the repository
root.

```sh
cd space/lean/ReasonSpace
lake build ReasonSpace.Consequences.Decisions.Comparisons
lake env lean ../../../proof/lean/Proof.lean
lake env lean ../../../proof/lean/Reduction.lean
```

The array contains one arrow per strict decision and both directions of each
tie. References start at zero. The examples exercise strict and tied paths, a
disconnected step and an out-of-range reference. The soundness theorem assumes a
system satisfying the array. Checking consistency is a separate job.
