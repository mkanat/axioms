import ReasonProblem.Diagrams.AnExecutableClosingOperation

/-! Closing the letters preserves the refutation question in
both directions. Generalize a deduction over all slots, and on the return
trip instantiate them with the original names. -/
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

open Deduction
variable {V : Type}

theorem binds (s : Block V) (p : Formula V) :
    (∀ a : Statement, Nonempty (Deduction (liftClosed a) p) →
      Nonempty (Deduction a (bindAll s p))) ∧ ∀ (a : Statement) (f : V → Sign),
        Nonempty (Deduction a (bindAll s p)) → Nonempty (Deduction (liftClosed a) (rename p f)) := by
  induction s with
  | nil =>
    constructor
    · intro a d
      unfold liftClosed at d
      rw [straight a Empty.elim (fun i => i.elim)] at d
      exact d
    rintro a f ⟨d⟩
    have u : Deduction a p := d
    obtain ⟨k⟩ := replay u f
    have e := sequential a id f Empty.elim (fun i => i.elim)
    rw [straight a id (fun _ => rfl)] at e
    rw [e] at k
    exact ⟨k⟩
  | @more W _ k =>
    obtain ⟨l,r⟩ := k (.all p)
    constructor
    · rintro a ⟨d⟩
      apply l
      have g : liftClosed a = older (liftClosed (V := W) a) := (staysClosed a some).symm
      rw [g] at d
      exact ⟨.general d⟩
    intro a f h
    let g := fun i => f (some i)
    obtain ⟨d⟩ := r a g h
    have e : supply (rename p (liftVar g)) (f none) = rename p f :=
      sequential p _ _ _ (by rintro (_|i) <;> rfl)
    exact ⟨e ▸ Deduction.specialize (f none) d⟩

theorem refuses (c : Line) : Refutes assumptions c ↔ Confirms (rejection c) := by
  obtain ⟨l,r⟩ := binds (.more (letters c).slots) (SetLanguage.deny (rename c (variableAt c)))
  apply Iff.trans _ (verifiesZFC (rejection c)).symm
  constructor
  · rintro ⟨a,k,⟨d⟩⟩
    obtain ⟨m⟩ := replay (Deduction.assumeThat d) (variableAt c)
    rw [rename,staysClosed] at m
    exact ⟨a,k,l a ⟨m⟩⟩
  rintro ⟨a,k,d⟩
  obtain ⟨m⟩ := r a (letterAt c) d
  change Deduction (liftClosed a)
    (SetLanguage.deny (rename (rename c (variableAt c)) (letterAt c))) at m
  rw [restores] at m
  exact ⟨a,k,⟨.applyTo (m.extra _) (.right .given)⟩⟩

end SetProof.Completion.Revision

end ReasonProblem.Diagrams.Reflection
