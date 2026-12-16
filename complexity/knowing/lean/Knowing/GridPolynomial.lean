import Knowing.GridCheck

/-! # Verifying polynomial values with a small number of roles -/

noncomputable section
namespace Knowing.Packing
open Finset Inversions
open scoped Classical

variable {I F : Type} [Field F] {L J B D : ℕ}
  (pos : I ↪ Fin J × Fin B) (block : Fin D ↪ Fin L × Fin B) (point : I → F)

def evaluate (P : Fin D → F) (i : I) : F := ∑ j, P j * point i ^ j.val

def chunk (l : Fin L) (w : Fin B → F) (i : I) : F :=
  ∑ j : Fin D, if (block j).1 = l then w (block j).2 * point i ^ j.val else 0

theorem chunk_sum (w : Fin L → Fin B → F) (i : I) :
    ∑ l, chunk block point l (w l) i = evaluate point (fun j => w (block j).1 (block j).2) i := by
  unfold chunk
  rw [sum_comm]
  simp [evaluate]

abbrev GridLabel (F : Type) (B : ℕ) := Label (Fin B → F) F B

def polynomial : Verifier I F (Place L J) (GridLabel F B) :=
  grid pos (chunk block point)

theorem polynomial_iff (lpos : 0 < L) (jpos : 0 < J) (a : I → F) :
    (polynomial pos block point).accept a ↔ ∃ P : Fin D → F, evaluate point P = a := by
  rw [polynomial,grid_iff _ _ lpos jpos]
  constructor
  · rintro ⟨w,h⟩
    exact ⟨fun j => w (block j).1 (block j).2,funext fun i => by rw [← chunk_sum,h]⟩
  rintro ⟨P,rfl⟩
  let w (l : Fin L) (b : Fin B) := Function.extend block P (fun _ => 0) (l,b)
  have eq : (fun j => w (block j).1 (block j).2) = P :=
    funext fun j => block.injective.extend_apply _ _ j
  exact ⟨w,fun i => by rw [chunk_sum,eq]⟩

end Knowing.Packing
