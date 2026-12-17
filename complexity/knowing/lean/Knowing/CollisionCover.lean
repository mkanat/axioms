import Knowing.CollisionArray
import Mathlib.Combinatorics.Pigeonhole

/-! # A class cover needed only on negative instances -/

noncomputable section
namespace Knowing.Compression
open Finset
open scoped Classical

open Blocks Fast Batch

variable {X : Type} {m k n : ℕ} {D : Word → Bool} {R : Related} {f : Encoder}

/-- The sets in this cover may overlap. No algorithm to find them,
choose an arity, or certify their properties is needed. -/
def Cover (D : Word → Bool) (R : Related) (f : Encoder) (n k m : ℕ) :=
  ∃ C : Finset (Set Word), C.card ≤ k ∧
    (∀ x : Word, x.length ≤ n → D x = false → ∃ S ∈ C, x ∈ S) ∧
    ∀ S ∈ C, (∀ a ∈ S, ∀ c ∈ S, R (a,c) = true) ∧
      ∃ t ≤ m+1, ∀ u : Fin (t+1) → Word, (∀ i, u i ∈ S) →
        ¬ Function.Injective (folded f u)

def Covered (D : Word → Bool) (R : Related) (f : Encoder) :=
  ∃ k m, Sized unary k ∧ Sized unary m ∧ ∀ n, Cover D R f n (k n) (m n)

theorem Cover.accepts [Fintype X] (cover : Cover D R f n k m)
    (many : k*(m+1) < Fintype.card X) {q : X → Word}
    (le : ∀ i, (q i).length ≤ n) (no : ∀ i, D (q i) = false) :
    ∃ w : Evidence X m, Pass q R f w := by
  obtain ⟨C,count,hit,prop⟩ := cover
  choose key mem inside using fun i => hit (q i) (le i) (no i)
  have room : C.card * (m+1) < (univ : Finset X).card := by
    rw [card_univ]
    exact (Nat.mul_le_mul_right _ count).trans_lt many
  obtain ⟨S,inC,large⟩ := exists_lt_card_fiber_of_mul_lt_card_of_maps_to
    (f:=key) (fun i _ => mem i) room
  obtain ⟨links,t,bound,collision⟩ := prop S inC
  let Y := {i : X | key i = S}.toFinset
  have card : Fintype.card (Fin (t+1)) ≤ Fintype.card ↥Y := by
    have h : m+1 < Y.card := by simpa [Y,Set.toFinset_ofPred] using large
    rw [Fintype.card_fin,Fintype.card_coe]
    omega
  obtain ⟨e⟩ := Function.Embedding.nonempty_of_card_le card
  let u := fun i => (e i).val
  have same (i) : q (u i) ∈ S := by
    have h : key (u i) = S := by simpa [u,Y] using (e i).property
    exact h ▸ inside (u i)
  have inj : Function.Injective u := fun _ _ h => e.injective (Subtype.ext h)
  exact from_cube bound inj (fun i j => links _ (same i) _ (same j))
    (collision _ same)

theorem Cover.mono {k' m' : ℕ} (h : Cover D R f n k m) (hk : k ≤ k') (hm : m ≤ m') :
    Cover D R f n k' m' := by
  obtain ⟨C,size,hit,all⟩ := h
  refine ⟨C,size.trans hk,hit,fun S hS => ?_⟩
  obtain ⟨links,t,bound,ok⟩ := all S hS
  exact ⟨links,t,bound.trans (Nat.succ_le_succ hm),ok⟩

end Knowing.Compression
