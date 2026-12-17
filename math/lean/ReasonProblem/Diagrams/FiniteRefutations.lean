import ReasonProblem.Diagrams.FreshRenaming

/-! The background source supplies a witness to nonemptiness and explicitly
written classical instances. A refutation of the initial denial yields a finite
deduction of the requested sentence. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace SetProof.Completion
open Sign Check Coding FiniteProof

open Approximation

structure Basis (F : Statement → Prop) : Prop where
  live : ∃ t : Formula (Option Empty), F (.ex t)
  cases : ∀ {q}, Closure (@Middle) q → F q

theorem zfcBasis : Basis assumptions :=
  ⟨⟨_,.inl (.tested .empty)⟩,fun g => .inr g⟩

variable {V : Type} {h p : Formula V} {F : Statement → Prop} {a : Statement}

def removeDouble (d : Deduction h (splitOn p))
    (k : Deduction (.and h (SetLanguage.deny p)) .bot) : Deduction h p :=
  .casesOf d (.right .given) (.absurd k)

def Refutes (F : Statement → Prop) (c : Line) :=
  ∃ a, Part F a ∧ Nonempty (Deduction (.and (liftClosed a) c) .bot)

def begins (p : Statement) : Line := no (liftClosed p)

theorem lower (p : Statement) {W : Type} (f : W → Option Empty) :
    rename (liftClosed p) f = older p := sequential p Empty.elim f _ (fun i => i.elim)

theorem discharge (b : Basis F) (h : Refutes F (begins a)) : proofFrom F a := by
  obtain ⟨q,l,⟨d⟩⟩ := h
  obtain ⟨t,g⟩ := b.live
  have m : F (splitOn a) := b.cases (.start ⟨a,rfl⟩)
  let f : Sign → Option Empty := fun _ => none
  obtain ⟨k⟩ := replay d f
  unfold begins Approximation.no at k
  rw [rename,rename,rename,lower,lower] at k
  refine ⟨_,.together (.together l (.one g)) (.one m),⟨?_⟩⟩
  apply removeDouble (.right .given)
  apply Deduction.useOne (.right (.left (.left .given)))
  exact .pass (.both (.left (.left (.left (.left .given)))) (.right (.left .given))) k

theorem reversal (h : proofFrom F a) : Refutes F (begins a) := by
  obtain ⟨q,l,⟨d⟩⟩ := h
  obtain ⟨k⟩ := replay d (Empty.elim : Empty → Sign)
  exact ⟨q,l,⟨.applyTo (.right .given) (.pass (.left .given) k)⟩⟩

theorem refutation (b : Basis F) (p : Statement) :
    Refutes F (begins p) ↔ proofFrom F p := ⟨discharge b,reversal⟩

end SetProof.Completion

end ReasonProblem.Diagrams.Reflection
