import ReasonProblem.Diagrams.CheckingAndDeriving

/-! When mapping a deduction to a different collection of letters we may
identify two free letters. The new slot of a binder remains a new slot. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace SetProof.Completion
open Sign Henkin Check Coding FiniteProof

theorem sendOne {A B : Type 1} (h : Nonempty A) (f : A → B) : Nonempty B :=
  let ⟨x⟩ := h
  ⟨f x⟩

theorem sendBoth {A B C : Type 1} (h : Nonempty A) (f : A → B → C)
    (k : Nonempty B) : Nonempty C :=
  let ⟨x⟩ := h
  let ⟨y⟩ := k
  ⟨f x y⟩

variable {V W : Type} {h p : Formula V}

theorem replay (d : Deduction h p) (f : V → W) :
    Nonempty (Deduction (rename h f) (rename p f)) := by
  induction d generalizing W with
  | given => exact ⟨.given⟩
  | pass _ _ l r => exact sendBoth (l f) Deduction.pass (r f)
  | absurd _ k => exact sendOne (k f) Deduction.absurd
  | both _ _ l r => exact sendBoth (l f) Deduction.both (r f)
  | left _ k => exact sendOne (k f) Deduction.left
  | right _ k => exact sendOne (k f) Deduction.right
  | introL _ k => exact sendOne (k f) Deduction.introL
  | introR _ k => exact sendOne (k f) Deduction.introR
  | casesOf _ _ _ g l r =>
    obtain ⟨a⟩ := g f
    obtain ⟨b⟩ := l f
    obtain ⟨c⟩ := r f
    exact ⟨.casesOf a b c⟩
  | assumeThat _ k => exact sendOne (k f) Deduction.assumeThat
  | applyTo _ _ l r => exact sendBoth (l f) Deduction.applyTo (r f)
  | @more _ a b _ k =>
    unfold older
    rw [sequential a some f (fun i => f (some i)) (fun _ => rfl),
      sequential b some f (fun i => f (some i)) (fun _ => rfl)]
    exact k _
  | general _ k =>
    have a := k (liftVar f)
    rw [olderRename] at a
    exact sendOne a Deduction.general
  | @specialize _ _ x _ _ k =>
    rw [afterSupply]
    obtain ⟨d⟩ := k f
    exact ⟨.specialize _ d⟩
  | @exhibit _ _ x _ _ k =>
    have a := k f
    rw [afterSupply] at a
    exact sendOne a (Deduction.exhibit _)
  | useOne _ _ l r =>
    have a := r (liftVar f)
    rw [rename,olderRename,olderRename] at a
    exact sendBoth (l f) Deduction.useOne a
  | same => exact ⟨.same⟩
  | symm _ k => exact sendOne (k f) Deduction.symm
  | trans _ _ l r => exact sendBoth (l f) Deduction.trans (r f)
  | changeLeft _ _ l r => exact sendBoth (l f) Deduction.changeLeft (r f)
  | changeRight _ _ l r => exact sendBoth (l f) Deduction.changeRight (r f)

end SetProof.Completion

end ReasonProblem.Diagrams.Reflection
