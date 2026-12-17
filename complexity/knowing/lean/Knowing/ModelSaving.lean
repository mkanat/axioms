import Knowing.GridPrice
import Knowing.BestShift

/-! # Charge the exact interpolated weights against the signed edge gain -/

noncomputable section
namespace Knowing.SpectralCode
open Finset
open scoped Classical

open Alphabet Real

def magnitude (x : ℝ) (s : Shift) : ℕ :=
  ((s.val : ℤ) + 16 * ((⌊16*x+8⌋ - s.val) / 16)).natAbs

private theorem same_square (x : ℝ) (s : Shift) :
    ((magnitude x s : ℝ)/16)^2 = (grid x s)^2 := by
  unfold magnitude grid
  rw [Nat.cast_natAbs,Int.cast_abs,div_pow,sq_abs,div_pow]
  push_cast
  rfl

def total (s : Shift) (k : ℕ) : ℝ := window mass s.val k

theorem total_pos (s : Shift) (k : ℕ) : 0 < total s k := by
  unfold total
  induction k with
  | zero => exact mass_pos _
  | succ k ih =>
    rw [window]
    exact add_pos (add_pos ih (mass_pos _)) (mass_pos _)

variable {V : Type*} [Fintype V] (x : V → ℝ)

def fee (s : Shift) (k : ℕ) :=
  ∑ i, -log (mass (magnitude (x i) s) / total s k)

theorem fee_le (s : Shift) (k : ℕ) :
    fee x s k ≤ (7/10) * ((33/20)*Fintype.card V + square (rounded x s)/2) := by
  unfold fee square
  have h := sum_le_sum (s := univ) (fun i _ =>
    cost (total_pos s k) (normalization s k) (magnitude (x i) s))
  simp only [same_square] at h
  simp only [← mul_sum,sum_add_distrib,sum_const,card_univ,nsmul_eq_mul,
    div_eq_mul_inv,← sum_mul] at h
  unfold rounded
  simp only [div_eq_mul_inv]
  linarith

def saving (A : V → V → ℝ) (s : Shift) (k : ℕ) :=
  let w := rounded x s
  reward A w (form A w / (square w)^2) / 2 - fee x s k

theorem choose [Nonempty V] {A : V → V → ℝ} {L T : ℝ}
    (start : 0 ≤ T) (threshold : T ≤ L)
    (entries : ∀ i j, (A i j)^2 ≤ 1)
    (bound : ∀ z, 0 ≤ deficit A L z ∧ deficit A L z ≤ 2*L*square z)
    (len : square x = 3*(Fintype.card V : ℝ)/2)
    (near : deficit A L x ≤ square x) :
    ∃ s, ∀ k, ((887/1000)*T)^2/4 - 58*T - (7/10)*(2482/1000)*Fintype.card V ≤
      saving x A s k := by
  obtain ⟨s,hs⟩ := exists_shift start threshold entries bound len near
  exact ⟨s,fun k => hs.trans (sub_le_sub_left (fee_le x s k) _)⟩

end Knowing.SpectralCode
