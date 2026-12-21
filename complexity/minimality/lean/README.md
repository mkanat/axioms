# Lean checks for What Is Minimal About Computation on a Line?

[Paper](../what_is_minimal_about_computation.md) ·
[Imports](ReasonMinimality.lean) · [Axiom audit](MinimalityAudit.lean)

Run from this directory with the pinned Lean toolchain.

```sh
lake exe cache get
lake build
lake test
for file in Effective Book Transfer Irreducible Batch; do
  lake env leanchecker -v "ReasonMinimality.$file" || exit 1
done
```

The audit traverses the transitive dependencies of the declarations in
`ReasonMinimality`. It rejects an empty audit, new axioms, and dependencies
outside propositional extensionality, classical choice and quotient soundness.

## Transfer of costs

- [Transfer](ReasonMinimality/Transfer.lean) defines the instruction laws,
  finite programs, and total correctness judgment. Read `Meets`, `Transfers` and
  `Local` before `transfer_iff`. The compiler `link` and simulations `block` and
  `simulate` construct the sufficient direction. The converse uses `once`. The
  theorem `best_rate` minimizes over all replacements.
- [Irreducible](ReasonMinimality/Irreducible.lean) instantiates the judgment on
  legal stocks. It imports the
  [Change proof](../../algorithm/lean/ReasonAlgorithm/Change.lean) and the
  [space construction](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Consequences/Constructions/Creation.lean).
  Start with `enabled` and `opposite`, then `necessary_capabilities`,
  `deletion`, `needs_work` and `exact_self`.
- [Batch](ReasonMinimality/Batch.lean) constructs a finite program for each
  batch size. The lower bound `growth_bound` uses arbitrary programs of the
  three-instruction fragment. The conclusions are `batch_rate`, `full_price` and
  `unit_price`.

## Effective numerical computation

- [Effective](ReasonMinimality/Effective.lean) defines the class of models by a
  computable, persistent bounded observation. See `one_book`, `translate`,
  `overhead`, `uniform_box` and `no_uniform_rate`. The constructed rival is
  `extend`. Its price convention is external to the Observer.
- [Book](ReasonMinimality/Book.lean) uses the
  [existing controller](../../../computation/lean/ReasonComputation/Controller.lean)
  and
  [universality proof](../../../computation/lean/ReasonComputation/Universal.lean).
  It checks primitive recursiveness of a literal scan, the actual numeral
  encoding and decoding, and agreement of a bounded iteration with the original
  unbounded result. The theorem `book_bounds` concerns scans of the fixed book,
  with one final failed scan. No identification of a scan with a single
  elementary Similarity decision is made.
