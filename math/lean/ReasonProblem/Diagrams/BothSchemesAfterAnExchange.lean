import ReasonProblem.Diagrams.PairsAfterAnExchange

/-! Translate the matrix with all parameters. The old scheme applies
to this formula with the exchanged input. Exchange the resulting set to
obtain the required new witness. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Target.Rearrangement
open FiniteProof Henkin SetProof

variable {U : Universe} [Fragment U]

namespace Exchange
variable (J : Exchange U)

variable {V : Type} {p : Formula V}

omit [Fragment U] in
theorem binaryFormula (q : Formula (Option (Option V))) (ρ : V → Obj U) :
    Relation (binary Equal J.inside q ρ) := by
  intro C f g u v
  apply J.express q (fun w => place (place ρ (f w)) (g w))
  rintro (_|(_|i))
  · exact v
  · exact u
  exact .param _

theorem separates (k : Closure (@Sep) p) (ρ : V → Obj U) :
    Holds Equal J.inside p ρ := by
  induction k with
  | bind _ ih => exact fun x => ih (place ρ x)
  | start t =>
    obtain ⟨q,rfl⟩ := t
    apply (separationAt q ρ).mpr
    have d : FormulaFor (fun x => Holds Equal J.inside q (place ρ x)) := by
      apply J.express (C := (base U).more) q (fun w => place ρ w.2)
      rintro (_|i)
      · exact .here _
      exact .param _
    intro a
    exact ⟨J.turn (cut (J.turn a) _ d),fun _ => J.back.trans cutAt⟩

omit [Fragment U] in
theorem replaces (h : Full U) (k : Closure (@Rep) p) (ρ : V → Obj U) :
    Holds Equal J.inside p ρ := by
  induction k with
  | bind _ ih => exact fun x => ih (place ρ x)
  | start t =>
    obtain ⟨q,rfl⟩ := t
    apply (replacementAt q ρ).mpr
    intro a s
    obtain ⟨b,e⟩ := h.replaces (J.binaryFormula q ρ) (J.turn a) s
    exact ⟨J.turn b,fun y => J.back.trans (e y)⟩

end Exchange

end Target.Rearrangement

end ReasonProblem.Diagrams.Reflection
