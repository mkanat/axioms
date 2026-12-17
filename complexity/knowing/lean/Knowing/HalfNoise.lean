import Mathlib.Basic.Real.Basic
import Mathlib.Algebra.Order.BigOperators.Expect
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring

/-! # A two-function estimate for a half-independent pair -/

noncomputable section
namespace Knowing.RandomCode
open Finset
open scoped Classical

open scoped BigOperators
variable {X Y Z U R : Type} [Fintype X] [Fintype Y] [Fintype Z] [Fintype U] [Fintype R]

theorem pair_avg (v : X × Y → ℝ) : (𝔼 xy, v xy) = 𝔼 x, 𝔼 y, v (x,y) := by
  rw [← univ_product_univ,expect_product]

theorem bool_avg (v : Bool → ℝ) : (𝔼 b, v b) = (v true + v false)/2 := by
  rw [Fintype.expect_eq_sum_div_card,Fintype.sum_bool,Fintype.card_bool]
  norm_num

/-- Reflect the first function about its mean, retaining its second moment. -/
theorem half_noise [Nonempty U] (f g : U → ℝ) :
    ((𝔼 u, f u) * (𝔼 u, g u))^2 ≤
      ((𝔼 u, f u^2)*(𝔼 u, g u^2) + (𝔼 u, f u^2 * g u^2))/2 := by
  let a := 𝔼 u, f u
  let b := 𝔼 u, g u
  let c := 𝔼 u, f u * g u
  have reflected : (𝔼 u, (2*a - f u)^2) = (𝔼 u, f u^2) := by
    have eq (u) : (2*a - f u)^2 = 4*a^2 - (4*a)*f u + f u^2 := by ring
    simp_rw [eq]
    rw [expect_add_distrib,expect_sub_distrib,Fintype.expect_const,← mul_expect]
    change 4*a^2 - 4*a*a + _ = _
    ring
  have h := expect_mul_sq_le_sq_mul_sq univ (fun u => 2*a-f u) g
  rw [reflected] at h
  simp_rw [sub_mul,expect_sub_distrib,← mul_expect] at h
  have j := expect_mul_sq_le_sq_mul_sq univ (fun _ => (1:ℝ)) (fun u => f u * g u)
  simp only [one_pow,one_mul,Fintype.expect_one,mul_pow] at j
  change (2*a*b - c)^2 ≤ _ at h
  change c^2 ≤ _ at j
  change (a*b)^2 ≤ _
  linarith only [h,j,sq_nonneg (a*b - c)]

def UniformOutput (h : Z → R → X) : Prop :=
  ∀ f : X → ℝ, (𝔼 z, 𝔼 r, f (h z r)) = 𝔼 x, f x

def Lower (h : Z → R → X) : Prop :=
  ∀ (f : X → ℝ) (g : Z → ℝ), ((𝔼 x, f x) * (𝔼 z, g z))^2 ≤
    𝔼 z, 𝔼 r, f (h z r)^2 * g z^2

def dilute (h : Z → R → X) (z : Z) (r : Bool × Z × R) : X :=
  h (if r.1 then z else r.2.1) r.2.2

theorem diluted [Nonempty Z] [Nonempty R] {h : Z → R → X} (u : UniformOutput h) :
    Lower (dilute h) := by
  intro f g
  have t := half_noise (fun p : Z × R => f (h p.1 p.2)) (fun p => g p.1)
  simp_rw [pair_avg,Fintype.expect_const,u f,u (fun x => f x^2)] at t
  refine t.trans_eq ?_
  have y (z) : (𝔼 r, f (dilute h z r)^2 * g z^2) =
      ((𝔼 r, f (h z r)^2 * g z^2) + (𝔼 x, f x^2)*g z^2)/2 := by
    rw [pair_avg,bool_avg]
    simp only [dilute,↓reduceIte,Bool.false_eq_true]
    simp_rw [pair_avg,Fintype.expect_const,← expect_mul,u (fun x => f x^2)]
  simp_rw [y]
  rw [← expect_div,expect_add_distrib,← mul_expect,add_comm]

variable {L : Type} [Fintype L]

def combine (h : Z → R → X) (k : U → L → Y) (zu : Z × U) (rl : R × L) :=
  (h zu.1 rl.1, k zu.2 rl.2)

theorem Lower.product {h : Z → R → X} {k : U → L → Y} (a : Lower h) (b : Lower k) :
    Lower (combine h k) := by
  intro f g
  rw [pair_avg,pair_avg g]
  refine (a (fun x => 𝔼 y, f (x,y)) (fun z => 𝔼 u, g (z,u))).trans ?_
  rw [pair_avg]
  refine expect_le_expect fun z _ => ?_
  refine (expect_le_expect (s:=univ) fun r _ =>
    show (𝔼 y, f (h z r,y))^2 * (𝔼 u, g (z,u))^2 ≤
        𝔼 u, 𝔼 l, f (h z r,k u l)^2 * g (z,u)^2 from
      by rw [← mul_pow]; exact b (fun y => f (h z r,y)) (fun u => g (z,u))).trans_eq ?_
  rw [expect_comm]
  simp_rw [pair_avg]
  rfl

/-- k edge tests that are pairwise independent given the center.
The average miss probability is at most 1/(k*density²). -/
theorem Lower.miss {h : Z → R → X} (a : Lower h) (F : X → ℝ)
    (e : ∀ x, (F x)^2 = F x) (M : Z → ℝ) (m : ∀ z, 0 ≤ M z)
    {k : ℝ} (kp : 0 < k)
    (b : ∀ z, k * (𝔼 r, F (h z r)) * M z ≤ 1) :
    k * (𝔼 x, F x)^2 * (𝔼 z, M z) ≤ 1 := by
  have T := a F M
  rw [mul_pow] at T
  rcases (expect_nonneg (s:=univ) fun z _ => m z).eq_or_lt with zero|pos
  · rw [← zero,mul_zero]
    exact zero_le_one
  apply le_of_mul_le_mul_right _ pos
  calc
    _ = k*((𝔼 x, F x)^2 * (𝔼 z, M z)^2) := by ring
    _ ≤ k*(𝔼 z, 𝔼 r, (F (h z r))^2 * M z^2) := mul_le_mul_of_nonneg_left T kp.le
    _ ≤ _ := by
      rw [mul_expect,one_mul]
      refine expect_le_expect fun z _ => ?_
      simp_rw [e,← expect_mul]
      linarith only [mul_le_mul_of_nonneg_right (b z) (m z)]

end Knowing.RandomCode
