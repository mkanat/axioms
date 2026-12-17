import ReasonProblem.Diagrams.Formulas
import ReasonProblem.Possibility.Predicates

/-! Each quantified variable can range over one lawful system on the
same three labels. The last comparison is deliberately separate: Lean
can select representatives by classical choice. The diagram proofs do
not have this rule. -/
namespace ReasonProblem.SetInterpretation
open Diagrams MembershipSyntax StabilitySearch
noncomputable section

def reader : Diagrams.Reader World := ⟨Possibility.look,premise⟩

theorem full : reader.Full := by
  intro P
  obtain ⟨s,a,_,t⟩ := Possibility.realizes_all P
  exact ⟨s,a,t⟩

abbrev Code := {s // reader.domain s}
def name : Code → Diagrams.Name := Reader.value full

theorem represented (a : Diagrams.Name) : ∃ s, name s ≈ᵈ a :=
  Reader.covers full a

theorem set_language {V : Type} (p : Formula V) (ρ : V → Code) :
    reader.models p ρ ↔ Holds Same Member p (fun i => name (ρ i)) :=
  reader.truth full p ρ _ fun _ => .refl _

theorem sentence (p : Formula Empty) :
    reader.models p Empty.elim ↔ Holds Same Member p Empty.elim :=
  reader.truth full p _ _ fun i => i.elim

theorem missing_subset (s : Code) :
    ∃ t : Code, Includes (name t) omega ∧ ¬reader.member t.val s.val := by
  obtain ⟨t,h⟩ := represented (missing (name s))
  refine ⟨t,fun x k => (escape _).1 x (h.right k),fun m => (escape (name s)).2 ?_⟩
  exact h.left ((Reader.member_iff full t s).mp m)

theorem every_predicate (P : Current.Count → Prop) :
    ∃ t : Code, Includes (name t) omega ∧ ∀ n, ordinal n ∈ᵈ name t ↔ P n := by
  obtain ⟨t,h⟩ := represented (segment P)
  refine ⟨t,?_,fun n => (member_congr (.refl _) h).trans (in_segment _ _)⟩
  intro x m
  obtain ⟨i,_,e⟩ := (assembled _ _ _).mp (h.right m)
  exact (in_omega _).mpr ⟨i,e⟩

theorem functions (a : Diagrams.Name) (nonempty : ∀ x, x ∈ᵈ a → InhabitedByMember x) :
    ∃ g, FunctionOn a g ∧ ∀ x y, Relates g x y → y ∈ᵈ x :=
  Diagrams.choice (Reader.classical_logic full) a nonempty

/-- Ambient comparison only. The last argument is the premise of
single-valuedness. The stronger ambient selector does not need it. -/
theorem ambient_replacement : Replacement := by
  apply all_iff.mpr
  intro P S _ total _
  have row (i) : ∃ a, P i → S i a := by
    by_cases h : P i
    · obtain ⟨a,p⟩ := total i h
      exact ⟨a,fun _ => p⟩
    exact ⟨empty,fun t => (h t).elim⟩
  exact ⟨fun i => Classical.choose (row i),fun i => Classical.choose_spec (row i)⟩

end
end ReasonProblem.SetInterpretation
