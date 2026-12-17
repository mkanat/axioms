import ReasonProblem.Diagrams.ClosingFreeLetters

/-! Replace any question of refuting an open condition by the existence of a
checked proof of a single closed sentence. No uniform selection of finite
parameter stacks is required. -/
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

variable {V : Type}

theorem bindSlots (s : Slots V) (p : Formula V) :
    ∃ t : Statement, (∀ a : Statement, Nonempty (Deduction (liftClosed a) p) →
      Nonempty (Deduction a t)) ∧ ∀ (a : Statement) (f : V → Sign),
        Nonempty (Deduction a t) → Nonempty (Deduction (liftClosed a) (rename p f)) := by
  induction s with
  | none =>
    refine ⟨p,?_,?_⟩
    · intro a d
      unfold liftClosed at d
      rw [straight a Empty.elim (fun i => i.elim)] at d
      exact d
    rintro a f ⟨d⟩
    obtain ⟨k⟩ := replay d f
    have e := sequential a id f Empty.elim (fun i => i.elim)
    rw [straight a id (fun _ => rfl)] at e
    rw [e] at k
    exact ⟨k⟩
  | @add W _ k =>
    obtain ⟨t,l,r⟩ := k (.all p)
    refine ⟨t,?_,?_⟩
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

theorem closedRefutation (c : Line) : ∃ t, Refutes assumptions c ↔ Confirms t := by
  obtain ⟨V,s,g,f,e⟩ := restrict c
  obtain ⟨t,l,r⟩ := bindSlots s (SetLanguage.deny (rename c g))
  refine ⟨t,?_⟩
  apply Iff.trans _ (verifiesZFC t).symm
  constructor
  · rintro ⟨a,k,⟨d⟩⟩
    obtain ⟨m⟩ := replay (Deduction.assumeThat d) g
    rw [rename,staysClosed] at m
    exact ⟨a,k,l a ⟨m⟩⟩
  rintro ⟨a,k,d⟩
  obtain ⟨m⟩ := r a f d
  change Deduction (liftClosed a) (SetLanguage.deny (rename (rename c g) f)) at m
  rw [e] at m
  exact ⟨a,k,⟨.applyTo (m.extra _) (.right .given)⟩⟩

def ProofCases := ∀ p, Confirms p ∨ ¬Confirms p

theorem refutationCases (g : ProofCases) (c : Line) :
    Refutes assumptions c ∨ ¬Refutes assumptions c :=
  let ⟨p,e⟩ := closedRefutation c
  (g p).imp e.mpr (not_congr e).mpr

end SetProof.Completion

end ReasonProblem.Diagrams.Reflection
