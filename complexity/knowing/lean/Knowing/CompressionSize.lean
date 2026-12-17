import Knowing.CollisionCover
import CslibFrontier.Foundations.Data.BitString.ShortWords

/-! # From variable-length bit bounds to collisions -/

noncomputable section
namespace Knowing.Compression
open Finset
open scoped Classical

open Blocks Fast Batch Cslib.BitString

variable {f : Encoder} {t : ℕ}

theorem collision_of_range (g : Masks t → Word) {s : Finset Word}
    (sub : ∀ x, g x ∈ s) (small : s.card < 2^t) : ¬ Function.Injective g := by
  intro inj
  have size := card_le_card (show univ.image g ⊆ s by
    intro y h
    obtain ⟨x,_,rfl⟩ := mem_image.mp h
    exact sub x)
  rw [card_image_of_injective _ inj,card_univ] at size
  simp only [Masks,Fintype.card_fun,Fintype.card_bool,Fintype.card_fin] at size
  exact (Nat.not_lt_of_le size) small

theorem collision_of_length (g : Masks t → Word) (short : ∀ x, (g x).length < t) :
    ¬ Function.Injective g := by
  cases t with
  | zero => exact False.elim (Nat.not_lt_zero _ (short fun _ => false))
  | succ n =>
    exact collision_of_range g
      (fun x => mem_shortWords.mpr (Nat.le_of_lt_succ (short x))) (card_shortWords_lt n)

theorem collision_of_list {S : Set Word}
    (short : ∀ l : List Word, l.length = t → (∀ x ∈ l, x ∈ S) → (f l).length < t)
    (u : Fin (t+1) → Word) (inside : ∀ i, u i ∈ S) :
    ¬ Function.Injective (folded f u) := by
  apply collision_of_length
  intro x
  apply short _ List.length_ofFn
  intro a ha
  obtain ⟨i,rfl⟩ := List.mem_ofFn.mp ha
  unfold select
  split <;> exact inside _

end Knowing.Compression
