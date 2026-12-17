import ReasonProblem.Diagrams.WitnessSlot

/-! A deterministic relation for deciding a line and supplying a counterexample
to any denied universal line. The case parameter acts only in the existence
proof in the metatheory. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Henkin
open Sign

variable {c d e p : Line} {n : Count}

def refusal (c p : Line) : Line :=
  let a := Sentence.and c (neg p)
  match p with
  | .allN t => .and a (neg (applyN t (reserve a p)))
  | .allP t => .and a (neg (applyP t (reserve a p)))
  | _ => a

theorem refuseStep (c p : Line) : Consequence (refusal c p) (.and c (neg p)) := by
  cases p <;> first | exact Consequence.self _ | exact Consequence.both _ _

theorem refusePossible (h : Possible c) (k : ¬Possible (.and c p)) : Possible (refusal c p) := by
  have g := h.rejection k
  cases p with
  | allN => exact possibleN g (Consequence.self _).right
  | allP => exact possibleP g (Consequence.self _).right
  | _ => exact g

def Decision (c p d : Line) :=
  (Possible (.and c p) ∧ d = .and c p) ∨ (¬Possible (.and c p) ∧ d = refusal c p)

def Step (n : Count) (c d : Line) :=
  ((¬∃ p, index p = n) ∧ d = c) ∨ ∃ p, index p = n ∧ Decision c p d

theorem Decision.unique (h : Decision c p d) (k : Decision c p e) : d = e := by
  rcases h with ⟨a,t⟩|⟨a,t⟩ <;> rcases k with ⟨b,u⟩|⟨b,u⟩
  · exact t.trans u.symm
  · exact (b a).elim
  · exact (a b).elim
  exact t.trans u.symm

theorem Step.unique (h : Step n c d) (k : Step n c e) : d = e := by
  rcases h with ⟨a,t⟩|⟨p,i,t⟩ <;> rcases k with ⟨b,u⟩|⟨q,j,u⟩
  · exact t.trans u.symm
  · exact (a ⟨q,j⟩).elim
  · exact (b ⟨p,i⟩).elim
  cases unambiguous (i.trans j.symm)
  exact t.unique u

theorem Step.keeps (h : Step n c d) : Consequence d c := by
  rcases h with ⟨_,rfl⟩|⟨p,_,⟨_,rfl⟩|⟨_,rfl⟩⟩
  · exact .self _
  · exact .both _ _
  exact (refuseStep _ _).left

theorem Step.preserves (h : Step n c d) (k : Possible c) : Possible d := by
  rcases h with ⟨_,rfl⟩|⟨p,_,⟨t,rfl⟩|⟨t,rfl⟩⟩
  · exact k
  · exact t
  exact refusePossible k t

theorem Step.atIndex (h : Step (index p) c d) : Decision c p d := by
  rcases h with ⟨t,_⟩|⟨q,j,g⟩
  · exact (t ⟨p,rfl⟩).elim
  cases unambiguous j
  exact g

theorem Step.exists (em : Space.ClassicalCases) (c : Line) (n : Count) : ∃ d, Step n c d := by
  rcases em (∃ p, index p = n) with ⟨p,j⟩|h
  · rcases em (Possible (.and c p)) with k|k
    · exact ⟨_,.inr ⟨p,j,.inl ⟨k,rfl⟩⟩⟩
    exact ⟨_,.inr ⟨p,j,.inr ⟨k,rfl⟩⟩⟩
  exact ⟨_,.inl ⟨h,rfl⟩⟩

end Henkin

end ReasonProblem.Diagrams.Reflection
