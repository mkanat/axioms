# Proof From Reason Alone

[Read the paper](proof_from_reason_alone.md) ·
[PDF](proof_from_reason_alone.pdf) · [TeX](proof_from_reason_alone.tex) ·
[Lean proofs](lean/README.md)

A favors B over C. C favors A over B. How can we know what B thinks without
asking?

![Two decisions form a path from AB through AC to BC.](figures/path.svg)

In a finite book on four individuals, five decisions always suffice to prove any
forced answer, even with arbitrarily nested Collections. Sometimes we need all
five. The paper gives the
[exact bound](proof_from_reason_alone.md#43-a-sharp-bound) for any number of
individuals, then asks how much work it takes to check a proof.

[Can we always find a short proof?](proof_from_reason_alone.md#7-will-a-short-proof-always-do)
Even when every decision is a tie and the book is guaranteed consistent,
settling one question about three individuals can decide
[exact semidefinite feasibility](proof_from_reason_alone.md#84-suppose-you-already-know-my-book-is-consistent).
[Repeated squaring](proof_from_reason_alone.md#9-how-large-can-our-own-certificates-get)
shows why a proof that supplies coordinates can be expensive.

## What must a proof remember?

A and B take turns answering a question. Both say yes. If I remember only the
latest yes, can I prove that the next answer will be yes too?

[Section 11](proof_from_reason_alone.md#113-what-must-a-proof-remember) gives an
exact test for when what we remember suffices. Given a finite list of proposed
assertions and exact checks for each step, we can
[find the largest selection](proof_from_reason_alone.md#114-can-we-find-the-invariant)
that holds initially and survives every step.
[Section 11.5](proof_from_reason_alone.md#115-where-does-the-table-come-from)
derives those checks from ordinary books of decisions. We also use the rule for
reusing proofs to justify
[the path checker itself](proof_from_reason_alone.md#123-what-result-does-a-finished-path-have),
even on instructions that lead to rejection.

## Can every finite selection leave all three answers open?

Yes. On three individuals
[one family of decisions](proof_from_reason_alone.md#13-can-every-finite-selection-leave-all-three-answers-open)
forces a tie. Pick any finite number of those decisions and both strict
preferences are possible too. This explains
[why a proof using only finitely many instances must fail](proof_from_reason_alone.md#14-which-proofs-use-only-finitely-many-entries).

[One inference using Stability](proof_from_reason_alone.md#15-what-inference-suffices-for-an-infinite-family)
suffices together with finite conflicts to rule out every impossible answer for
arbitrary families on finitely many individuals. It considers every possible
bound on a search in the proof. The Observer's constructions remain finite. In
the example, once you tell me a positive bound, I can refute the contrary answer
with
[one entry of exactly that depth](proof_from_reason_alone.md#16-how-much-of-the-book-does-one-branch-need).

## Lean checks

From the root of this repository run

```sh
cd proof/lean
lake build
lake test
```

The [guide to the proofs](lean/README.md) maps the sections to the Lean
declarations and explains the dependency checks. Sections 3–9 include written
arguments beyond the Lean results, in particular the full reductions and
complexity bounds.
