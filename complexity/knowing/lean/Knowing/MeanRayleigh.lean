import Knowing.RayleighError

/-! # The mean quotient after rounding in one common shift -/

noncomputable section
namespace Knowing.SpectralCode
open Finset
open scoped Classical

variable {V : Type*} [Fintype V] [Nonempty V] {x : V → ℝ}

theorem grid_pos (len : square x = 3*(Fintype.card V : ℝ)/2) (s : Shift) :
    0 < square (rounded x s) := by
  have h : (∑ i, ((x i)^2/2 - (1/4:ℝ))) ≤ square (rounded x s) := by
    unfold square
    refine sum_le_sum fun i _ => ?_
    have e := close (x i) s
    have q : (grid (x i) s - x i)^2 ≤ 1/4 := by nlinarith [e.1,e.2]
    unfold rounded
    nlinarith [sq_nonneg (2 * grid (x i) s - x i)]
  rw [sum_sub_distrib,sum_const,card_univ,nsmul_eq_mul] at h
  simp only [div_eq_mul_inv,← sum_mul] at h
  unfold square at len
  have p : (0:ℝ) < Fintype.card V := by exact_mod_cast Fintype.card_pos
  linarith

def quotient (A : V → V → ℝ) (w : V → ℝ) : ℝ := form A w / square w

theorem mean {A : V → V → ℝ} {L : ℝ} (nonneg : 0 ≤ L)
    (bound : ∀ z, 0 ≤ deficit A L z ∧ deficit A L z ≤ 2*L*square z)
    (len : square x = 3*(Fintype.card V : ℝ)/2)
    (near : deficit A L x ≤ square x) :
    16 * ((887/1000)*L - 129) ≤ ∑ s, quotient A (rounded x s) := by
  have n : (0:ℝ) < Fintype.card V := by exact_mod_cast Fintype.card_pos
  have xp : 0 < square x := len ▸ by positivity
  have h := sum_le_sum (s := univ) fun s _ => rayleigh nonneg bound xp (grid_pos len s) near
  refine le_trans ?_ h
  rw [sum_sub_distrib,← mul_sum,sum_const,card_univ,nsmul_eq_mul]
  norm_num [Shift]
  have e := mul_le_mul_of_nonneg_left (errors x)
    (show 0 ≤ 129*L/(64*square x) by positivity)
  have budget : 129*L/(64*square x) * (Fintype.card V * (43/32:ℝ)) = (1849/1024)*L := by
    rw [len]
    field_simp
    ring
  rw [budget] at e
  linarith

end Knowing.SpectralCode
