import Mathlib.RingTheory.RootsOfUnity.PrimitiveRoots
import Mathlib.Algebra.BigOperators.Fin
import Mathlib.Data.Nat.Dist
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Ring

/-! # Two Fourier transforms and local work give the transpose -/

noncomputable section
namespace Knowing.Routing
open Finset
open scoped Classical

variable {K : Type} [Field K] {q : ℕ} [NeZero q] {ζ ω : K}

def inverseRow (ζ : K) (x : Fin q → K) (i : Fin q) :=
  (∑ l : Fin q, x l / ζ^(l.val*i.val)) / (q:K)

theorem cancel_waves (hz : IsPrimitiveRoot ζ q) (k l : Fin q) :
    ∑ i : Fin q, (ζ^k.val/ζ^l.val)^i.val = if k = l then (q:K) else 0 := by
  have pos := hz.ne_zero (NeZero.ne _)
  by_cases eq : k = l
  · subst l
    simp [div_self (pow_ne_zero k.val pos)]
  rw [ite_eq_right eq,Fin.sum_univ_eq_sum_range (fun i => (ζ^k.val/ζ^l.val)^i)]
  have nr : ζ^k.val/ζ^l.val ≠ 1 :=
    fun e => eq (Fin.ext (hz.pow_inj k.isLt l.isLt ((div_eq_one_iff_eq (pow_ne_zero _ pos)).mp e)))
  have full (i : ℕ) : (ζ^i)^q = 1 := by
    rw [← pow_mul,Nat.mul_comm,pow_mul,hz.pow_eq_one,one_pow]
  apply (mul_eq_zero.mp (show (∑ i ∈ range q, (ζ^k.val/ζ^l.val)^i) *
    (ζ^k.val/ζ^l.val-1) = 0 by rw [geom_sum_mul,div_pow,full,full,div_one,sub_self])).resolve_right
  exact sub_ne_zero.mpr nr

theorem invert_row (hz : IsPrimitiveRoot ζ q) (pq : (q:K) ≠ 0)
    (x : Fin q → K) (k : Fin q) :
    ∑ i : Fin q, ζ^(k.val*i.val)*inverseRow ζ x i = x k := by
  have flat : ∑ i : Fin q, ζ^(k.val*i.val)*inverseRow ζ x i =
      (∑ i : Fin q, ∑ l : Fin q, ζ^(k.val*i.val) * (x l / ζ^(l.val*i.val))) / (q:K) := by
    simp only [inverseRow,div_eq_mul_inv,mul_sum,sum_mul,mul_assoc]
  rw [flat,sum_comm]
  have each (l : Fin q) :
      (∑ i : Fin q, ζ^(k.val*i.val) * (x l / ζ^(l.val*i.val))) =
        x l * (if k = l then (q:K) else 0) := by
    rw [← cancel_waves hz k l,mul_sum]
    apply sum_congr rfl
    intro i _
    rw [div_pow,← pow_mul,← pow_mul]
    simp only [div_eq_mul_inv]
    ring
  simp_rw [each]
  simp [pq]

def columnStep (ω : K) (a : Fin q → Fin q → K) (i j : Fin q) :=
  inverseRow (ω^q) (fun k => inverseRow (ω^q) (a k) j / ω^(j.val*k.val)) i

def sequenceStep (ω : K) (x : Fin q → Fin q → K) (l k : Fin q) :=
  ∑ i : Fin q, ∑ j : Fin q, ω^((q*i.val+j.val)*(q*l.val+k.val)) * x i j

omit [NeZero q] in
theorem factor_wave (root : IsPrimitiveRoot (ω^q) q) (i j l k : ℕ) :
    ω^((q*i+j)*(q*l+k)) = (ω^q)^(l*j) * (ω^(j*k) * (ω^q)^(k*i)) := by
  have one : ω^(q*q) = 1 := by rw [pow_mul,root.pow_eq_one]
  rw [show (q*i+j)*(q*l+k) = q*q*(i*l) + (q*(l*j) + (j*k+q*(k*i))) by ring,
    pow_add,pow_mul ω (q*q),one,one_pow,one_mul,pow_add,pow_add,
    pow_mul ω q,pow_mul ω q]

theorem two_transforms (root : IsPrimitiveRoot (ω^q) q) (pq : (q:K) ≠ 0)
    (a : Fin q → Fin q → K) :
    sequenceStep ω (columnStep ω a) = Function.swap a := by
  funext l k
  have ne : ω ≠ 0 := by
    intro e
    have h := root.ne_zero (NeZero.ne q)
    rw [e,zero_pow (NeZero.ne _)] at h
    exact h rfl
  unfold sequenceStep
  rw [sum_comm]
  refine (sum_congr rfl ?_).trans (invert_row root pq (a k) l)
  intro j _
  simp only [columnStep,factor_wave root,mul_assoc]
  rw [← mul_sum,← mul_sum,invert_row root pq,mul_div_cancel₀ _ (pow_ne_zero _ ne)]


/-- The diagonal factors on both sides of the packed convolution. -/
theorem chirp_identity {τ : K} (pos : τ ≠ 0) (i j : ℕ) :
    τ^(i*i)*(τ^(j*j)*(τ^((Nat.dist i j)^2))⁻¹) = (τ^2)^(i*j) := by
  have ex : i*i+j*j = 2*(i*j)+(Nat.dist i j)^2 := by
    rcases le_total i j with h | h
    · rw [Nat.dist_eq_sub_of_le h]
      obtain ⟨d,rfl⟩ := Nat.exists_eq_add_of_le h
      rw [Nat.add_sub_cancel_left]
      ring
    · rw [Nat.dist_eq_sub_of_le_right h]
      obtain ⟨d,rfl⟩ := Nat.exists_eq_add_of_le h
      rw [Nat.add_sub_cancel_left]
      ring
  rw [← mul_assoc,← pow_add,ex,pow_add,pow_mul,mul_inv_cancel_right₀ (pow_ne_zero _ pos)]

theorem chirp_row {τ : K} (pos : τ ≠ 0) (x : ℕ → K) (i L : ℕ) :
    τ^(i*i) * (∑ j ∈ range L, x j*τ^(j*j)*(τ^((Nat.dist i j)^2))⁻¹) =
      ∑ j ∈ range L, (τ^2)^(i*j) * x j := by
  rw [mul_sum]
  refine sum_congr rfl fun j _ => ?_
  rw [← chirp_identity pos]
  ring

end Knowing.Routing
