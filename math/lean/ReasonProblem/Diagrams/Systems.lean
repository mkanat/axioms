import ReasonProblem.Diagrams.Formulas

/-! Transfer along a specified reader. We keep predicate representation
explicit throughout. A reply is a proposition and no instruction converts
arbitrary propositions to booleans. -/
namespace ReasonProblem.Diagrams.Reader
open MembershipSyntax
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

variable {S : Type} {reader : Reader S} (full : reader.Full)
abbrev Code (r : Reader S) := {s // r.domain s}

theorem represented (a : Name) : ∃ s, value full s ≈ᵈ a :=
  Reader.covers full a

theorem set_language {V : Type} (p : Formula V) (ρ : V → reader.Code) :
    reader.models p ρ ↔ Holds Same Member p (fun i => value full (ρ i)) :=
  reader.truth full p ρ _ fun _ => .refl _

include full in
theorem sentence (p : Formula Empty) :
    reader.models p Empty.elim ↔ Holds Same Member p Empty.elim :=
  reader.truth full p _ _ fun i => i.elim

theorem missing_subset (s : reader.Code) :
    ∃ t : reader.Code, Includes (value full t) omega ∧ ¬reader.member t.val s.val := by
  obtain ⟨t,h⟩ := represented full (missing (value full s))
  refine ⟨t,fun x k => (escape _).1 x (h.right k),fun m => (escape (value full s)).2 ?_⟩
  exact h.left ((Reader.member_iff full t s).mp m)

theorem every_predicate (P : Current.Count → Prop) :
    ∃ t : reader.Code, Includes (value full t) omega ∧ ∀ n, ordinal n ∈ᵈ value full t ↔ P n := by
  obtain ⟨t,h⟩ := represented full (segment P)
  refine ⟨t,?_,fun n => (member_congr (.refl _) h).trans (in_segment _ _)⟩
  intro x m
  obtain ⟨i,_,e⟩ := (assembled _ _ _).mp (h.right m)
  exact (in_omega _).mpr ⟨i,e⟩

end ReasonProblem.Diagrams.Reader
