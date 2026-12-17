import ReasonProblem.Diagrams.RelativeNegation

/-! Test the positive case against finite refutations. Keep it if refutations
yield the designated conclusion. If a refutation is supplied, keep the negative
case. A conflict between these alternatives already gives the conclusion. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace SetProof.Completion
open Sign Check Coding
open FiniteProof hiding no

open Approximation

structure Task where
  premises : Statement → Prop
  target : Statement
  result : Prop

namespace Task

variable (T : Task) {c d e p : Line} {s : Sign}

def Ready := Basis T.premises ∧ (proofFrom T.premises T.target → T.result)

def Safe (c : Line) := Refutes T.premises c → T.result

theorem first (h : T.Ready) : T.Safe (begins T.target) := fun k => h.2 (discharge h.1 k)

def Pick (c p d : Line) :=
  (T.Safe (.and c p) ∧ d = yes c p) ∨ (Refutes T.premises (.and c p) ∧ d = denied c p)

def Code (s : Sign) (p : Line) := code p id = s

def Process (s : Sign) (c d : Line) :=
  (((∃ p, Code s p) → T.result) ∧ d = c) ∨ ∃ p, Code s p ∧ T.Pick c p d

variable {T}

theorem same {p q : Line} (u : Code s p) (v : Code s q) : p = q :=
  distinct (f := id) (fun _ _ e => e) p q (Eq.trans u (Eq.symm v))

theorem Pick.unique (a : T.Pick c p d) (b : T.Pick c p e) : d = e ∨ T.result := by
  rcases a with ⟨h,m⟩|⟨h,m⟩ <;> rcases b with ⟨k,n⟩|⟨k,n⟩
  · exact .inl (m.trans n.symm)
  · exact .inr (h k)
  · exact .inr (k h)
  exact .inl (m.trans n.symm)

theorem Process.unique (a : T.Process s c d) (b : T.Process s c e) : d = e ∨ T.result := by
  rcases a with ⟨h,m⟩|⟨p,h,m⟩ <;> rcases b with ⟨k,n⟩|⟨q,k,n⟩
  · exact .inl (m.trans n.symm)
  · exact .inr (h ⟨q,k⟩)
  · exact .inr (k ⟨p,h⟩)
  cases same h k
  exact m.unique n

theorem Process.safe (a : T.Process s c d) (b : Basis T.premises) (h : T.Safe c) :
    T.Safe d := by
  rcases a with ⟨_,rfl⟩|⟨p,_,⟨m,rfl⟩|⟨n,rfl⟩⟩
  · exact h
  · exact fun t => m (forYes t)
  exact fun t => h (bothFail n (forNo b t))

theorem positive (c p : Line) : Nonempty (Deduction (yes c p) (.and c p)) := by
  cases p with
  | ex => exact ⟨.left .given⟩
  | _ => exact ⟨.given⟩

theorem negative (c p : Line) : Nonempty (Deduction (denied c p) (.and c (no p))) := by
  cases p with
  | all => exact ⟨.left .given⟩
  | _ => exact ⟨.given⟩

theorem Process.keeps (h : T.Process s c d) : Nonempty (Deduction d c) := by
  rcases h with ⟨_,rfl⟩|⟨p,_,⟨_,rfl⟩|⟨_,rfl⟩⟩
  · exact ⟨.given⟩
  · exact sendOne (positive c p) Deduction.left
  exact sendOne (negative c p) Deduction.left

theorem process (T : Task) (s : Sign) (c : Line) :
    Cover T.result (∃ d, T.Process s c d) := by
  apply (Cover.alternative T.result (∃ p, Code s p)).bind
  rintro (⟨p,k⟩|f)
  · apply (Cover.alternative T.result (Refutes T.premises (.and c p))).map
    rintro (h|h)
    · exact ⟨_,.inr ⟨p,k,.inr ⟨h,rfl⟩⟩⟩
    exact ⟨_,.inr ⟨p,k,.inl ⟨h,rfl⟩⟩⟩
  exact .give ⟨c,.inl ⟨f,rfl⟩⟩

end Task

end SetProof.Completion

end ReasonProblem.Diagrams.Reflection
