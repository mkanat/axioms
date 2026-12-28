import Mathlib.Analysis.SpecialFunctions.Pow.Asymptotics
import Mathlib.Data.Nat.Log
import Mathlib.Tactic.FieldSimp

/-! The counting identities and the Law of Increasing Inference. -/

namespace Inference.Growth

open Filter Topology

def questions (n : ℕ) := n * (n-1).choose 2

theorem total (n : ℕ) : questions n = n*(n-1)*(n-2)/2 := by
  have h : 2 * questions n = n*(n-1)*(n-2) := by
    rw [questions, ← Nat.mul_assoc, Nat.mul_comm 2 n, Nat.mul_assoc,
      Nat.two_mul_choose_two, Nat.sub_sub, Nat.mul_assoc]
  omega

theorem line_count (k : ℕ) : questions (k+2) = k*(k+1)*(k+2)/2 := by
  rw [total, show k+2-1 = k+1 by omega, Nat.add_sub_cancel]
  congr 1
  ring

theorem less_than_twice {n : ℕ} (h : 4 ≤ n) : n*(n-2) < 2 * (n.choose 2 - 1) := by
  have eq : n*(n-2) + n = n*(n-1) := by
    rw [← Nat.mul_succ, show (n-2).succ = n-1 by omega]
  have := Nat.two_mul_choose_two n
  omega

theorem proportions {x d : ℝ} (h : 2 < x) :
    let q := x*(x-1)*(x-2)/2
    (x*(x-1)/2 - 1)/q = (x+1)/(x*(x-1)) ∧
    x*(x-2)/q = 2/(x-1) ∧
    x*(x-1)*d/q = 2*d/(x-2) ∧
    (x-1)/q = 2/(x*(x-2)) ∧
    (x-2)/q = 2/(x*(x-1)) := by
  have hx : 0 < x := by linarith
  have h1 : 0 < x-1 := by linarith
  have h2 : 0 < x-2 := by linarith
  dsimp
  refine ⟨?_,?_,?_,?_,?_⟩ <;> field_simp
  ring

/-- The ceiling costs less than one extra level. -/
theorem depth_bound (n : ℕ) (hn : 3 ≤ n) :
    (Nat.clog 2 (n-1) : ℝ) ≤ 1 + Real.log n / Real.log 2 := by
  have pos := Nat.clog_pos (by decide : 1 < 2) (show 1 < n-1 by omega)
  have h : (2 : ℝ)^(Nat.clog 2 (n-1)).pred ≤ n := by
    exact_mod_cast (Nat.pow_pred_clog_lt_self 2 (show 1 < n-1 by omega)).le.trans
      (Nat.sub_le _ _)
  have bound := Real.log_le_log (by positivity) h
  rw [Real.log_pow,Nat.pred_eq_sub_one,Nat.cast_pred pos] at bound
  rw [← sub_le_iff_le_add', le_div_iff₀ (Real.log_pos (by norm_num))]
  exact bound

noncomputable def adaptive (n : ℕ) := 2 * (Nat.clog 2 (n-1) : ℝ) / (n-2 : ℝ)

theorem adaptive_limit : Tendsto adaptive atTop (𝓝 0) := by
  have cast : Tendsto (fun n : ℕ => (n : ℝ)) atTop atTop := tendsto_natCast_atTop_atTop
  have a := tendsto_inv_atTop_zero.comp cast
  have b := Real.isLittleO_log_id_atTop.tendsto_div_nhds_zero.comp cast
  have upper : Tendsto (fun n : ℕ =>
      6 * ((n : ℝ)⁻¹ + Real.log n / n / Real.log 2)) atTop (𝓝 0) := by
    simpa [Function.comp_def] using (a.add (b.div_const (Real.log 2))).const_mul 6
  apply tendsto_of_tendsto_of_tendsto_of_le_of_le' tendsto_const_nhds upper
  · filter_upwards [eventually_ge_atTop 3] with n hn
    have h : (3 : ℝ) ≤ n := by exact_mod_cast hn
    unfold adaptive
    exact div_nonneg (by positivity) (by linarith)
  filter_upwards [eventually_ge_atTop 3] with n hn
  have h : (3 : ℝ) ≤ n := by exact_mod_cast hn
  have hp : (0 : ℝ) < n := by linarith
  calc
    adaptive n ≤ 2 * (Nat.clog 2 (n-1) : ℝ) / (n/3 : ℝ) :=
      div_le_div_of_nonneg_left (by positivity) (by positivity) (by linarith)
    _ ≤ 2 * (1 + Real.log n / Real.log 2) / (n/3 : ℝ) :=
      div_le_div_of_nonneg_right (by linarith [depth_bound n hn]) (by positivity)
    _ = _ := by ring

/-- All three description fractions are bounded by 4/n eventually. -/
theorem description_limit (f : ℕ → ℝ)
    (formula : ∀ n : ℕ, 4 ≤ n →
      f n = ((n : ℝ)+1)/(n*(n-1 : ℝ)) ∨ f n = 2/(n-1 : ℝ) ∨
      f n = 2/((n : ℝ)*(n-2))) : Tendsto f atTop (𝓝 0) := by
  have h : Tendsto (fun n : ℕ => (4 : ℝ) / n) atTop (𝓝 0) := by
    simpa [Function.comp_def,div_eq_mul_inv] using
      (tendsto_inv_atTop_zero.comp (tendsto_natCast_atTop_atTop (R := ℝ))).const_mul 4
  have bounds : ∀ᶠ n in atTop, 0 ≤ f n ∧ f n ≤ (4 : ℝ) / n := by
    filter_upwards [eventually_ge_atTop 4] with n hn
    have h4 : (4 : ℝ) ≤ n := by exact_mod_cast hn
    have h0 : (0 : ℝ) < n := by linarith
    have h1 : 0 < (n : ℝ)-1 := by linarith
    have h2 : 0 < (n : ℝ)-2 := by linarith
    rcases formula n hn with eq | eq | eq <;> rw [eq] <;>
      constructor <;> first | positivity | (field_simp; linarith)
  exact tendsto_of_tendsto_of_tendsto_of_le_of_le' tendsto_const_nhds h
    (bounds.mono fun _ p => p.1) (bounds.mono fun _ p => p.2)

end Inference.Growth
