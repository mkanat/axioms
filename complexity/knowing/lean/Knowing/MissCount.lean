import Knowing.HalfNoise

/-! # Pairwise independence suffices at each center -/

noncomputable section
namespace Knowing.RandomCode
open Finset
open scoped Classical

open scoped BigOperators
variable {U J : Type} [Fintype U] [Fintype J] [Nonempty U]

def lost (h : U → J → ℝ) (u : U) : ℝ :=
  if ∀ j, h u j = 0 then 1 else 0

/-- The only stochastic assumptions are on first and second moments. -/
theorem pair_miss (h : U → J → ℝ) (p : ℝ) (hp : 0 ≤ p)
    (one : ∀ i, (𝔼 u, h u i) = p)
    (diag : ∀ i, (𝔼 u, (h u i)^2) ≤ p)
    (two : ∀ i j, i ≠ j → (𝔼 u, h u i * h u j) ≤ p^2) :
    (Fintype.card J : ℝ) * p * (𝔼 u, lost h u) ≤ 1 := by
  let n : ℝ := Fintype.card J
  have cross (i j) : (𝔼 u, (h u i-p)*(h u j-p)) ≤
      if i = j then p else 0 := by
    have e (u) : (h u i-p)*(h u j-p) = h u i*h u j - h u i*p - p*h u j + p^2 := by ring
    simp_rw [e]
    rw [expect_add_distrib,expect_sub_distrib,expect_sub_distrib,← expect_mul,
      ← mul_expect,one,one,Fintype.expect_const]
    split
    · next he =>
      subst j
      simp_rw [← sq]
      linarith only [diag i,sq_nonneg p]
    · next ne => linarith only [two i j ne]
  have sq_bound :
      (𝔼 u, (∑ i, (h u i-p))^2) ≤ n*p := by
    have change (u) : (∑ i, (h u i-p))^2 = ∑ i, ∑ j, (h u i-p)*(h u j-p) := by
      rw [pow_two,sum_mul]
      simp_rw [mul_sum]
    simp_rw [change,expect_sum_comm]
    refine (sum_le_sum fun i _ => sum_le_sum fun j _ => cross i j).trans_eq ?_
    simp [n]
  have pt (u) : (n*p)^2 * lost h u ≤ (∑ i, (h u i-p))^2 := by
    rw [lost]
    split
    · next hz =>
      simp only [hz,zero_sub,sum_const,card_univ,nsmul_eq_mul,mul_neg,neg_sq,mul_one,n]
      exact le_rfl
    · simpa only [mul_zero] using (sq_nonneg (∑ i, (h u i-p)))
  have t := (expect_le_expect (s:=univ) fun u _ => pt u).trans sq_bound
  rw [← mul_expect] at t
  have hn : 0 ≤ n := Nat.cast_nonneg _
  change n*p*_ ≤ _
  rcases (mul_nonneg hn hp).eq_or_lt with zero|pos
  · rw [← zero,zero_mul]
    exact zero_le_one
  apply le_of_mul_le_mul_left _ pos
  linarith only [t]

variable {Z X R : Type} [Fintype Z] [Fintype X] [Fintype R] [Nonempty J]

theorem Lower.sample {k : Z → R → X} (a : Lower k) (F : X → ℝ)
    (e : ∀ x, (F x)^2 = F x) (h : Z → U → J → ℝ)
    (one : ∀ z i, (𝔼 u, h z u i) = 𝔼 r, F (k z r))
    (diag : ∀ z i, (𝔼 u, (h z u i)^2) ≤ 𝔼 r, F (k z r))
    (two : ∀ z i j, i ≠ j → (𝔼 u, h z u i * h z u j) ≤ (𝔼 r, F (k z r))^2) :
    (Fintype.card J : ℝ) * (𝔼 x, F x)^2 * (𝔼 z, 𝔼 u, lost (h z) u) ≤ 1 := by
  refine a.miss F e _ (fun z => expect_nonneg fun u _ => ?_)
    (Nat.cast_pos.mpr Fintype.card_pos) (fun z => ?_)
  · unfold lost
    split <;> norm_num
  exact pair_miss (h z) _ (expect_nonneg fun r _ => (sq_nonneg _).trans_eq (e _))
    (one z) (diag z) (two z)

end Knowing.RandomCode
