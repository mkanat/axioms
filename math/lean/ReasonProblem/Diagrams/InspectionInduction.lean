import ReasonProblem.Diagrams.InspectionEquality

/-! The induction rule of the proof book holds because the row assigned to a
predicate letter is a set in the interpretation. Induct with the formula for
membership in that one set. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Target

namespace Carrier
variable {U : Universe} [Fragment U] {K : Carrier U}

open Raw Raw.Build
variable {ρ δ x y : Obj U}

theorem firstValue (l : ρ ∈ᵛ K.names) (t : x ∈ᵛ K.signs) :
    K.val (K.addN ρ x) (letter (nil : K.Token)).val ≈ᵛ x :=
  (letterV (bindIn l t) nil).trans (K.head t ρ)

theorem secondValue (l : ρ ∈ᵛ K.names) (t : x ∈ᵛ K.signs) (u : y ∈ᵛ K.signs) :
    K.val (K.addN (K.addN ρ x) y) (letter (after (nil : K.Token))).val ≈ᵛ x :=
  (letterV (bindIn (bindIn l t) u) (after nil)).trans
    ((tail (bindIn l t) y K.blank K.blank).trans (K.head t ρ))

theorem generated (l : ρ ∈ᵛ K.names) (r : δ ∈ᵛ K.rows) (i : K.Token) :
    K.Check (inductiveTest i) ρ δ := by
  apply (arrowH l r).mpr
  intro start
  apply (arrowH l r).mpr
  intro step
  have base : empty ∈ᵛ pull δ i.val := ((bitH l r).mp start).left (quoteV l nil)
  have next : ∀ a b, a ∈ᵛ K.signs → b ∈ᵛ K.signs →
      a ∈ᵛ pull δ i.val → b ∈ᵛ pull δ i.val → K.bracket a b ∈ᵛ pull δ i.val := by
    intro a b h k u v
    have s := bindIn l h
    have w := bindIn s k
    have g := (eachH s r).mp ((eachH l r).mp step a h) b k
    have p := secondValue l h k
    have q := firstValue s k
    have c := (arrowH w r).mp g ((bitH w r).mpr (u.left p.symm))
    have d := (arrowH w r).mp c ((bitH w r).mpr (v.left q.symm))
    exact ((bitH w r).mp d).left ((pairV w _ _).trans (K.bracketEq p q))
  apply (eachH l r).mpr
  intro t h
  apply (bitH (bindIn l h) r).mpr
  have f : FormulaFor (fun x => x ∈ᵛ pull δ i.val) := (Term.here _).mem (.param _)
  exact (K.induction f base next t h).left (firstValue l h).symm

end Carrier

end Target

end ReasonProblem.Diagrams.Reflection
