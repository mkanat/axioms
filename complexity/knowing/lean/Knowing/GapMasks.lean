import Knowing.Destinations

/-! # Translation of a code into an arbitrary set of accepted inputs -/

noncomputable section
namespace Knowing.Routing
open Finset
open scoped Classical

variable {I N : Type}

def toggle (x y : N → Bool) : N → Bool := fun i => xor (x i) (y i)

def rekey (y : N → Bool) : Equiv.Perm (N → Bool) where
  toFun x := toggle x y
  invFun x := toggle x y
  left_inv x := by funext i; simp [toggle]
  right_inv x := by funext i; simp [toggle]

def accepted [Fintype N] (C : Finset (I → Bool)) (E : (I → Bool) → N → Bool)
    (Y : Finset (N → Bool)) (a : N → Bool) :=
  C.filter fun u => toggle a (E u) ∈ Y

theorem average [Fintype N] (C : Finset (I → Bool))
    (E : (I → Bool) → N → Bool) (Y : Finset (N → Bool)) :
    ∑ a, (accepted C E Y a).card = C.card * Y.card := by
  simp only [accepted,card_filter]
  rw [sum_comm]
  have h (x : I → Bool) :
      ∑ a, (if toggle a (E x) ∈ Y then 1 else 0 : ℕ) = Y.card := by
    refine (Fintype.sum_equiv (rekey (E x)) _
      (fun z => if z ∈ Y then 1 else 0) (fun _ => rfl)).trans ?_
    rw [← card_filter,filter_mem_eq_inter,univ_inter]
  calc
    _ = ∑ _x ∈ C, Y.card := sum_congr rfl fun x _ => h x
    _ = _ := by simp

/-- The mask may be specific to a setting. It need not be found efficiently. -/
theorem retain [Fintype N] {C : Finset (I → Bool)}
    (E : (I → Bool) → N → Bool) {Y : Finset (N → Bool)} {J : ℕ}
    (dense : Fintype.card (N → Bool) * J ≤ C.card * Y.card) :
    ∃ a, J ≤ (accepted C E Y a).card := by
  obtain ⟨a,_,best⟩ := exists_max_image univ
    (fun a => (accepted C E Y a).card) univ_nonempty
  refine ⟨a,le_of_mul_le_mul_left ?_ (Fintype.card_pos (α := N → Bool))⟩
  refine dense.trans ?_
  rw [← average C E Y]
  simpa using sum_le_card_nsmul univ _ _ best

def move (π : Equiv.Perm N) (x : N → Bool) (i : N) := x (π.symm i)

def mismatch [Fintype N] (x y : N → Bool) :=
  (univ.filter fun i => x i ≠ y i).card

theorem same_distance [Fintype N] (π : Equiv.Perm N) (a x y : N → Bool) :
    mismatch (move π (toggle a x)) (move π (toggle a y)) = mismatch x y := by
  simp only [mismatch,card_filter]
  apply Fintype.sum_equiv π.symm
  intro i
  simp [move,toggle]

end Knowing.Routing
