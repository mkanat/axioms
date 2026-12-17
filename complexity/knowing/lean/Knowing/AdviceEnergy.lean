import Knowing.AdviceTensor

/-! # Pairwise correlations and the sum of squared signal strengths -/

noncomputable section
namespace Knowing.MarkedOracle
open Finset
open scoped Classical

namespace Advice

variable {W X J I : Type} [Fintype W] [Fintype X] [Fintype J] [Fintype I]

def signal (f : W → X → ℝ) (g : W → J → ℝ) (p : X × J) :=
  ∑ w, f w p.1 * g w p.2

theorem expand (f : W → X → ℝ) (g : W → J → ℝ) :
    ∑ p, (signal f g p)^2 = ∑ w, ∑ v, dot (f w) (f v) * dot (g w) (g v) := by
  have one (p : X × J) : (signal f g p)^2 =
      ∑ h : W × W, (f h.1 p.1 * f h.2 p.1) * (g h.1 p.2 * g h.2 p.2) := by
    simp only [signal,sq,Fintype.sum_prod_type,sum_mul,mul_sum]
    exact sum_congr rfl fun _ _ => sum_congr rfl fun _ _ => by ring
  simp_rw [one]
  rw [sum_comm,Fintype.sum_prod_type]
  apply sum_congr rfl
  intro w _
  apply sum_congr rfl
  intro v _
  rw [Fintype.sum_prod_type]
  simp only [dot,←mul_sum,←sum_mul]

variable {ρ : ℝ} {f : W → X → ℝ}

theorem weighted (d : Spread f ρ) (a : Frame W I) (w v : W) :
    dot (f w) (f v) * a.mass w v ≤ (Fintype.card X : ℝ) *
      ((if v = w then a.mass w w else 0) + ρ * a.mass w v) := by
  have nn : 0 ≤ a.mass w v := sq_nonneg _
  have hn := d.nonneg
  by_cases eq : v = w
  · subst v
    have self : dot (f w) (f w) ≤ (Fintype.card X : ℝ) := by
      simpa [dot,sq] using sum_le_sum (s:=univ) fun x _ => d.unit w x
    simp only [↓reduceIte]
    apply (mul_le_mul_of_nonneg_right self nn).trans
    exact mul_le_mul_of_nonneg_left (le_add_of_nonneg_right (mul_nonneg hn nn)) (by positivity)
  simp only [eq,↓reduceIte,zero_add]
  exact (mul_le_mul_of_nonneg_right (d.cross w v (Ne.symm eq)) nn).trans_eq (mul_assoc ..)

theorem energy (d : Spread f ρ) (a : Frame W I) :
    ∑ p, (signal f a.feature p)^2 ≤
      (Fintype.card X : ℝ)*(Fintype.card I + ρ*Fintype.card W) := by
  rw [expand]
  simp_rw [a.overlap]
  apply (sum_le_sum (s:=univ) fun w _ =>
    sum_le_sum (s:=univ) fun v _ => weighted d a w v).trans
  simp only [←mul_sum,sum_add_distrib,sum_ite_eq',mem_univ,↓reduceIte,a.row,
    mul_one,sum_const,card_univ,nsmul_eq_mul]
  rw [mul_comm _ ρ]
  exact mul_le_mul_of_nonneg_left (add_le_add_left a.diagonal _) (by positivity)

end Advice

end Knowing.MarkedOracle
