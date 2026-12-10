module
public import ScaleneSpace.Decisions
public import ScaleneSpace.FirstChoice
public import ScaleneSpace.Interpretation
public import ScaleneSpace.CrossOrdering

/-! *Space From Reason Alone*, §§1–19.

`Table.ofDistinct` and `Table.Degree` construct the rank order from the Observer's
comparisons. `Stage` states the gap and triangle rules on existing sides.
`decision_order` factors a placement through its intermediate side decision.
`LinearConsistency` is the paper's four-point axiom. `no_distinct_midpoints`
is its consequence. `NonCoincidence` takes the position criterion as a parameter.

`FirstFrame.first_gap_options` realizes both initial choices. `Ruler.perform`
executes the requested extension or bisection and proves its specification.
`ruler_step` closes the exhibited construction under subsequent requests.
`CrossChoices.perpendicular_rulers` and `CrossChoices.unique_opposite` derive the
incidence claims in §§18–19. `Cross.fourth_placement` and `Cross.fifth_placement`
implement both creations. The external interpretation is checked separately in
`euclidean/`.

Run `lake build` and `lake test` here for the relational development. The same
commands in `euclidean/` check the external Euclidean proofs with mathlib.
-/
