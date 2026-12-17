import ReasonProblem.Diagrams.ObjectProof

/-! Soundness of each deduction, including the two directions of the last-step
rule. A soundness theorem is separate from a proof object. No deduction takes
soundness as a premise. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace FiniteProof
open Sign

variable {V : Type} {b : Book} {p q : Claim V} {mode : Bool}

theorem evalTwo (ρ : Env V) (x y : Sign) (p : Claim (Option V))
    (t : Expr (Option (Option V))) :
    Eval b (place (place ρ x) y) (toTwo p t) ↔
    Eval b (place ρ (read (place (place ρ x) y) t)) p := by
  apply eval_sub
  rintro (_|_)
  · rfl
  rfl

theorem deriveAll (ρ : Env V) (r : Claim (Option V)) (u : Eval b ρ p)
    (initial : Eval b ρ (put r blank))
    (next : ∀ δ, Eval b δ (stepPremise p r) →
      Eval b δ (toTwo r (.pair (up head) head))) : Eval b ρ (.any r) := by
  intro z
  induction z with
  | tip => exact (eval_put b ρ r blank).mp initial
  | fork x y l h =>
    apply (evalTwo ρ x y r (.pair (up head) head)).mp
    apply next
    refine ⟨(eval_raise b _ _ _).mpr ((eval_raise b _ _ _).mpr u),?_,?_⟩
    · exact (evalTwo ρ x y r (up head)).mpr l
    exact (evalTwo ρ x y r head).mpr h

theorem Proof.sound (d : Proof b mode p q) (ρ : Env V) (h : Eval b ρ p) : Eval b ρ q := by
  induction d with
  | given => exact h
  | pass _ _ l r => exact r ρ (l ρ h)
  | contradiction _ g => exact False.elim (g ρ h)
  | both _ _ l r => exact ⟨l ρ h,r ρ h⟩
  | left _ k => exact (k ρ h).1
  | right _ k => exact (k ρ h).2
  | first _ g => exact Or.inl (g ρ h)
  | second _ g => exact Or.inr (g ρ h)
  | split _ _ _ f l r => exact Or.elim (f ρ h) (fun k => l ρ ⟨h,k⟩) (fun k => r ρ ⟨h,k⟩)
  | assumeThat _ g => exact fun k => g ρ ⟨h,k⟩
  | applyTo _ _ f x => exact f ρ h (x ρ h)
  | generalize _ g => exact fun x => g (place ρ x) ((eval_raise b ρ x _).mpr h)
  | specialize t _ g => exact (eval_put b ρ _ t).mpr (g ρ h _)
  | exhibit t _ g => exact ⟨_,(eval_put b ρ _ t).mp (g ρ h)⟩
  | useWitness _ _ g k =>
    obtain ⟨x,u⟩ := g ρ h
    exact (eval_raise b ρ x _).mp (k _ ⟨(eval_raise b ρ x _).mpr h,u⟩)
  | substitute σ _ g =>
    have a (i) : read ρ (σ i) = read ρ (σ i) := rfl
    exact (eval_sub b a _).mpr (g _ ((eval_sub b a _).mp h))
  | same => exact rfl
  | reverse _ g => exact Eq.symm (g ρ h)
  | trans _ _ l r => exact Eq.trans (l ρ h) (r ρ h)
  | @rewriteAt _ _ f t u _ _ l r =>
    have e : read ρ t = read ρ u := l ρ h
    exact (eval_put b ρ f u).mpr (e ▸ (eval_put b ρ f t).mp (r ρ h))
  | pair _ _ l r => exact congrArg₂ fork (l ρ h) (r ρ h)
  | unpair _ g => exact Raw.parts (g ρ h)
  | apart _ g => exact Raw.apart _ _ (g ρ h)
  | literal => exact rfl
  | inspect t _ g => exact (reads_last b _ t).mpr (g ρ h)
  | finish t _ g => exact (reads_last b _ t).mp (g ρ h)
  | build r _ _ _ i k => exact deriveAll ρ r h (i ρ h) k

theorem certified {r : Claim Empty} (d : TheoremOf b mode r) :
    Eval b Empty.elim r :=
  Proof.sound d Empty.elim id

theorem consistent : ¬Nonempty (TheoremOf b mode .ff) :=
  fun ⟨d⟩ => certified d

end FiniteProof

end ReasonProblem.Diagrams.Reflection
