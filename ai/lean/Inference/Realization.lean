import Inference.Heights
import Inference.Descriptions
import Mathlib.Analysis.Real.Sqrt

/-! Why the weak order model in Parts I and II is exact in unrestricted
finite dimension. Give each pair a shared coordinate whose squared value
decreases with its rank. Add a private coordinate to each point to give all
points the same norm. This avoids any perturbation or genericity assumption. -/

namespace Inference

open Finset Heights ReasonSpace.Term

variable {E : Type} [Fintype E] [DecidableEq E]

theorem realize (r : Finset E → ℝ) :
    ∃ (p : (Finset E ⊕ E) → E → ℝ) (c : ℝ),
      Function.Injective (fun i d => p d i) ∧
      ∀ i j, i ≠ j → squared p (point i) (point j) = c + 2 * r {i,j} := by
  classical
  let top := univ.sup' (univ_nonempty (α := Finset E)) r
  let w (e : Finset E) (i : E) :=
    if e.card = 2 ∧ i ∈ e then Real.sqrt (top - r e) else 0
  let mass (i : E) := ∑ e, w e i ^ 2
  let M := (∑ i, mass i) + 1
  have slack (i : E) : 0 < M - mass i := by
    have h := single_le_sum (f := mass) (s := univ)
      (fun j _ => sum_nonneg (fun e _ => sq_nonneg (w e j))) (mem_univ i)
    unfold M
    linarith
  let p : (Finset E ⊕ E) → E → ℝ := Sum.elim w fun i j =>
    if i = j then Real.sqrt (M - mass i) else 0
  refine ⟨p,2*(M-top),?_,?_⟩
  · intro i j eq
    by_contra h
    have bad := congrFun eq (.inr i)
    simp [p,h, (Real.sqrt_pos.mpr (slack i)).ne'] at bad
  have norm (i : E) : ∑ d, p d i ^ 2 = M := by
    rw [Fintype.sum_sum_type]
    change mass i + (∑ j, (if j = i then Real.sqrt (M - mass j) else 0) ^ 2) = M
    simp [ite_pow,Real.sq_sqrt (slack i).le]
  intro i j ne
  have dot : ∑ d, p d i * p d j = top - r {i,j} := by
    rw [Fintype.sum_sum_type]
    have private_zero : ∑ k, p (.inr k) i * p (.inr k) j = 0 := by
      apply sum_eq_zero
      intro k _
      by_cases h : k = i
      · subst k
        simp [p,ne]
      · simp [p,h]
    rw [private_zero,add_zero,sum_eq_single {i,j}]
    · have h : r {i,j} ≤ top := le_sup' r (mem_univ _)
      simp [p,w,card_pair ne,← sq,Real.sq_sqrt (sub_nonneg.mpr h)]
    · intro e _ diff
      change w e i * w e j = 0
      by_cases h : e.card = 2 ∧ i ∈ e
      · have out : j ∉ e := by
          intro hj
          exact diff (eq_of_subset_of_card_le
            (insert_subset h.2 (singleton_subset_iff.mpr hj)) (by rw [h.1,card_pair ne])).symm
        simp [w,out]
      · simp [w,h]
    · simp
  change ∑ d, (p d i - p d j)^2 = _
  simp_rw [sub_sq, mul_assoc (2 : ℝ)]
  rw [sum_add_distrib,sum_sub_distrib,← mul_sum,dot,norm,norm]
  ring

end Inference
