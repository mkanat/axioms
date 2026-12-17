import Knowing.OppositeRows
import Knowing.BirthdaySearch
import Knowing.BlockRank

/-! # Finding an actual two-row refutation by the square-array experiment -/

noncomputable section
namespace Knowing.RowSearch
open Finset
open scoped Classical

open Advice
variable {J I A D : Type} [Fintype J] [Nonempty J] [Fintype I] [Fintype A]

/-- Only these two rows are used. The entries are their equation indices. -/
def small_proof (oracle : (D → Bool) × I → A) (g : (D → Bool) → Bool)
    (x z : D → Bool) (y : Option D) :=
  refutes (fun i : Bool => blocks oracle (if i then x else z))
    (fun i : Bool => rhs g y (if i then x else z)) (2^(Fintype.card I+1)-1)

omit [Fintype A] in
theorem collision_proof (oracle : (D → Bool) × I → A) (g : (D → Bool) → Bool)
    (pos : 0 < Fintype.card I) {x z : D → Bool} (diff : x ≠ z)
    (same : ∀ i, oracle (x,i) = oracle (z,i)) : ∃ y, small_proof oracle g x z y := by
  obtain ⟨y,ne⟩ := somewhere g diff
  have pair : blocks oracle x = blocks oracle z := by
    unfold blocks
    exact image_congr fun i _ => by rw [same]
  refine ⟨y,?_⟩
  let f := fun i : Bool => blocks oracle (if i then x else z)
  let b := fun i : Bool => rhs g y (if i then x else z)
  have size : (f true).card = Fintype.card I := size_blocks oracle x
  have result := opposite (S:=f) (b:=b) (x:=true) (y:=false) pair ne (size.symm ▸ pos)
  rw [size] at result
  exact result

theorem find_short (oracle : (D → Bool) × I → A) (g : (D → Bool) → Bool)
    (pos : 0 < Fintype.card I) (rows : J × J ↪ (D → Bool))
    (dense : 8*(Fintype.card A)^Fintype.card I ≤ Fintype.card J * Fintype.card J) :
    Fintype.card (J × (J → J × J)) ≤ 4 * count (fun p : J × (J → J × J) =>
      ∃ x ∈ draw p.1 p.2, ∃ z ∈ draw p.1 p.2, ∃ y, small_proof oracle g (rows x) (rows z) y) := by
  let tuple := fun (x : J × J) (i : I) => oracle (rows x,i)
  apply le_trans (birthday tuple (by rwa [Fintype.card_fun]))
  apply Nat.mul_le_mul_left
  apply count_mono
  rintro p ⟨x,m,z,n,diff,same⟩
  exact ⟨x,m,z,n,collision_proof oracle g pos (rows.injective.ne diff) (congrFun same)⟩

end Knowing.RowSearch
