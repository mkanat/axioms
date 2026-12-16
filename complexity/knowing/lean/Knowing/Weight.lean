import Mathlib.Analysis.SpecialFunctions.Exp
import Mathlib.Data.Fintype.Perm
import Mathlib.Data.Fintype.Powerset
import Mathlib.Data.Nat.Choose.Sum
import Mathlib.Tactic.FieldSimp

/-!
# A weighted count of bijections

At a point i a reward may single out at most one possible image. If a
bijection gets a factor 1+z for every reward, its average weight is at
most exp z. The two finite types need not be given in the same order.
-/

noncomputable section
namespace Knowing.Split
open Finset

theorem exp_times (x : ℝ) (n : ℕ) : Real.exp (n * x) = Real.exp x ^ n := by
  rw [← nsmul_eq_mul, Real.exp_nsmul]

variable {U V : Type} [Fintype U] [DecidableEq U] [Fintype V] [DecidableEq V]

omit [Fintype V] [DecidableEq V] in
private theorem completions (s : Finset U) (pool : Finset (U ≃ V))
    (same : ∀ a ∈ pool, ∀ b ∈ pool, ∀ i ∈ s, a i = b i) :
    pool.card ≤ (Fintype.card U - s.card).factorial := by
  classical
  by_cases hp : pool.Nonempty
  · obtain ⟨a, ha⟩ := hp
    let f (b : pool) : Equiv.Perm U := b.val.trans a.symm
    have fix (b : pool) (i : U) (hi : i ∈ s) : f b i = i := by
      change a.symm (b.val i) = i
      rw [same _ b.property _ ha i hi, Equiv.symm_apply_apply]
    have per (b : pool) (i) : f b i ∉ s ↔ i ∉ s := by
      constructor
      · exact fun h hi => h ((fix b i hi).symm ▸ hi)
      · intro hi h
        exact hi ((f b).injective (fix b _ h) ▸ h)
    let restrict (b : pool) : Equiv.Perm {i // i ∉ s} :=
      (f b).subtypePerm (per b)
    have inj : Function.Injective restrict := by
      intro b c e
      apply Subtype.ext
      apply Equiv.ext
      intro i
      apply a.symm.injective
      change f b i = f c i
      by_cases hi : i ∈ s
      · rw [fix b i hi, fix c i hi]
      · exact congrArg Subtype.val (DFunLike.congr_fun e ⟨i,hi⟩)
    have le := Fintype.card_le_of_injective restrict inj
    rw [Fintype.card_coe, Fintype.card_perm, Fintype.card_subtype_compl (· ∈ s),
      Fintype.card_coe] at le
    exact le
  · simp [Finset.not_nonempty_iff_eq_empty.mp hp]

private theorem marked_budget (z : ℝ) (hz : 0 ≤ z) (n : ℕ) :
    (∑ k ∈ range (n+1), n.choose k • (((n-k).factorial : ℝ) * z^k)) ≤
      (n.factorial : ℝ) * Real.exp z := by
  refine le_trans ?_ (mul_le_mul_of_nonneg_left
    (Real.sum_le_exp_of_nonneg hz (n+1)) (Nat.cast_nonneg _))
  rw [mul_sum]
  apply le_of_eq
  apply sum_congr rfl
  intro k hk
  have le : k ≤ n := Nat.le_of_lt_succ (mem_range.mp hk)
  rw [nsmul_eq_mul, ← Nat.choose_mul_factorial_mul_factorial le]
  push_cast
  have ne : (k.factorial : ℝ) ≠ 0 := by exact_mod_cast Nat.factorial_ne_zero k
  field_simp

def reward (z : ℝ) (matchAt : U → V → Prop) [∀ i v, Decidable (matchAt i v)] (π : U ≃ V) :=
  ∏ i, (1 + if matchAt i (π i) then z else 0)

theorem weight (z : ℝ) (hz : 0 ≤ z) (matchAt : U → V → Prop) [∀ i v, Decidable (matchAt i v)]
    (unique : ∀ i v w, matchAt i v → matchAt i w → v = w) :
    (∑ π : U ≃ V, reward z matchAt π) ≤ (Fintype.card U).factorial * Real.exp z := by
  classical
  simp only [reward, prod_one_add]
  rw [sum_comm]
  let n := Fintype.card U
  calc
    _ ≤ ∑ s ∈ (univ : Finset U).powerset, (((n-s.card).factorial : ℝ) * z^s.card) := by
      apply sum_le_sum
      intro s _
      let pool : Finset (U ≃ V) := univ.filter (fun π => ∀ i ∈ s, matchAt i (π i))
      have bound : pool.card ≤ (n - s.card).factorial := by
        refine completions s pool ?_
        intro a ha b hb i hi
        exact unique _ _ _ ((mem_filter.mp ha).2 i hi) ((mem_filter.mp hb).2 i hi)
      simp only [prod_ite_zero, prod_const]
      rw [← sum_filter, sum_const, nsmul_eq_mul]
      exact mul_le_mul_of_nonneg_right (Nat.cast_le.mpr bound) (pow_nonneg hz _)
    _ ≤ _ := by
      rw [sum_powerset_apply_card (fun k => (((n-k).factorial : ℝ) * z^k)), card_univ]
      exact marked_budget z hz n

end Knowing.Split
