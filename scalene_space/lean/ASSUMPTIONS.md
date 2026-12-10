# Assumptions through §19

The relational theorems use the setup and axioms in
[formalized.md](../formalized.md). A theorem about a chosen configuration is an
implication from the recorded choices. The construction supplies a separate
witness that those choices can be made together.

| Sections | What enters a proof                                                                                                                                                                                          | What Lean establishes                                                                                                                                                                                                                                                                                                                                                                       |
| -------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| §§1–4, 8 | A designated Observer, an initially empty stage, creation of a distinct point, and a similarity decision on three distinct existing points.                                                                  | Creation keeps every old point distinguishable from the new point and the Observer. Equality of point labels is decidable by induction on the creation history. Observer operations work for any designated Observer. [Comparison](ScaleneSpace/Comparison.lean) · [Decisions](ScaleneSpace/Decisions.lean)                                                                                 |
| §§5–10   | An exclusive comparison for each pair of distinct differences, endpoint symmetry, and strict and tie transitivity on pairwise distinct triples.                                                              | `Sides.ofComparisons` constructs the table. Reversing a comparison follows from exclusivity. Reversing the endpoints of a side uses Symmetry. The diagonal is a lookup. `Sides.ofComparisons_compare` proves that the table returns the original decision for every allowed comparison. The order on tie classes and its uniqueness then follow. [Comparison](ScaleneSpace/Comparison.lean) |
| §§11–12  | Side and gap degrees share the Ordering. Gap degree respects substitution of tied input degrees. The four gap rules and the Triangle Inequality constrain the shared table.                                  | Unequal inputs determine a gap independent of input order. `decision_order` factors each legal placement into the side decision and its completion, preserving all old outcomes. It takes a legal placement as its hypothesis. [Gaps](ScaleneSpace/Gaps.lean) · [Decisions](ScaleneSpace/Decisions.lean)                                                                                    |
| §§13–16  | The first frame chooses equal arms and a longer outer side. Non-Coincidence takes the same-position criterion as a parameter. Linear Consistency applies to two straight triples sharing exactly two points. | Both legal first-gap outcomes have witnesses. Choosing the tie gives the first midpoint. Linear Consistency gives midpoint uniqueness. The identity test in that proof comes from creation. [FirstChoice](ScaleneSpace/FirstChoice.lean) · [Frame](ScaleneSpace/Frame.lean) · [Ruler](ScaleneSpace/Ruler.lean)                                                                              |
| §17      | A sequence of extension or bisection requests starting at the first midpoint frame.                                                                                                                          | The finite rows of strokes choose the new comparisons and witness a legal result for every request. Refinement preserves all old decisions. The induction in `Constructed` ranges over these successive results. [Construction](ScaleneSpace/Construction.lean)                                                                                                                             |
| §§18–19  | The first midpoint and the side and gap choices listed for the fourth and fifth points.                                                                                                                      | Placements witness both creations. On the five labels those choices force the full Ordering. The perpendicularity and uniqueness proofs use §16 where needed. [FourDirections](ScaleneSpace/FourDirections.lean) · [CrossConstruction](ScaleneSpace/CrossConstruction.lean) · [CrossOrdering](ScaleneSpace/CrossOrdering.lean)                                                              |

The §17 witness uses Lean's structural induction on finite creation histories
and lists of identical strokes. Such a list can encode a natural number in
unary. The construction assigns rows to the marks it creates. A general `Stage`
has only comparison data and the paper's rules.
[Strips](ScaleneSpace/Strips.lean) · [Gaps](ScaleneSpace/Gaps.lean)

## Euclidean interpretation

The external theorems use mathlib's real inner-product spaces to say what counts
as a Euclidean realization. They construct the realizations whose existence is
claimed. For §17 the input is a ruler built by the row construction. For §19 it
is any five-point Ordering satisfying the listed choices. In each case the
uniqueness quantifier ranges over every Euclidean realization of that Ordering,
up to uniform rescaling and rigid motion of the marks' affine spans. The final
two-axis preservation result explicitly starts with a realization. Deriving real
arithmetic or the theory of Euclidean spaces from the paper's axioms would be a
separate result. [Realization](euclidean/EuclideanProofs/Realization.lean) ·
[Ruler](euclidean/EuclideanProofs/Ruler.lean) ·
[Square](euclidean/EuclideanProofs/Square.lean) ·
[Axes](euclidean/EuclideanProofs/Axes.lean)

`lake test` in the relational package checks that the listed rules suffice to
build a stage and traces the dependencies of the principal proofs and
constructions. In the Euclidean package it checks the realization and shape
theorem signatures and their dependencies. Matching those Lean hypotheses to the
English axioms is the mathematical part of this audit.
[Relational audit](Audit.lean) ·
[Euclidean audit](euclidean/EuclideanAudit.lean)
