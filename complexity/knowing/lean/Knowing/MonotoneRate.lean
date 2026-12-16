import Knowing.Amplify
import Mathlib.Analysis.Complex.ExponentialBounds

/-! # Quantifying the loss in the amplification step -/

noncomputable section
namespace Knowing.Split
open Real

private theorem factorial_exp {m n : ℕ} (h : m ≤ n) : (m.factorial : ℝ) ≤ exp (n^2) := by
  have e : (n:ℝ) ≤ exp n := by linarith [add_one_le_exp n]
  calc
    _ ≤ ((n^n:ℕ) : ℝ) := Nat.cast_le.mpr ((Nat.factorial_le h).trans (Nat.factorial_le_pow n))
    _ = (n:ℝ)^n := Nat.cast_pow n n
    _ ≤ exp (n:ℝ)^n := pow_le_pow_left₀ (Nat.cast_nonneg _) e n
    _ = _ := by rw [← exp_times,sq]

theorem enough_copies {m n r : ℕ} {δ : ℝ} (h : m ≤ n) (hd : δ ≤ 1)
    (big : (n:ℝ)^2 + 1 ≤ r*δ) : (m.factorial : ℝ) * (1-δ)^r < 1 := by
  have step : 1-δ ≤ exp (-δ) := by linarith [add_one_le_exp (-δ)]
  refine lt_of_le_of_lt (mul_le_mul (factorial_exp h)
    (pow_le_pow_left₀ (sub_nonneg.mpr hd) step r) (by positivity) (exp_pos _).le) ?_
  rw [← exp_times, ← exp_add, exp_lt_one_iff]
  linarith

/-- A numerical lower bound for full monotone matching on this finite type. -/
def MinimumSize (V : Type) [DecidableEq V] (L : ℝ) :=
  ∀ s : ℕ, (s:ℝ) < L → Hard V s

def overheadRatio (n s : ℕ) (L : ℝ) := ((n:ℝ)^2 + 2) * (s+1:ℝ) / L

theorem sparse_monotone {V : Type} [DecidableEq V] [Fintype V] {n : ℕ} (hn : Fintype.card V ≤ n)
    {L : ℝ} (hl : 0 < L) (hard : MinimumSize V L) (s : ℕ) :
    Density V s (overheadRatio n s L) := by
  let δ := overheadRatio n s L
  have pos : 0 < δ := by unfold δ overheadRatio; positivity
  by_cases d : δ ≤ 1
  case neg =>
    intro a _ _ _
    have h : (1:ℝ) ≤ δ := (lt_of_not_ge d).le
    have h' := mul_le_mul_of_nonneg_right h (Nat.cast_nonneg (α := ℝ) (Fintype.card (Equiv.Perm V)))
    change hits a ≤ δ * _
    linarith [misses_hits a, Nat.cast_nonneg (α := ℝ) (missed a).card]
  let r := ⌈((n:ℝ)^2+1)/δ⌉₊
  have large : (n:ℝ)^2+1 ≤ r*δ := (div_le_iff₀ pos).mp (Nat.le_ceil _)
  have small : (r:ℝ)*δ < (n:ℝ)^2+2 := by
    have upper : (r:ℝ) < ((n:ℝ)^2+1)/δ + 1 := Nat.ceil_lt_add_one (by positivity)
    have h := (lt_div_iff₀ pos).mp (show (r:ℝ) - 1 < ((n:ℝ)^2+1)/δ by linarith)
    linarith
  have cost : (↑(r*(s+1)) : ℝ) < L := by
    push_cast
    have eq : L*δ = ((n:ℝ)^2 + 2) * (s+1:ℝ) := by
      unfold δ overheadRatio
      field_simp
    apply (mul_lt_mul_iff_left₀ pos).mp
    rw [eq,mul_right_comm]
    exact mul_lt_mul_of_pos_right small (by positivity)
  apply amplify (hard _ cost) d
  rw [Fintype.card_perm]
  exact enough_copies hn d large

end Knowing.Split
