import Bisect

/-! Reverse phase arithmetic and dominance for the GCD measurement. -/
namespace GCDBisect

theorem down_mod (s i x : ℕ) (bound : x < 2^i*s) :
    down s i x = x%s := by
  induction i generalizing x with
  | zero =>
    rw [pow_zero,one_mul] at bound
    rw [down,Nat.mod_eq_of_lt bound]
  | succ i ih =>
    rw [pow_succ,mul_right_comm] at bound
    rw [down]
    split
    next eq => rw [eq,Nat.mul_mod_left]
    next ne =>
      split
      next h => exact ih x h
      next h =>
        rw [ih (x - 2^i*s) (by omega)]
        have e := Nat.add_mul_mod_self_right (x-2^i*s) (2^i) s
        rw [Nat.sub_add_cancel (show 2^i*s ≤ x by omega)] at e;exact e.symm

theorem offset_mod {s b i : ℕ} (pos : 0<s) (low : 2^i*s<b) (hi : b≤2*(2^i*s))
    (nz : down s i (2*(2^i*s)-b) ≠ 0) :
    down s i (2*(2^i*s)-b) + b%s = s := by
  rw [down_mod s i _ (by omega)] at nz ⊢
  have a := Nat.mod_lt b pos
  have c := Nat.mod_lt (2*(2^i*s)-b) pos
  have e := Nat.add_mod (2*(2^i*s)-b) b s
  rw [Nat.sub_add_cancel hi,← mul_assoc,Nat.mul_mod_left] at e
  have d := Nat.dvd_of_mod_eq_zero e.symm
  obtain ⟨k,h⟩ := d
  rw [mul_assoc 2] at h
  rcases lt_trichotomy k 1 with l|l|l
  · rw [show k=0 by omega,mul_zero] at h;omega
  · rwa [l,mul_one] at h
  · nlinarith

/-- Every nonterminal long preimage is at least this large. -/
theorem predecessor {s b i : ℕ} (pos : 0<s) (low : 2^i*s<b) (hi : b≤2*(2^i*s))
    (nz : down s i (2*(2^i*s)-b) ≠ 0) :
    let d := down s i (2*(2^i*s)-b)
    2^i*s+min d (s-d) ≤ b := by
  have e := offset_mod pos low hi nz
  have f := Nat.mod_add_div b s
  have g : 2^i ≤ b/s := (Nat.le_div_iff_mul_le pos).mpr low.le
  have h := Nat.mul_le_mul_left s g
  dsimp
  rw [mul_comm s (2^i)] at h
  omega

/-- The minimal long predecessor maps back to the desired sorted arms. -/
theorem back {x y : ℕ} (pos : 0<x) (order : x≤y) (i : ℕ) :
    let s := x+y
    let b := 2^i*s+x
    let d := down s i (2*(2^i*s)-b)
    2^i*s<b ∧ b<2*(2^i*s) ∧ d=y ∧ s-d=x := by
  let s := x+y
  have one : 1 ≤ (2:ℕ)^i := Nat.one_le_pow _ _ (by decide)
  have at_least := Nat.mul_le_mul_right s one
  change 1*s ≤ 2^i*s at at_least
  have xs : x<s := by unfold s;omega
  have ys : y<s := by unfold s;omega
  have xy : x+y=s := rfl
  have eq : 2*(2^i*s)-(2^i*s+x) = y+(2^i-1)*s := by
    rw [Nat.sub_mul,one_mul];omega
  change 2^i*s<2^i*s+x ∧ 2^i*s+x<2*(2^i*s) ∧
    down s i (2*(2^i*s)-(2^i*s+x)) = y ∧ s-down s i (2*(2^i*s)-(2^i*s+x))=x
  rw [down_mod s i _ (by omega),eq,Nat.add_mul_mod_self_right,Nat.mod_eq_of_lt ys]
  omega

theorem dominance {x y a b : ℕ} (small : x≤a) (large : y≤b) (i : ℕ) :
    y≤b ∧ x+y≤a+b ∧ 2^i*(x+y)+x ≤ 2^i*(a+b)+a := by
  exact ⟨large,Nat.add_le_add small large,Nat.add_le_add
    (Nat.mul_le_mul_left _ (Nat.add_le_add small large)) small⟩

end GCDBisect
