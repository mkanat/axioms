import Knowing.GraphMessages

/-! # The exact whole-bit limits on one hundred vertices -/

noncomputable section
namespace Knowing.Unnamed
open Finset
open scoped Classical

abbrev Hundred := Fin 100

theorem shape_bounds :
    2^4425 < Fintype.card (Shape Hundred) ∧ Fintype.card (Shape Hundred) < 2^4426 := by
  have lo := lower_bound Hundred
  have hi := upper_bound Hundred (b:=24) (Q:=1024) (by simp [Hundred]) (by decide)
    (by rw [Fintype.card_fin]; decide)
  have n : Fintype.card Hundred = 100 := Fintype.card_fin 100
  have m : Nat.choose 100 2 = 4950 := by have := Nat.two_mul_choose_two 100; omega
  rw [n,m] at lo hi
  constructor
  · exact Nat.lt_of_mul_lt_mul_right
      ((show 2^4425 * Nat.factorial 100 < 2^4950 by decide +kernel).trans_le lo)
  have z : 1024 * (Fintype.card (Shape Hundred) * Nat.factorial 100) <
      1024 * (2^4426 * Nat.factorial 100) :=
    hi.trans_lt (by decide +kernel)
  exact Nat.lt_of_mul_lt_mul_right (Nat.lt_of_mul_lt_mul_left z)

theorem exact_message : carries Hundred 4425 ∧ ¬carries Hundred 4426 := by
  rw [carries_iff,carries_iff]
  exact ⟨shape_bounds.1.le,not_le.mpr shape_bounds.2⟩

theorem exact_storage : stores Hundred 4426 ∧ ¬stores Hundred 4425 := by
  rw [stores_iff,stores_iff]
  exact ⟨shape_bounds.2.le,not_le.mpr shape_bounds.1⟩

end Knowing.Unnamed
