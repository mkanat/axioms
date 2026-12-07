module
import all ScaleneSpace.Comparison
import all ScaleneSpace.Magnitude
import all ScaleneSpace.Model
import all ScaleneSpace.Examples
import Lean

/-! Build-time inspection of proof terms, including their compiled auxiliary declarations. -/

open Lean ScaleneSpace

private partial def checkDependencies (pending : List Name) (seen : NameSet) : CoreM Unit := do
  let name :: rest := pending | return
  if seen.contains name then
    return ← checkDependencies rest seen
  if [``Nat, ``Int, ``Float, ``Float32].contains name then
    throwError "Proof depends on numeric type {name}"
  let info ← getConstInfo name
  checkDependencies (info.getUsedConstantsAsSet.toList ++ rest) (seen.insert name)

run_cmd do
  let roots := [``Pair.same_equivalence, ``Pair.same_reverse, ``incident_from_similarity,
    ``Ranking, ``Ranking.covers, ``Ranking.compare, ``Ranking.restrict, ``mixed_of_compared,
    ``Ranking.symmetry, ``Ranking.leRefl, ``Ranking.leTrans, ``Ranking.leTotal,
    ``Ranking.uniqueOrdering, ``Ranking.mutualLe_iff_tied, ``Ranking.sameDegree_iff,
    ``Ranking.strict_congr, ``Ranking.le_congr, ``Ranking.tied_of_same,
    ``onlyEndpoints, ``Placement.preservesTies,
    ``Placement.excess_base_over_copy, ``Placement.excess_copy_over_base,
    ``excess_undetermined, ``equilateral_no_strict_longest, ``Cycle.pattern, ``Cycle.comparable,
    ``Cycle.reverse, ``Cycle.triangle, ``Cycle.not_transitive, ``Diamond.observations,
    ``Diamond.realizes, ``Diamond.strict_on_named_points, ``Diamond.largestEquidistant,
    ``Diamond.creation_from_diamond, ``Triangle.creation_from_triangle,
    ``Triangle.alternative_excesses, ``Model.creation]
  for root in roots do
    let axioms ← collectAxioms root
    unless axioms.isEmpty do throwError "{root} depends on axioms {axioms}"
  Elab.Command.liftCoreM (checkDependencies roots {})
