import RelationalCrypto.Creation
import Mathlib.Algebra.Order.Archimedean.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Positivity

/-! The tolerance in §5.4 is supplied by creating two endpoints. The ordered
coordinate calculations below interpret interval localization on the represented
line. A midpoint query returns which closed half contains the target. -/

namespace RelationalCrypto.Bisection

/-- In two successive single-point extensions the older new point is `some none`
and the latest one is `none`. This works for every coherent ranking after creation. -/
theorem fresh_endpoints_positive {P : Type*} (C : Comparison (Option (Option P))) :
    C.lt (some none, some none) (some none, none) :=
  C.positive (by simp)

variable {K : Type*} [Field K] [LinearOrder K] [IsStrictOrderedRing K]

def half (left : K → Bool) (I : K × K) : K × K :=
  let mid := (I.1 + I.2) / 2
  if left mid then (I.1, mid) else (mid, I.2)

def bracket (left : K → Bool) (I : K × K) : ℕ → K × K
  | 0 => I
  | n+1 => half left (bracket left I n)

theorem width (left : K → Bool) (I : K × K) (n : ℕ) :
    (bracket left I n).2 - (bracket left I n).1 = (I.2 - I.1) / 2^n := by
  induction n with
  | zero => simp [bracket]
  | succ n ih =>
    have step (J : K × K) : (half left J).2 - (half left J).1 = (J.2 - J.1)/2 := by
      simp only [half]
      split <;> dsimp <;> ring
    rw [bracket, step, ih, pow_succ, div_div]

omit [IsStrictOrderedRing K] in
theorem contains (left : K → Bool) {x : K} (correct : ∀ m, left m = true ↔ x ≤ m)
    (I : K × K) (start : I.1 ≤ x ∧ x ≤ I.2) (n : ℕ) :
    (bracket left I n).1 ≤ x ∧ x ≤ (bracket left I n).2 := by
  induction n with
  | zero => exact start
  | succ n ih =>
    simp only [bracket, half]
    split
    next h => exact ⟨ih.1, (correct _).mp h⟩
    next h => exact ⟨(lt_of_not_ge (fun le => h ((correct _).mpr le))).le, ih.2⟩

omit [Field K] [IsStrictOrderedRing K] in
theorem increasing_query {T : K → K} (h : StrictMono T) (x m : K) :
    decide (T x ≤ T m) = true ↔ x ≤ m := by simp [h.le_iff_le]

omit [Field K] [IsStrictOrderedRing K] in
theorem decreasing_query {T : K → K} (h : StrictAnti T) (x m : K) :
    decide (T m ≤ T x) = true ↔ x ≤ m := by simp [h.le_iff_ge]

/-- Doubling a nonzero starting displacement eventually brackets either side
of the origin, including on an unbounded line. -/
theorem doubling_brackets [Archimedean K] (o x : K) {step : K} (hs : 0 < step) :
    ∃ n : ℕ, o - 2^n * step ≤ x ∧ x ≤ o + 2^n * step := by
  obtain ⟨n,hn⟩ := pow_unbounded_of_one_lt (|x-o| / step) (by norm_num : (1:K) < 2)
  have bound := (div_lt_iff₀ hs).mp hn
  exact ⟨n, by linarith [neg_abs_le (x-o)], by linarith [le_abs_self (x-o)]⟩

/-- One query per halving. W / 2ⁿ < δ is sufficient even when no query ever
hits the target. The positivity of the tolerance follows from its endpoints. -/
theorem localize [Archimedean K] (left : K → Bool) {x : K}
    (correct : ∀ m, left m = true ↔ x ≤ m) (I : K × K) (start : I.1 ≤ x ∧ x ≤ I.2)
    {u v : K} (endpoints : u ≠ v) :
    ∃ n : ℕ, (bracket left I n).1 ≤ x ∧ x ≤ (bracket left I n).2 ∧
      (bracket left I n).2 - (bracket left I n).1 < |u-v| := by
  have pos : 0 < |u-v| := abs_pos.mpr (sub_ne_zero.mpr endpoints)
  obtain ⟨n,hn⟩ := pow_unbounded_of_one_lt ((I.2 - I.1)/|u-v|) (by norm_num : (1:K) < 2)
  obtain ⟨lo,hi⟩ := contains left correct I start n
  refine ⟨n,lo,hi,?_⟩
  rw [width, div_lt_iff₀ (by positivity)]
  simpa [mul_comm] using (div_lt_iff₀ pos).mp hn

end RelationalCrypto.Bisection
