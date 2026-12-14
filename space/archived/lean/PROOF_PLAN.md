# Lean proofs for Relational Foundations of Space

The [space paper](../relational_foundations_of_space.md) distinguishes results
for every coherent ranking from results verified for a particular choice of
rankings. The construction records describe finite choices available to the
observer. Their coordinate interpretations and the mathlib correspondences
belong to the proof.

## §2.1 — Consistency of comparisons

The [shared axioms](../../../lean/ObserverAxioms.lean) supply decisions for
strict comparison and equality and specify preservation of the old ranking at
creation. `comparePairs_spec` derives trichotomy, and `lt_congr` permits
substitution of tied pairs.
[Comparison order](RelationalSpace/Comparison/Order.lean)

## §3.1 — Dissimilarity loci and products

`ballAt`, `sphereAt`, and `bisector` define loci by comparisons of held pairs.
`ball_self` reduces the self-radius ball to its center. `maxComponent_le` uses
the order on held pairs, and `product_ball` identifies the maximum-component
neighborhood with the product of its two restricted component balls.
[Balls, spheres, and products](RelationalSpace/Comparison/Loci.lean)

## §3.2 — Betweenness and order–transport compatibility

`Between` is the singleton intersection of the two closed balls. It defines the
line, segment, and ray through given points. Proposition 1 follows from
`between_left`, `between_right`, `between_comm`, `between_self`, and
`lt_of_between` on any comparison space, and Proposition 2 (`order_transport`)
needs only a supplied congruent transport point on the ray.
[Proposition 1](RelationalSpace/Comparison/Betweenness.lean) ·
[Proposition 2](RelationalSpace/Breakpoints/OrderTransport.lean)

## §3.3 — Finite realizations and countermodels

`realize_finite_table` realizes a nonempty finite coherent table one creation at
a time. `equilateral_seed` preserves the old rankings. `Ruler.between_iff` and
`preserves_between` identify and preserve inclusive order along the chosen
ruler. `Grid.midpoint_geometry` verifies the equidistant midpoint on a refined
grid. A discrete ranking can have no midpoint, and extending a different ranking
can destroy an earlier midpoint’s betweenness.
[Finite tables](RelationalSpace/Finite/Tables.lean) ·
[Extensions](RelationalSpace/Finite/Creation.lean) ·
[Rulers](RelationalSpace/Finite/RulerGeometry.lean) ·
[Midpoints](RelationalSpace/Finite/RulerGrid.lean) ·
[Countermodels](RelationalSpace/Finite/Countermodels.lean)

## §4.1 — Geometric breakpoints

| Breakpoint                | Lean result and scope                                                                                                                                                                                                                                                                                                                       |
| ------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Neutral space             | On the constructed plane, `segment_construction`, `five_segment`, `inner_pasch`, and the two crossing theorems verify the neutral rules. [Synthetic rules](RelationalSpace/Breakpoints/NeutralSpace.lean)                                                                                                                                   |
| Neutral plane             | `lower_dimension` and `upper_dimension` verify the two dimension conditions in this realization. [Dimension proofs](RelationalSpace/Breakpoints/NeutralPlane.lean)                                                                                                                                                                          |
| Euclidean plane           | `parallel_through_unique` verifies Playfair’s rule, and `parallel_through_exists` constructs the parallel. [Uniqueness](RelationalSpace/Breakpoints/PlaneIncidence.lean) · [Construction](RelationalSpace/Constructible/PlaneConstructions.lean)                                                                                            |
| Archimedean comparability | `Frame.copiesAlong_spec` verifies each endpoint of a finite chain of congruent copies. `Frame.copies_exceed` verifies that copies of a nonzero constructed segment exceed any given bound along its ray (combining with `Frame.transport_spec` to step along any second ray). [Equimultiples](RelationalSpace/Breakpoints/Archimedean.lean) |

These theorems verify the rules on the chosen domain. The general
coordinatization theorem for arbitrary models at the intermediate breakpoints is
cited in the paper.

## §4.2 — Constructible Euclidean plane

A finite frame interprets signed marks, successive square-root extensions, and
the line and circle procedures. `Frame.reachable_from_seed` and
`Frame.reachable_iff` identify finite runs with the least intersection closure
from the seed or a constructed setup. `generated_coordinate_field` characterizes
that closure by its least square-root-closed real coordinate field.
[Mark interpretation](RelationalSpace/Constructible/MarkedPlane.lean) ·
[Quadratic roots](RelationalSpace/Constructible/QuadraticRoots.lean) ·
[Finite procedures](RelationalSpace/Constructible/IntersectionSteps.lean) ·
[Exact closure](RelationalSpace/Constructible/GeneratedPlane.lean) ·
[Coordinate field](RelationalSpace/Constructible/CoordinateField.lean)

`Frame.less_iff_dist` and `Frame.generated_countable` give the external
Euclidean embedding and countability. `domain_between_iff` identifies ball
tangency with mathlib’s `Wbtw`, and `domain_midpoint_iff` identifies the
midpoint. `triangle_plane` covers exterior points as well as the triangle.
[Embedding](RelationalSpace/Constructible/EuclideanPlane.lean) ·
[Betweenness](RelationalSpace/Constructible/PlaneBetweenness.lean) ·
[Midpoints](RelationalSpace/Constructible/PlaneConstructions.lean) ·
[Triangle sides](RelationalSpace/Constructible/TrianglePlane.lean)

For Proposition 2 on the constructed domain, `order_transport_existsUnique`
proves existence and uniqueness of the congruent transport point on any ray, and
`Frame.transport_spec` verifies the procedure.
[Transport in the plane](RelationalSpace/Constructible/PlaneBetweenness.lean) ·
[Procedure correctness](RelationalSpace/Constructible/IncidenceTestsModel.lean)

The rational model, hinge, first irrational intersection, and incompatible seed
placements give explicit examples of what each stage can realize.
[Rational plane](RelationalSpace/Constructible/RationalPlane.lean) ·
[Hinge](RelationalSpace/Constructible/Hinge.lean) ·
[First irrational intersection](RelationalSpace/Constructible/DiagonalIntersection.lean)
· [Placement counterexample](RelationalSpace/Constructible/PublicSeeds.lean)

## §4.3 — Proportions and scaling

`archimedean_sameRatio_iff` identifies Eudoxean equimultiple comparison with
equality of positive ratios in an Archimedean ordered field.
`Frame.eudoxus_iff`, `Frame.thales_iff`, and `Frame.homothety_spec` verify the
tests and scaling procedure on the constructed plane. `homothety_mem` supplies
the parallel-line construction, including collinear inputs.
[Book V](RelationalSpace/Proportions/Eudoxus.lean) ·
[Incommensurable magnitude](RelationalSpace/Proportions/RootComparison.lean) ·
[Thales and homothety](RelationalSpace/Proportions/Geometry.lean) ·
[Closure under scaling](RelationalSpace/Constructible/PlaneConstructions.lean)

## Verification

Run `lake build` from `space/archived/lean/` to check the complete library.
`lake build +RelationalSpace.Observer` checks the construction procedures and
guards against importing their numerical interpretations. The cryptography
package imports individual space modules at their applications.
[Procedures](RelationalSpace/Observer.lean) ·
[Complete library](RelationalSpace.lean)
