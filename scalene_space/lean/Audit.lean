import ScaleneSpace
import Lean

/-! Inspect both types and proof terms transitively. The inspector can use Lean's
metaprogramming library; the inspected mathematics imports only Lean core. -/
open Lean ScaleneSpace

private partial def checkDependencies (pending : List (Name × List Name)) (seen : NameSet) : CoreM Unit := do
  let (name, path) :: rest := pending | return
  if seen.contains name then return ← checkDependencies rest seen
  let info ← getConstInfo name
  if info.isUnsafe then throwError "Mathematical declaration depends on unsafe constant {name}"
  if info.isAxiom then throwError "Mathematical declaration depends on axiom {name}"
  if [``Nat, ``Int, ``Rat, ``Float, ``Float32, ``UInt8, ``UInt16, ``UInt32, ``UInt64, ``USize,
      ``Fin, ``BitVec].contains name then
    throwError "Mathematical declaration depends on numeric type {name} through {path.reverse}"
  checkDependencies (info.getUsedConstantsAsSet.toList.map (fun n => (n, name :: path)) ++ rest) (seen.insert name)

run_cmd do
  let roots := [``Observer.create, ``Observer.fresh, ``Entity, ``Births.pointEquality, ``Births.itemEquality,
    ``Table.ofDistinct, ``Sides.compare, ``Sides.similarity, ``Sides.symmetric,
    ``Table.tied_strict, ``Table.strict_tied, ``Table.congr, ``Table.sameClass,
    ``Table.uniqueOrdering, ``Table.Degree.ofItem, ``Table.Degree.before_iff, ``Table.Degree.same_iff,
    ``Table.Degree.irreflexive, ``Table.Degree.transitive, ``Table.Degree.trichotomy, ``Table.Degree.unique,
    ``Euclidean.identical_rankings, ``Euclidean.excludes_line, ``Euclidean.different_spans,
    ``Gap.exists_iff, ``Gap.swap, ``Gap.unique, ``Stage, ``Stage.triangle_either, ``decision_order,
    ``Between.other_shorter, ``Between.reverse, ``Midpoint.reverse, ``Layout.line,
    ``first_gap_tie, ``midpoint_choice, ``NonCoincidence, ``LinearConsistency,
    ``no_distinct_midpoints, ``midpoint_unique, ``Births.midpoint_unique, ``Layout.nonCoincidence,
    ``Preservation.midpoint, ``FirstFrame.creations, ``FirstFrame.first_gap_options,
    ``FirstFrame.strict_option_linear, ``FirstFrame.strict_placement,
    ``Observer.decideSimilarity, ``SimilarityDecision, ``Sides.universalSimilarity, ``Euclidean.diamond_ordering,
    ``nonstraight_of_three_ties, ``Cross.fourth_mark, ``perpendicular_of_tie, ``off_entire_line, ``CrossChoices.gap_below_unit,
    ``CrossChoices.shared_midpoint, ``CrossChoices.perpendicular_rulers, ``CrossChoices.unique_opposite,
    ``Cross.full_ordering, ``Cross.choices, ``Cross.fourth_linear, ``Cross.fifth_linear, ``Cross.fourth_placement, ``Cross.fifth_placement,
    ``Ruler.reuses_midpoint, ``Ruler.perform, ``ruler_step]
  Elab.Command.liftCoreM (checkDependencies (roots.map (fun n => (n, []))) {})
  logInfo m!"Verified the dependencies of {roots.length} foundations, proofs and constructions."
