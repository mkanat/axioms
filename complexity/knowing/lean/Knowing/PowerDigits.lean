import Knowing.GridExpansion
import Mathlib.Algebra.BigOperators.Fin

/-! # Testing the base-h monomials of a mixed address -/

noncomputable section
namespace Knowing.CoreGap
open Finset
open scoped Classical

open Polynomial
variable {L W : Type} [Field L] {h r n m d b : ℕ}

theorem unpack (base : 0 < h) (size : n < h^r) :
    ∑ i : Fin r, h^i.val * (n / h^i.val % h) = n := by
  induction r generalizing n with
  | zero =>
    rw [pow_zero] at size
    simp [show n=0 by omega]
  | succ r ih =>
    have small : n / h < h^r := (Nat.div_lt_iff_lt_mul base).mpr (by rwa [← pow_succ])
    rw [Fin.sum_univ_succ]
    simp only [Fin.val_zero,pow_zero,Nat.div_one,one_mul,Fin.val_succ,pow_succ',
      ← Nat.div_div_eq_div_mul,mul_assoc,← mul_sum,ih small]
    exact Nat.mod_add_div n h

def monomials (h m : ℕ) (v : Fin r → L) (n : Fin m) :=
  ∏ i, (v i) ^ (n.val / h^i.val % h)

theorem at_power {z : L} {v : Fin r → L} (base : 0 < h) (size : m ≤ h^r)
    (value : ∀ i, v i = z^(h^i.val)) (n : Fin m) :
    monomials h m v n = z^n.val := by
  simp only [monomials,value,← pow_mul,Finset.prod_pow_eq_pow_sum,
    unpack base (n.isLt.trans_le size)]

theorem Low.pow {f : L → L} (l : Low d f) (k : ℕ) :
    Low (k*d) (fun x => (f x)^k) := by
  obtain ⟨p,deg,eval⟩ := l
  refine ⟨p^k,?_,fun x => by rw [eval_pow,eval]⟩
  rw [natDegree_pow]
  exact Nat.mul_le_mul_left _ deg

theorem low_product {f : Fin r → L → L} (low : ∀ i, Low d (f i)) :
    Low (r*d) (fun x => ∏ i, f i x) := by
  choose p deg val using low
  refine ⟨∏ i, p i,?_,fun x => by simp only [eval_prod,val]⟩
  exact (natDegree_prod_le _ _).trans ((sum_le_sum (fun i _ => deg i)).trans_eq (by simp))

theorem monomial_degree {v : L → Fin r → L} (base : 0 < h)
    (low : ∀ i, Low d (fun t => v t i)) (n : Fin m) :
    Low (r*(h*d)) (fun t => monomials h m (v t) n) := by
  apply low_product (f := fun i t => (v t i)^(n.val / h^i.val % h))
  intro i
  exact ((low i).pow _).raise (Nat.mul_le_mul_right d (Nat.mod_lt _ base).le)

def hybrid (part : Fin r → Bool) (entry : W → Fin r → L → L)
    (x : W) (s t : L) (i : Fin r) := entry x i (if part i then t else s)

/-- Any fixed subset of the coordinates may use the second seed. -/
theorem hybrid_powers {entry : W → Fin r → L → L} {key : W → L} {u : L}
    (part : Fin r → Bool) (base : 0 < h) (size : m ≤ h^r)
    (low : ∀ x i, Low d (entry x i)) (root : ∀ x i, entry x i u = key x ^ (h^i.val)) :
    Powers u m (r*(h*d)) (hybrid part entry) (monomials h m) key := by
  constructor
  · intro x i t
    apply monomial_degree (v := fun s => hybrid part entry x s t) base _ i
    intro j
    cases e : part j
    · simpa only [hybrid,e,Bool.false_eq_true,ite_false] using low x j
    · simpa only [hybrid,e,ite_true] using (fixed (entry x j t)).raise (Nat.zero_le d)
  · intro x i s
    apply monomial_degree (v := fun t => hybrid part entry x s t) base _ i
    intro j
    cases e : part j
    · simpa only [hybrid,e,Bool.false_eq_true,ite_false] using (fixed (entry x j s)).raise (Nat.zero_le d)
    · simpa only [hybrid,e,ite_true] using low x j
  · intro x i
    exact at_power base size (fun j => by simp [hybrid,root]) i

end Knowing.CoreGap
