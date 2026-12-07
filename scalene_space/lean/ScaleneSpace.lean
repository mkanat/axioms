module
public import ScaleneSpace.Comparison
public import ScaleneSpace.Magnitude
public import ScaleneSpace.Model
public import ScaleneSpace.Examples

/-! *Space From Reason Alone*, §§1–11.

`Ranking` gives the comparison premises on existing pairs. Its theorems derive
universal ordering. `CreationByMagnitude` states the creation premise, and
`Model.creation` exhibits a family of stages satisfying it.

`Pair.Same` is unordered-pair equality. `Tied` is equality of degree.
For §10, `Diamond.strict_on_named_points` gives every comparison and
`Diamond.largestEquidistant` identifies the largest equidistant subsets.
For §11, `Triangle.alternative_excesses` gives different excess records on
the same ranked triangle.

Run `lake build` to check the formalization and `lake test` to audit its dependencies.
-/
