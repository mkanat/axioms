import ReasonProblem.Diagrams.PlansForProofQuestions

/-! Each answered question eventually keeps its answer.
A tree is finite, so the needed case splits on proof existence give an
actual sufficient file. With no case hypothesis the same existence is
available under double negation. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace SetProof.Completion.Revision
open Sign Check Coding Space Approximation
open Henkin (Block)
open FiniteProof hiding no

universe u v
variable {X : Type u} {Y : Type v}

namespace Plan

variable {a : Plan X} {P : X → Prop} {p : Statement} {t : Bool → Plan X} {x : X}

theorem positive (k : Confirms p) (s : (t true).Settles x) : (ask p t).Settles x := by
  obtain ⟨w,e⟩ := k
  obtain ⟨b,v⟩ := s
  refine ⟨fork w b,fun d h => ?_⟩
  have u : Found p d = true := found.mpr ⟨_,h _ (.here _ _),e⟩
  rw [run,u]
  exact v d (fun _ g => h _ (.more _ g))

theorem negative (k : ¬Confirms p) (s : (t false).Settles x) : (ask p t).Settles x := by
  obtain ⟨b,v⟩ := s
  refine ⟨b,fun d h => ?_⟩
  rw [run,absent k]
  exact v d h

theorem Valid.eventually (h : a.Valid P) (g : ProofCases) : ∃ x, a.Settles x ∧ P x := by
  induction a with
  | leaf x => exact ⟨x,⟨tip,fun _ _ => rfl⟩,h⟩
  | ask p _ ih =>
    rcases g p with k|k
    · obtain ⟨x,s,v⟩ := ih true (h.1 k)
      exact ⟨x,positive k s,v⟩
    obtain ⟨x,s,v⟩ := ih false (h.2 k)
    exact ⟨x,negative k s,v⟩

theorem Valid.cover (h : a.Valid P) : Cover False (∃ x, a.Settles x ∧ P x) := by
  induction a with
  | leaf x => exact .give ⟨x,⟨tip,fun _ _ => rfl⟩,h⟩
  | ask p _ ih =>
    apply (Cover.alternative False (Confirms p)).bind
    rintro (k|k)
    · exact (ih true (h.1 k)).map fun ⟨x,s,v⟩ => ⟨x,positive k s,v⟩
    exact (ih false (h.2 k)).map fun ⟨x,s,v⟩ => ⟨x,negative k s,v⟩

theorem Settles.sound (s : a.Settles x) (h : a.Valid P) : Cover False (P x) :=
  h.cover.map fun ⟨_,k,v⟩ => s.unique k ▸ v

end Plan

end SetProof.Completion.Revision

end ReasonProblem.Diagrams.Reflection
