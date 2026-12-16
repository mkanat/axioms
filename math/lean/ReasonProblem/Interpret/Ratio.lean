import ReasonProblem.Signed.Supremum
import ReasonProblem.Signed.Limit
import ReasonProblem.Cuts
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.FieldSimp

/-! External interpretation. Real numbers are a target here.
No direct proof imports this module. -/
namespace ReasonProblem.Interpret
noncomputable section
open Current CollectionOrderSyntax CollectionRatioSyntax

theorem le_numbers (a b : Count) : a ≤ₙ b ↔ standard a ≤ standard b := by
  constructor
  · rintro ⟨r,rfl⟩
    rw [standard_plus]
    exact Nat.le_add_right _ _
  intro h
  obtain ⟨n,e⟩ := Nat.exists_eq_add_of_le h
  exact ⟨standard.symm n,standard.injective (by rw [standard_plus,standard.apply_symm_apply,← e])⟩

theorem lt_numbers (a b : Count) : a <ₙ b ↔ standard a < standard b :=
  le_numbers (next a) b

def number (a : Ratio) : ℝ := (standard a.num : ℝ) / (standard a.den : ℝ)

theorem nonneg (a : Ratio) : 0 ≤ number a := by unfold number; positivity
theorem denominator (a : Ratio) : (0 : ℝ) < standard a.den := by
  rw [Ratio.den,standard_next]
  positivity

theorem le_ratio (a b : Ratio) : a ≤ᵣ b ↔ number a ≤ number b := by
  unfold Ratio.Le number
  rw [div_le_div_iff₀ (denominator _) (denominator _),le_numbers,standard_times,standard_times]
  norm_cast

theorem lt_ratio (a b : Ratio) : a <ᵣ b ↔ number a < number b := by
  unfold Ratio.Lt number
  rw [div_lt_div_iff₀ (denominator _) (denominator _),lt_numbers,standard_times,standard_times]
  norm_cast

theorem eq_ratio (a b : Ratio) : a ≃ᵣ b ↔ number a = number b :=
  (and_congr (le_ratio _ _) (le_ratio _ _)).trans le_antisymm_iff.symm

theorem whole (i : Count) : number (Ratio.whole i) = standard i := by
  change (standard i : ℝ) / (↑(1 : ℕ)) = _
  simp

theorem none : number Ratio.none = 0 := (whole zero).trans Nat.cast_zero
theorem one : number Ratio.one = 1 := (whole (next zero)).trans Nat.cast_one

theorem eps (n : Count) : number (Ratio.eps n) = 1 / ((standard n : ℝ) + 1) := by
  unfold number
  rw [Ratio.n_eps,Ratio.d_eps,standard_next,standard_next]
  change (↑(Nat.succ 0) : ℝ) / _ = _
  simp

theorem epsilon {r : ℝ} (h : 0 < r) : ∃ n, number (Ratio.eps n) < r := by
  obtain ⟨n,e⟩ := exists_nat_one_div_lt h
  exact ⟨standard.symm n,by rw [eps,standard.apply_symm_apply]; exact e⟩

theorem closed {u v : ℝ} (h : ∀ n, u ≤ v + number (Ratio.eps n)) : u ≤ v := by
  by_contra! lt
  obtain ⟨n,e⟩ := epsilon (sub_pos.mpr lt)
  linarith [h n]

theorem sum (a b : Ratio) : number (a +ᵣ b) = number a + number b := by
  have ha := denominator a
  have hb := denominator b
  unfold number
  rw [Ratio.n_add,Ratio.d_add,standard_plus,standard_times,standard_times,standard_times]
  push_cast
  field_simp

theorem product (a b : Ratio) : number (a *ᵣ b) = number a * number b := by
  unfold number
  rw [Ratio.n_mul,Ratio.d_mul,standard_times,standard_times]
  push_cast
  exact mul_div_mul_comm _ _ _ _

theorem all_ratios (q : ℚ) (h : 0 ≤ q) : ∃ a, number a = q := by
  let a : Ratio := ⟨standard.symm q.num.toNat,standard.symm (q.den-1)⟩
  have hd : standard a.den = q.den := by
    unfold Ratio.den
    rw [standard_next]
    exact congrArg Nat.succ (standard.apply_symm_apply _)
      |>.trans (Nat.succ_pred_eq_of_pos q.den_pos)
  have hn : standard a.num = q.num.toNat := standard.apply_symm_apply _
  refine ⟨a,?_⟩
  rw [number,hd,hn,Rat.cast_def]
  congr 1
  exact_mod_cast Int.toNat_of_nonneg (Rat.num_nonneg.mpr h)

end
end ReasonProblem.Interpret
