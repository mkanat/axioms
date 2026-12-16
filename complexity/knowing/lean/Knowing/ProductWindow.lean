import Knowing.ProductFibers
import Knowing.GapRotate

/-! # The borrow entering a window and the effect of an incomplete shift -/

noncomputable section
namespace Knowing.Routing
open Finset
open scoped Classical

variable {m j : ℕ}

def window (j m x : ℕ) := x / 2^j % 2^m

def digitWord (m x : ℕ) (i : Fin m) := x.testBit i.val

theorem word_of_window (j m x : ℕ) (i : Fin m) :
    digitWord m (window j m x) i = x.testBit (i.val+j) := by
  simp [digitWord,window,Nat.testBit_div_two_pow,i.isLt]

theorem number_unique {a b : ℕ} (ha : a < 2^m) (hb : b < 2^m)
    (e : digitWord m a = digitWord m b) : a = b := by
  apply Nat.eq_of_testBit_eq
  intro i
  by_cases lo : i < m
  · exact congrFun e ⟨i,lo⟩
  have le := Nat.pow_le_pow_right (show 0 < 2 by decide) (le_of_not_gt lo)
  rw [Nat.testBit_lt_two_pow (ha.trans_le le),Nat.testBit_lt_two_pow (hb.trans_le le)]

theorem visible_bits [NeZero m] (s : Fin m) (j x : ℕ) :
    mismatch (move (rot s) (digitWord m (window j m x)))
      (digitWord m (window j m (2^s.val * x))) ≤ s.val := by
  unfold mismatch
  conv_rhs => rw [← card_range s.val]
  apply card_le_card_of_injOn Fin.val _ Fin.val_injective.injOn
  intro i hi
  apply mem_range.mpr
  by_contra! g
  let k : Fin m := ⟨i.val-s.val,by omega⟩
  have to_i : rot s k = i := by
    apply Fin.ext
    change (i.val-s.val+s.val)%m = i.val
    rw [Nat.sub_add_cancel g,Nat.mod_eq_of_lt i.isLt]
  apply (mem_filter.mp hi).2
  unfold move
  rw [show (rot s).symm i = k by rw [← to_i,Equiv.symm_apply_apply],
    word_of_window,word_of_window,Nat.testBit_two_pow_mul]
  have l : i.val+j ≥ s.val := by omega
  rw [decide_eq_true l,Bool.true_and,show i.val+j-s.val = k.val+j by unfold k; simp; omega]

def difference (m a c : ℕ) (e : Bool) :=
  (a + 2^m - (c+e.toNat)) % (2^m)

theorem one_borrow (m j x u : ℕ) :
    ∃ e : Bool, difference m (window j m (x+u)) (window j m x) e = window j m u := by
  have h1 : x/2^j + u/2^j ≤ (x+u)/2^j := Nat.div_add_div_le_add_div
  have h2 := Nat.add_div_le_div_add_div_add_one x u (2^j)
  have h : ∃ e : Bool, (x+u)/2^j = x/2^j+u/2^j+e.toNat := by
    rcases eq_or_lt_of_le h1 with e|l
    · exact ⟨false,by simpa using e.symm⟩
    · exact ⟨true,by simp; omega⟩
  obtain ⟨e,he⟩ := h
  refine ⟨e,?_⟩
  let a := (x+u)/2^j
  let c := x/2^j
  let R := 2^m
  have ce : c%R + e.toNat ≤ R := by
    have l := Nat.mod_lt c (Nat.two_pow_pos m)
    have le : e.toNat ≤ 1 := by cases e <;> decide
    change c%R < R at l
    omega
  have rem : a%R + R - (c%R + e.toNat) ≡ u/2^j [MOD R] := by
    apply Nat.ModEq.add_left_cancel' (c%R + e.toNat)
    rw [Nat.add_sub_of_le (by omega : c%R+e.toNat ≤ a%R + R)]
    change (a%R+R)%R = (c%R+e.toNat+u/2^j)%R
    rw [Nat.add_mod_right,Nat.mod_mod,Nat.add_assoc,Nat.mod_add_mod,← Nat.add_assoc]
    unfold a c
    rw [he,add_right_comm]
  exact rem

end Knowing.Routing
