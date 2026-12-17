import ReasonProblem.Diagrams.FiniteLists

/-! At a decision keep the positive case when possible. Add a witness or
counterexample at the same time. This describes a deterministic relation on
formulas. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Approximation
open Henkin SetProof Target Coding Sign

variable {c d e p : Line} {n : Count}

def yes (c p : Line) :=
  let a := Formula.and c p
  match p with
  | .ex t => Formula.and a (plug t (fresh a t))
  | _ => a

def denied (c p : Line) :=
  let a := Formula.and c (no p)
  match p with
  | .all t => Formula.and a (no (plug t (fresh a t)))
  | _ => a

theorem yesStep (c p : Line) : Follows (yes c p) (.and c p) := by
  cases p <;> first | exact Follows.self _ | exact (Follows.self _).left

theorem noStep (c p : Line) : Follows (denied c p) (.and c (no p)) := by
  cases p <;> first | exact Follows.self _ | exact (Follows.self _).left

theorem yesOften (h : Often (.and c p)) : Often (yes c p) := by
  cases p with
  | ex => exact h.witness (Follows.self _).right
  | _ => exact h

theorem noOften (em : Space.ClassicalCases) (h : Often (.and c (no p))) :
    Often (denied c p) := by
  cases p with
  | all => exact h.counter em (Follows.self _).right
  | _ => exact h

def Decision (c p d : Line) :=
  (Often (.and c p) ∧ d = yes c p) ∨ (¬Often (.and c p) ∧ d = denied c p)

def Step (n : Count) (c d : Line) :=
  ((¬∃ p, address p = n) ∧ d = c) ∨ ∃ p, address p = n ∧ Decision c p d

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
  cases separate (i.trans j.symm)
  exact t.unique u

theorem Step.keeps (h : Step n c d) : Follows d c := by
  rcases h with ⟨_,rfl⟩|⟨p,_,⟨_,rfl⟩|⟨_,rfl⟩⟩
  · exact .self _
  · exact (yesStep _ _).left
  exact (noStep _ _).left

theorem Step.preserves (em : Space.ClassicalCases) (h : Step n c d) (k : Often c) : Often d := by
  rcases h with ⟨_,rfl⟩|⟨p,_,⟨t,rfl⟩|⟨t,rfl⟩⟩
  · exact k
  · exact yesOften t
  exact noOften em (k.negative em t)

theorem Step.atAddress (h : Step (address p) c d) : Decision c p d := by
  rcases h with ⟨t,_⟩|⟨q,j,g⟩
  · exact (t ⟨p,rfl⟩).elim
  cases separate j
  exact g

theorem Step.exists (em : Space.ClassicalCases) (c : Line) (n : Count) : ∃ d, Step n c d := by
  rcases em (∃ p, address p = n) with ⟨p,j⟩|h
  · rcases em (Often (.and c p)) with k|k
    · exact ⟨_,.inr ⟨p,j,.inl ⟨k,rfl⟩⟩⟩
    exact ⟨_,.inr ⟨p,j,.inr ⟨k,rfl⟩⟩⟩
  exact ⟨_,.inl ⟨h,rfl⟩⟩

end Approximation

end ReasonProblem.Diagrams.Reflection
