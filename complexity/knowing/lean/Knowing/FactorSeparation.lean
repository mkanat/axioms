import Knowing.FactorHeight
import Knowing.FactorialGap

/-! # An odd prime distinguishes two products even after binary scaling -/

noncomputable section
namespace Knowing.Unnamed
open Finset
open scoped Classical

namespace FactorMasks
open GraphCode.Gap

private theorem snap {x N y : ℕ} (h : Near N x y) (small : y ≤ N) : x = y := by
  obtain ⟨low,high⟩ := h
  rcases lt_trichotomy x y with lt|eq|gt
  · nlinarith [Nat.mul_le_mul_left N lt]
  · exact eq
  · nlinarith [Nat.mul_le_mul_left N gt]

theorem binary_rigid {a b i j N : ℕ} (h : Near N (a*2^i) (b*2^j))
    (small : a ≤ N) (small' : b ≤ N) : a*2^i = b*2^j := by
  have cancel {x y z : ℕ} (near : Near N (x*z) (y*z)) (sm : y ≤ N) : x*z = y*z := by
    have t : Near N x y := by
      unfold Near at *
      simp only [← mul_assoc] at near
      exact ⟨Nat.lt_of_mul_lt_mul_right near.1,Nat.lt_of_mul_lt_mul_right near.2⟩
    rw [snap t sm]
  rcases le_total j i with s|s
  · rw [show i = i-j+j from (Nat.sub_add_cancel s).symm,pow_add,← mul_assoc] at h ⊢
    exact cancel h small'
  · rw [show j = j-i+i from (Nat.sub_add_cancel s).symm,pow_add,← mul_assoc] at h ⊢
    exact (cancel ⟨h.2,h.1⟩ small).symm

variable {I : Type} (f p : I → ℕ)

structure DistinctPrimes : Prop where
  prime : ∀ i, (p i).Prime
  large : ∀ i, 2 < p i
  marks : ∀ i, p i ∣ f i
  unique : ∀ i j, p i ∣ f j → i = j

theorem marked (h : DistinctPrimes f p) (i : I) (s : Finset I) (k : ℕ) :
    p i ∣ (∏ j ∈ s, f j) * 2^k ↔ i ∈ s := by
  constructor
  · intro dvd
    rcases (h.prime i).dvd_mul.mp dvd with factors|pow
    · clear dvd
      induction s using Finset.induction_on with
      | empty =>
        rw [prod_empty] at factors
        exact False.elim ((h.prime i).not_dvd_one factors)
      | @insert x s hx ih =>
        rw [prod_insert hx] at factors
        rcases (h.prime i).dvd_mul.mp factors with h₁|h₂
        · exact mem_insert.mpr (.inl (h.unique i x h₁))
        exact mem_insert.mpr (.inr (ih h₂))
    exact False.elim ((h.large i).not_ge
      (Nat.le_of_dvd (by decide) ((h.prime i).dvd_of_dvd_pow pow)))
  · intro hi
    exact dvd_mul_of_dvd_left ((h.marks i).trans (dvd_prod_of_mem f hi)) _

theorem separate (h : DistinctPrimes f p) {x y : Finset I} {a b r s N : ℕ}
    (reduced : a * (∏ i ∈ y, f i) = b * (∏ i ∈ x, f i))
    (pos : 0 < a) (near : Near N (a*2^r) (b*2^s))
    (left : a ≤ N) (right : b ≤ N) : x = y := by
  have eq := binary_rigid near left right
  have same : (∏ i ∈ y, f i) * 2^s = (∏ i ∈ x, f i) * 2^r := by
    apply Nat.eq_of_mul_eq_mul_left pos
    rw [← mul_assoc,reduced,mul_right_comm,← eq,mul_right_comm, mul_assoc]
  ext i
  rw [← marked f p h i x r,← marked f p h i y s,same]

/-- The analytic estimates need only supply a bound for the total discrepancy
and a small reduced fraction when both length and price are controlled. -/
theorem sparse [Fintype I] [DecidableEq I] {Q T : Type} [Fintype Q] [Fintype T]
    (primes : DistinctPrimes f p) (label : Finset I → T)
    (v : Q → I → ℝ) (d : I → ℝ) (w r b : Q → ℝ)
    (hw : ∀ q, 0 ≤ w q) (hr : ∀ q, 0 ≤ r q) (hb : ∀ q, 0 ≤ b q)
    (sq : ∀ q, ∑ i, (dev v d r q i)^2 ≤ (b q)^2)
    {A B : ℝ} (pos : 0 < A) (budget : ∑ q, w q * b q ≤ A)
    (width : ∀ x y, label x = label y → |(∑ i ∈ x, d i) - ∑ i ∈ y, d i| ≤ B)
    (reduce : ∀ x y, price v w x y ≤ 2*A + B * ∑ q, w q * r q →
      ∃ a b i j N, a * (∏ i ∈ y, f i) = b * (∏ i ∈ x, f i) ∧
        0 < a ∧ Near N (a*2^i) (b*2^j) ∧ a ≤ N ∧ b ≤ N) :
    2^Fintype.card I ≤ 2 * Fintype.card T := by
  refine bins label v d w r b hw hr hb sq pos budget width ?_
  intro x y ne _
  by_contra! bad
  obtain ⟨a,c,i,j,N,eq,ha,h,le,le'⟩ := reduce x y bad
  exact ne (separate f p primes eq ha h le le')

end FactorMasks

end Knowing.Unnamed
