import ReasonProblem.Diagrams.FiniteDecisions

/-! The logical clauses for a complete system of decisions. Both quantified
clauses use the fresh letters supplied while taking the decisions. Every
mandatory sentence is accepted, with empty positions renamed away. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Approximation
open Henkin SetProof Target Coding Sign

namespace Accept

variable {p q : Line} {b : Body}
  (em : Space.ClassicalCases) (s : Often start)

include em

theorem implies : Accept (.imp p q) ↔ (Accept p → Accept q) := by
  constructor
  · exact fun h k => (h.pair k).pass fun _ _ g => g.1 g.2
  intro h
  rcases complete em p with k|k
  · exact (h k).pass fun _ _ t _ => t
  exact k.pass fun _ _ t v => (t v).elim

theorem alternative : Accept (.or p q) ↔ (Accept p ∨ Accept q) := by
  constructor
  · intro h
    rcases complete em p with k|k
    · exact .inl k
    exact .inr ((h.pair k).pass fun _ _ g => Or.resolve_left g.1 g.2)
  rintro (h|h)
  · exact h.pass fun _ _ u => .inl u
  exact h.pass fun _ _ u => .inr u

include s

theorem bottom (k : Accept .bot) : False := by
  obtain ⟨_,_,_,_,h⟩ := k.often em s _ (.one .empty)
  exact h

theorem every : Accept (.all b) ↔ ∀ i, Accept (plug b i) := by
  constructor
  · intro k i
    exact k.pass fun _ ρ t => (plugged b ρ i).mpr (t _)
  intro h
  obtain ⟨c,t|t⟩ := point em (.all b)
  · exact t.pass (yesStep _ _).right
  have a : Accept (no (plug b (fresh (.and c (no (.all b))) b))) := (conjunction.mp t).2
  exact ((h _).contra em s a).elim

theorem someLetter : Accept (.ex b) ↔ ∃ i, Accept (plug b i) := by
  constructor
  · intro h
    obtain ⟨c,t|t⟩ := point em (.ex b)
    · exact ⟨fresh (.and c (.ex b)) b,(conjunction.mp t).2⟩
    exact (h.contra em s (t.pass (noStep _ _).right)).elim
  rintro ⟨i,t⟩
  exact t.pass fun _ ρ h => ⟨ρ i,(plugged b ρ i).mp h⟩

theorem mandatory {a : Formula Empty} (k : Tested a) : Accept (rename a Empty.elim) := by
  rcases complete em (rename a Empty.elim) with t|t
  · exact t
  obtain ⟨U,P,ρ,u,v⟩ := t.often em s _ (.one k)
  exact (v ((renamed Equal Mem a _ ρ Empty.elim (fun i => i.elim)).mpr u)).elim

omit em s in
theorem valid {a : Formula Empty} (k : ∀ U, TrueIn U a) : Accept (rename a Empty.elim) :=
  firstLine.pass fun U ρ _ => (renamed Equal Mem a _ ρ Empty.elim
    (fun i => i.elim)).mpr (k U)

end Accept

end Approximation

end ReasonProblem.Diagrams.Reflection
