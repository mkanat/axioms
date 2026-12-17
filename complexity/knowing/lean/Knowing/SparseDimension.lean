import Knowing.UniversalTables

/-! # Two-sided capacity of arbitrary adaptive tests on sparse tables -/

noncomputable section
namespace Knowing.Capacity
open Finset
open scoped Classical

/-- The weighted sum has one term for each possible number of marks read. -/
def target (q k : ℕ) := ∑ j ∈ range (k+1), bits (k+1-j) * q.choose j

theorem split_target (q k : ℕ) : target q k = effort q k + bits (k+1) := by
  rw [target,sum_range_succ']
  simp only [Nat.add_sub_add_right,Nat.sub_zero,Nat.choose_zero_right,mul_one,effort,add_comm]

theorem pascal (q k : ℕ) :
    target (q+1) (k+1) = target q (k+1) + target q k := by
  rw [split_target,split_target q (k+1)]
  have e : effort (q+1) (k+1) = target q k + effort q (k+1) := by
    simp only [effort,target,Nat.choose_succ_succ',mul_add,sum_add_distrib]
  rw [e]
  omega

theorem target_base (k : ℕ) : target 1 k ≤ 2*(bits k+1) := by
  have step : bits (k+1) ≤ bits k + 1 := by
    apply Nat.clog_le_of_le_pow
    rw [pow_succ]
    have bound : k+1 ≤ 2^bits k := Nat.le_pow_clog (by decide) _
    omega
  have only : effort 1 k ≤ bits k := by
    unfold effort
    cases k with
    | zero => simp
    | succ k =>
      rw [sum_range_succ']
      have skip (i : ℕ) : Nat.choose 1 (i+1+1) = 0 := Nat.choose_eq_zero_of_lt (by omega)
      simp [skip]
  rw [split_target]
  omega

theorem nonzero (k : ℕ) : 1 ≤ bits (k+1) := Nat.clog_pos (by decide) (by omega)

theorem lower_positive (q k : ℕ) : ∃ n, Attain (q+1) k n ∧ target (q+1) k ≤ 2*n := by
  induction q generalizing k with
  | zero => exact ⟨_,first k,target_base k⟩
  | succ q ih =>
    cases k with
    | zero =>
      refine ⟨1,singleton _ _,?_⟩
      simp [target,bits]
      decide
    | succ k =>
      obtain ⟨m,l,h⟩ := ih (k+1)
      obtain ⟨n,r,g⟩ := ih k
      exact ⟨_,fork l r,by rw [pascal]; omega⟩

theorem lower (q k : ℕ) : ∃ n, Attain q k n ∧ 1+effort q k ≤ 2*n := by
  cases q with
  | zero =>
    refine ⟨1,singleton _ _,?_⟩
    simp [effort]
  | succ q =>
    obtain ⟨n,h,b⟩ := lower_positive q k
    rw [split_target] at b
    exact ⟨n,h,by have := nonzero k; omega⟩

theorem tight (q k : ℕ) :
    ∃ n, Attain q k n ∧ 1+effort q k ≤ 2*n ∧
      ∀ m, Attain q k m → m ≤ 2 + 28*effort q k ∧ m ≤ 56*n := by
  obtain ⟨n,h,l⟩ := lower q k
  refine ⟨n,h,l,?_⟩
  rintro m ⟨A,I,_,M,rfl,sz,full⟩
  have top := upper_general sz full
  exact ⟨top,by omega⟩

end Knowing.Capacity
