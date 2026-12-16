import Knowing.VectorList

/-!
# Listing unique values of a polynomial-time verifier

The witnesses are arbitrary sets of positions. An accepted witness
determines an output, possibly shared by many other accepted witnesses.
The required list is only constrained when exactly one output occurs.
-/

noncomputable section
namespace Knowing
open Blocks Fast Finset Batch
open scoped Classical

def ListsOutputs : Prop :=
  ∀ {I : Type} {e : I → Word} {T U : I → Type}
    [∀ i, Code (T i)] [∀ i, Fintype (T i)] [∀ i, Code (U i)] [∀ i, Fintype (U i)],
    Small e T → Small e U →
    ∀ (v : ∀ i, Finset (U i) → Bool) (f : ∀ i, Finset (U i) → Finset (T i)),
    Point e v → Point e f →
    ∃ L : ∀ i, Finset (Finset (T i)), E e L ∧ ∀ i y,
      (∀ a, (∃ w, v i w = true ∧ f i w = a) ↔ a = y) → y ∈ L i

theorem ListsProjections.outputs (h : ListsProjections) : ListsOutputs := by
  intro I e T U _ _ _ _ d s v f valid read
  let S := fun i a => ∃ w, v i w = true ∧ f i w = a
  let A := fun i => T i → Bool
  let B := fun x : Sigma A => Finset (U x.1)
  have verify := ((valid.up A).up B).eval (inner _ _)
  have out := ((read.up A).up B).eval (inner _ _)
  have score := out.parity (f:=fun x => x.1.2) (((inner e A).up B).over _ |>.apply (item _ _))
  have dom : Small (extra e A) (fun x => U x.1) := s.sets.up A
  have np := dom.guess (f:=fun x w => v x.1 w = true ∧ parity (f x.1 w) x.2 = true)
    (verify.test.and score.test)
  refine h d S (np.iff fun x => ?_)
  constructor
  · rintro ⟨w,ok,yes⟩
    exact ⟨_,⟨w,ok,rfl⟩,yes⟩
  rintro ⟨_,⟨w,ok,rfl⟩,yes⟩
  exact ⟨w,ok,yes⟩

end Knowing
