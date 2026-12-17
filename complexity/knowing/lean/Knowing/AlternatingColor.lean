import Knowing.ProfileFibers

/-! # The only constraints on the right side are the alternating inner products -/

noncomputable section
namespace Knowing.GraphCode
open Finset
open scoped Classical

namespace Parity
open Matrix

variable {V I : Type} [Fintype V] [Fintype I]

variable {A : Matrix V V F}

omit [Fintype V] in
theorem Simple.swap (h : Simple A) : Aᵀ=A :=
  Matrix.ext fun i j => h.symm j i

omit [Fintype V] in
theorem symm_sum (B : Matrix V V F) : Simple (B+Bᵀ) := by
  refine ⟨?_,?_⟩
  · intro i j
    exact add_comm _ _
  exact fun i => twice _

theorem Simple.half (h : Simple A) : ∃ B : Matrix V V F, A=B+Bᵀ := by
  let f := Fintype.equivFin V
  refine ⟨Matrix.of fun i j => if f i < f j then A i j else 0, ?_⟩
  ext i j
  rcases lt_trichotomy (f i) (f j) with lt|e|gt
  · simp [lt,not_lt_of_ge lt.le]
  · have eq : i=j := f.injective e
    simp [eq,h.diag]
  simp [Function.swap,gt,not_lt_of_ge gt.le,h.symm j i]

omit [Fintype V] in
theorem Simple.plus {B : Matrix V V F} (h : Simple A) (g : Simple B) : Simple (A+B) := by
  refine ⟨fun i j => congrArg₂ (·+·) (h.symm i j) (g.symm i j),fun i => ?_⟩
  simp [h.diag,g.diag]

omit [Fintype I] in
theorem Simple.congr (h : Simple A) (U : Matrix V I F) : Simple (Uᵀ*A*U) := by
  obtain ⟨B,rfl⟩ := h.half
  convert symm_sum (Uᵀ*B*U) using 1
  simp only [Matrix.mul_add,Matrix.add_mul,Matrix.transpose_mul,Matrix.transpose_transpose,
    Matrix.mul_assoc]

variable [DecidableEq I] {U T : Matrix V I F} {L : Matrix I V F}

theorem solvable (left : L*U=1) :
    (∃ G : Matrix V V F, Simple G ∧ G*U = T) ↔ Simple (Uᵀ*T) := by
  constructor
  · rintro ⟨G,h,rfl⟩
    rw [← Matrix.mul_assoc]
    exact h.congr U
  intro h
  refine ⟨T*L+(T*L)ᵀ + Lᵀ*(Uᵀ*T)*L,(symm_sum _).plus (h.congr _),?_⟩
  have same : Tᵀ*U = Uᵀ*T := by
    simpa only [Matrix.transpose_mul, Matrix.transpose_transpose] using h.swap
  simp only [Matrix.add_mul,Matrix.transpose_mul,Matrix.mul_assoc,left,Matrix.mul_one,same]
  rw [add_assoc]
  have zero (B : Matrix V I F) : B+B=0 := Matrix.ext fun _ _ => twice _
  rw [zero,add_zero]

end Parity

end Knowing.GraphCode
