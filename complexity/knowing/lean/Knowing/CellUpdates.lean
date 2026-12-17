import Knowing.CellPotential

/-! # Revelation and loading of a single cell -/

noncomputable section
namespace Knowing.SparseQueries
open Finset
open scoped Classical

variable {R C : Type} [Fintype R] [DecidableEq R] [DecidableEq C]
    {a ρ d : ℝ} {P : R → Finset C} {y : R → C → ℝ}

omit [DecidableEq C] in
theorem separate (a : ℝ) (P : R → Finset C) (y : R → C → ℝ) (i : R)
    {Q : R → Finset C} {z : R → C → ℝ}
    (rest : ∀ r, r ≠ i → Q r = P r ∧ z r = y r) :
    potential a Q z =
      (∑ c ∈ Q i, (1+a*z i c)) * ∏ r ∈ univ.erase i, ∑ c ∈ P r, (1+a*y r c) := by
  unfold potential
  rw [← mul_prod_erase _ _ (mem_univ i)]
  congr 1
  refine prod_congr rfl fun r hr => ?_
  obtain ⟨p,q⟩ := rest r (mem_erase.mp hr).1
  rw [p,q]

/-- Reading an entry partitions the remaining possibilities exactly.
For a known blank row the branch claiming a mark can have empty pool. -/
theorem reveal (a : ℝ) (P : R → Finset C) (y : R → C → ℝ)
    (i : R) (S U : Finset C) (split : P i = S ∪ U) (dis : Disjoint S U) :
    potential a (Function.update P i S) y + potential a (Function.update P i U) y =
    potential a P y := by
  rw [separate a P y i (Q:=Function.update P i S) (fun r ne => by simp [ne]),
    separate a P y i (Q:=Function.update P i U) (fun r ne => by simp [ne]),
    separate a P y i (Q:=P) (fun _ _ => ⟨rfl,rfl⟩),
    Function.update_self,Function.update_self,split,sum_union dis,add_mul]

def loadCell (y : R → C → ℝ) (i : R) (j : C) (d : ℝ) :=
  Function.update y i (fun c => y i c + if c = j then d else 0)

omit [Fintype R] in
theorem load_nonneg (i : R) (j : C) (hd : 0 ≤ d) (pos : ∀ r c, 0 ≤ y r c) :
    ∀ r c, 0 ≤ loadCell y i j d r c := by
  intro r c
  by_cases h : r = i
  · subst r
    simp only [loadCell,Function.update_self]
    exact add_nonneg (pos _ _) (by split <;> first | assumption | exact le_rfl)
  simpa [loadCell,h] using pos r c

omit [Fintype R] in
theorem row_increase (i : R) (j : C) (a d : ℝ) :
    ∑ c ∈ P i, (1+a*loadCell y i j d i c) =
      (∑ c ∈ P i, (1+a*y i c)) + if j ∈ P i then a*d else 0 := by
  simp [loadCell,mul_add,← add_assoc,sum_add_distrib]

theorem charge (i : R) (j : C) (ha : 0 ≤ a) (hd : 0 ≤ d) (hr : 0 ≤ ρ)
    (pos : ∀ r c, 0 ≤ y r c) (allowed : j ∈ P i → 1 ≤ ρ * (P i).card) :
    potential a P (loadCell y i j d) ≤ Real.exp (ρ*a*d) * potential a P y := by
  let b := ∑ c ∈ P i, (1+a*y i c)
  have row (r : R) (c : C) : 1 ≤ 1+a*y r c :=
    le_add_of_nonneg_right (mul_nonneg ha (pos _ _))
  have nb : ((P i).card : ℝ) ≤ b := by
    simpa [b] using sum_le_sum (s:=P i) (fun c _ => row i c)
  have hb : 0 ≤ b := (Nat.cast_nonneg _).trans nb
  have cost : (if j ∈ P i then a*d else 0) ≤ ρ*a*d*b := by
    split
    · rename_i yes
      have t := (allowed yes).trans (mul_le_mul_of_nonneg_left nb hr)
      linarith only [mul_le_mul_of_nonneg_right t (mul_nonneg ha hd)]
    · positivity
  have z : b + (if j ∈ P i then a*d else 0) ≤ Real.exp (ρ*a*d)*b := by
    linarith only [cost,mul_le_mul_of_nonneg_right (Real.add_one_le_exp (ρ*a*d)) hb]
  rw [separate a P y i (Q:=P) (z:=loadCell y i j d)
        (fun r ne => by simp [loadCell,ne]),
      separate a P y i (Q:=P) (z:=y) (fun _ _ => ⟨rfl,rfl⟩),row_increase,← mul_assoc]
  exact mul_le_mul_of_nonneg_right z (prod_nonneg fun r _ => sum_nonneg fun c _ =>
    zero_le_one.trans (row r c))

end Knowing.SparseQueries
