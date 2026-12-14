import ScaleneSpace
import Lean

/-! Inspect both types and proof terms transitively. The inspector can use Lean's
metaprogramming library; the inspected mathematics imports only Lean core. -/
open Lean ScaleneSpace

/-! Check the inputs to the relational proofs as well as their dependencies.
Building a stage from the listed rules would fail if a new premise were
required. The side and shared tables themselves are constructed from
distinct-item comparisons by the audited constructors below. -/
section
variable {P : Type} (S : Sides P) (T : Table (Item S))

example
    (shared : ∀ e f, T.read (.side e) (.side f) = S.read e f)
    (substitution : ∀ g k : Gap S, S.read g.low k.low = .eq → S.read g.high k.high = .eq →
      T.read (.gap g) (.gap k) = .eq)
    (smaller : ∀ g : Gap S, T.read (.gap g) (.side g.high) = .lt)
    (complement : ∀ e f w (ew : S.read e w = .lt) (fw : S.read f w = .lt),
      T.read (.gap ⟨e,w,ew⟩) (.side f) = T.read (.gap ⟨f,w,fw⟩) (.side e))
    (nested : ∀ s : Split S, T.read (.gap s.left) (.gap s.whole) = .lt ∧
      T.read (.gap s.right) (.gap s.whole) = .lt)
    (combined : ∀ s t : Split S, ∀ swap : Bool,
      let left := T.read (.gap s.left) (.gap (if swap then t.right else t.left))
      let right := T.read (.gap s.right) (.gap (if swap then t.left else t.right))
      let whole := T.read (.gap s.whole) (.gap t.whole)
      left ≠ .gt → right ≠ .gt → whole ≠ .gt ∧ (whole = .eq ↔ left = .eq ∧ right = .eq))
    (triangle : ∀ x y z (xy : x ≠ y) (xz : x ≠ z) (yz : y ≠ z)
      (short : S.read ⟨x,y,xy⟩ ⟨x,z,xz⟩ = .lt),
      T.read (.gap ⟨_,_,short⟩) (.side ⟨y,z,yz⟩) ≠ .gt) : Stage P :=
  ⟨S,T,shared,substitution,smaller,complement,nested,combined,triangle⟩
end

private partial def checkDependencies (pending : List (Name × List Name)) (seen : NameSet) : CoreM Unit := do
  let (name, path) :: rest := pending | return
  if seen.contains name then return ← checkDependencies rest seen
  let info ← getConstInfo name
  if info.isUnsafe then throwError "Mathematical declaration depends on unsafe constant {name}"
  if info.isAxiom then throwError "Mathematical declaration depends on axiom {name} through {path.reverse}"
  if [``Nat, ``Int, ``Rat, ``Float, ``Float32, ``UInt8, ``UInt16, ``UInt32, ``UInt64, ``USize,
      ``Fin, ``BitVec].contains name then
    throwError "Mathematical declaration depends on numeric type {name} through {path.reverse}"
  checkDependencies (info.getUsedConstantsAsSet.toList.map (fun n => (n, name :: path)) ++ rest) (seen.insert name)

run_cmd do
  let roots := [``Observer.observer, ``Observer.create, ``Observer.fresh, ``Observer.created_ne_observer,
    ``Entity, ``Births.pointEquality, ``Births.itemEquality,
    ``Table.ofDistinct, ``Table.ofComparisons, ``Table.ofComparisons_observe, ``Sides.ofComparisons,
    ``Sides.ofComparisons_compare,
    ``Sides.compare, ``Sides.similarity, ``Sides.symmetric,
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
    ``Births.off_entire_line, ``CrossChoices.shared_midpoint, ``CrossChoices.perpendicular_rulers,
    ``CrossChoices.unique_opposite, ``Births.unique_opposite,
    ``Cross.full_ordering, ``Cross.choices, ``Cross.fourth_linear, ``Cross.fifth_linear, ``Cross.fourth_placement, ``Cross.fifth_placement,
    ``Ruler.reuses_midpoint, ``Ruler.perform, ``ruler_step]
  Elab.Command.liftCoreM (checkDependencies (roots.map (fun n => (n, []))) {})
  logInfo m!"Verified the dependencies of {roots.length} foundations, proofs and constructions."
