import Knowing.TileRecover
import Mathlib.Data.Fin.Tuple.Basic

/-! # Number of independent instances and number of vertices -/

noncomputable section
namespace Knowing.Packing
open Finset Inversions
open scoped Classical

open Fintype

variable {n k s b A t r v : ℕ} {I Y J Z X : Type}

def splitSlots (r : ℕ) (e : Y ≃ Color v) : Slots (r+v) (Color r) Y where
  row := fun x j => x (Fin.castAdd v j)
  slot := ⟨fun p => Fin.append p.1 (e p.2), by
    rintro ⟨i,a⟩ ⟨j,c⟩ h
    dsimp only at h
    apply Prod.ext
    · funext f
      simpa using congrFun h (Fin.castAdd v f)
    apply e.injective
    funext f
    simpa using congrFun h (Fin.natAdd r f)⟩
  perm := fun p => Equiv.addRight (fun j => tone p.1.val (Fin.castAdd v j))
  left := fun i a => funext (Fin.append_left i (e a))
  right := fun p i a => by
    funext j
    exact congrArg (fun x => x + tone p.1.val (Fin.castAdd v j)) (Fin.append_left i (e a) j)

def span (t : ℕ) := (2^t)^t

theorem capacity (t A : ℕ) :
    (A * span t)^2 ≤ 4 * 2^t * card (Blocks t (Fin A)) := by
  unfold Blocks
  rw [card_prod,card_prod,Fintype.card_fin]
  rw [mul_pow]
  have d : span t ^ 2 ≤ 4 * card (Tile t) * 2^t := by
    simpa only [points,span] using density t
  exact (Nat.mul_le_mul_left _ d).trans_eq (by ring)

theorem block_count (fit : 4 * 2^t * 2^b ≤ (A * span t)^2) :
    2^b ≤ card (Blocks t (Fin A)) :=
  le_of_mul_le_mul_left (fit.trans (capacity t A)) (by positivity)

theorem board_size [Fintype I] [Fintype Y] [Fintype J] [Fintype Z] (A t : ℕ) :
    card (Vertices t (Fin A) I Y J Z) ≤
    2*A*span t + card I * (span t)^2 * card Y + card J * card Z := by
  have h : card (Tile t) ≤ (span t)^2 := by simpa only [points,span] using tile_limit t
  have use := Nat.mul_le_mul_left (card I) (Nat.mul_le_mul_right (card Y) h)
  simp only [Vertices,Four,Side,card_sum,card_prod,Fintype.card_fin,points,← show span t = (2^t)^t from rfl]
  unfold Tile at use
  rw [card_prod] at use
  linarith only [use]

theorem reduce [Fintype I] [Fintype Y] [Fintype J] [Fintype Z] [Nonempty I]
    {B : Set (Signal X)} (d : Slots t I Y) (h : Verifier I Y J Z)
    (ask : I → Y → Signal X) (bits : ∀ i a, ask i a ∈ B) (positive : 0 < A)
    (roles : 3*card I + card J ≤ k)
    (room : 2*A*span t + card I * (span t)^2 * card Y + card J * card Z ≤ n-k)
    (fit : k ≤ n) :
    embeds n k (bundle (Blocks t (Fin A)) B) (copies (Blocks t (Fin A)) (h.test ask)) := by
  have : NeZero A := ⟨positive.ne'⟩
  refine transfer (fun p => .inl ⟨p,rfl⟩) (role d) (board d h ask)
    (regular d h ask) (fun _ _ _ e => e.1) (legal d h ask bits) (board_iff d h ask) ?_ ?_
  · simp only [Roles,Four,card_sum]
    omega
  have le := (board_size (I:=I) (Y:=Y) (J:=J) (Z:=Z) A t).trans room
  omega

end Knowing.Packing
