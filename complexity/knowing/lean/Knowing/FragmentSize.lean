import Knowing.CoverClique

/-! # Number of vertices needed to read all the alphabet symbols -/

noncomputable section
namespace Knowing.Packing.Split
open Finset Inversions
open scoped Classical

open Fintype
variable {v A n k : ℕ} {I J X : Type} [Fintype I] [Fintype J]

def radix (v : ℕ) := 2^((v+1)/2)

theorem radix_bound (S : Finset (Fin v)) (le : S.card ≤ (v+1)/2) :
    card (Fragment S) ≤ radix v := by
  unfold Fragment radix Bit
  rw [card_fun,card_coe,ZMod.card]
  exact Nat.pow_le_pow_right (by decide) le

theorem vertex_count (S : Finset (Fin v)) (eq : S.card = v/2) (A : ℕ) :
    card (Cover S (Fin A) I J) ≤ 2 * A * card I * radix v + 4 * card J := by
  have l := radix_bound S (by omega)
  have r := radix_bound (Sᶜ : Finset (Fin v)) (by
    rw [Finset.card_compl,Fintype.card_fin]
    omega)
  have chip : card Chip = 4 := by simp [Chip,Bit,ZMod.card]
  unfold Cover
  rw [card_sum,card_sum,card_prod J,chip,card_prod,card_prod,card_prod,card_prod,Fintype.card_fin]
  have left := Nat.mul_le_mul_left (A * card I) l
  have right := Nat.mul_le_mul_left (A * card I) r
  linarith only [left,right]

theorem fragment_pack [Nonempty I] {B : Set (Signal X)}
    (a : Net (Port I v) J) (ask : I → Color v → Signal X) (bits : ∀ i q, ask i q ∈ B)
    (pos : 0 < A) (roles : 2 * card I + card J ≤ k)
    (room : 2 * A * card I * radix v + 4 * card J ≤ n-k) (fit : k ≤ n) :
    embeds n k (bundle (Fin A × Fin A) B) (copies (Fin A × Fin A) (test a ask)) := by
  have : NeZero A := ⟨pos.ne'⟩
  obtain ⟨S,_,eq⟩ := exists_subset_card_eq
    (show v/2 ≤ (univ : Finset (Fin v)).card by simp; omega)
  refine transfer (fun p => .inl ⟨p,rfl⟩) (partOf S) (graph S a ask)
    (graph_simple S a ask) (fun _ _ _ h => h.1) (graph_wire S a ask bits)
    (fun _ => ⟨recover a ask S,complete S a ask⟩) ?_ ?_
  · simp only [Parts,card_sum]
    omega
  have fitAll := (vertex_count (I:=I) (J:=J) S eq A).trans room
  omega

end Knowing.Packing.Split
