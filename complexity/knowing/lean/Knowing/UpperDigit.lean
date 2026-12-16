import Knowing.ProductWindow

/-! # Only three offsets are possible after moving the window -/

noncomputable section
namespace Knowing.Routing
open Finset
open scoped Classical

variable {R B H x : ℕ} [NeZero R]

theorem high_mod (x H R : ℕ) :
    H*(x%(R*R))/R%R = (H*x)/R%R := by
  rw [← Nat.mod_mul_right_div_self, Nat.mul_mod_mod,Nat.mod_mul_right_div_self]

theorem small_remainder (pos : 0 < B) (range_h : H < 2*R) (x : ℕ) :
    ∃ e : Fin 3, H*x/(B*R) = H*(x/B)/R + e.val := by
  have pR := NeZero.pos R
  have floor_le := Nat.mul_div_le x B
  have floor_lt := Nat.lt_mul_div_succ x pos
  have left : H*(x/B) ≤ H*x/B := by
    rw [Nat.le_div_iff_mul_le pos]
    nlinarith
  have right : H*x/B ≤ H*(x/B)+R*2 := by
    have lt : H*x/B < H*(x/B)+R*2 := by
      rw [Nat.div_lt_iff_lt_mul pos]
      have w := Nat.mul_le_mul_left H floor_lt.le
      have sm := Nat.mul_lt_mul_of_pos_right range_h pos
      nlinarith
    exact lt.le
  have a := Nat.div_le_div_right (c:=R) left
  have b := Nat.div_le_div_right (c:=R) right
  rw [Nat.add_mul_div_left _ _ pR] at b
  refine ⟨⟨H*x/B/R-H*(x/B)/R,by omega⟩,?_⟩
  rw [← Nat.div_div_eq_div_mul]
  exact (Nat.add_sub_of_le a).symm

def upperDigit (R H : ℕ) [NeZero R] (u : Fin (R*R)) : Fin R :=
  residue R (H*u.val/R)

def multBy (R H : ℕ) [NeZero R] (z : Fin R) := residue R (H*z.val)

def translateBy (z : Fin R) : Equiv.Perm (Fin (R*R)) :=
  Equiv.addRight (residue (R*R) (R*z.val))

theorem digit_of_product (pos : 0 < B) (range_h : H < 2*R) (x : ℕ) :
    ∃ e : Fin 3, residue R (H*x/(B*R)) =
      upperDigit R H (residue (R*R) (x/B)) + residue R e.val := by
  obtain ⟨e,eq⟩ := small_remainder pos range_h x
  refine ⟨e,Fin.ext ?_⟩
  change H*x/(B*R)%R = ((H*(x/B%(R*R))/R)%R + e.val%R)%R
  rw [high_mod,eq,Nat.add_mod]

theorem translated_digit (v z : Fin R) (b : Fin (R*R)) :
    upperDigit R (R+v.val) (translateBy z b) =
      upperDigit R (R+v.val) b + multBy R v.val z := by
  apply Fin.ext
  change (R+v.val)*((b.val + R*z.val%(R*R))%(R*R))/R%R =
    (((R+v.val)*b.val/R)%R+(v.val*z.val)%R)%R
  rw [Nat.add_mod_mod,high_mod,Nat.mul_add,mul_left_comm (R+v.val) R,
    Nat.add_mul_div_left _ _ (NeZero.pos R),Nat.mod_add_mod,Nat.add_mod_mod,
    Nat.add_mul R v.val z.val,← Nat.add_assoc,Nat.add_right_comm,Nat.add_mul_mod_self_left]

end Knowing.Routing
