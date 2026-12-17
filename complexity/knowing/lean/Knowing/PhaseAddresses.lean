import Knowing.OnlineWeights
import Knowing.CorrectedSweep

/-! # Grouping the amplitude coordinates at each address -/

noncomputable section
namespace Knowing.SparseQueries
open Finset
open scoped Classical

open MarkedOracle.Hybrid

variable {J R C : Type} [Fintype J] [Fintype R] [Fintype C]
    [DecidableEq R] [DecidableEq C]

/-- The address of a basis vector, or none for the invariant sector. -/
abbrev Locations (J R C : Type) := J → Option (R × C)

def signAt (x : Word R C) (p : Option (R × C)) : Bool :=
  match p with
  | some (i,j) => decide (x i = some j)
  | none => false

def learned (x : Word R C) (A : R → Finset C) (p : Option (R × C)) : Bool :=
  match p with
  | some (i,j) => decide (x i = some j ∧ j ∈ A i)
  | none => false

def allocated (L : Locations J R C) (H : ℝ) (v : J → ℝ) (i : R) (j : C) :=
  ∑ q, if L q = some (i,j) then H * (v q)^2 else 0

variable {L : Locations J R C} {H : ℝ} {v : J → ℝ} {x y : Word R C}
    {A B : R → Finset C}

omit [Fintype J] [Fintype R] [Fintype C] [DecidableEq R] in
theorem learned_same (same : Same A x y) : learned x A = learned y A := by
  funext p
  rcases p with _ | ⟨i,j⟩
  · rfl
  by_cases h : j ∈ A i
  · simp [learned,h,same i j h]
  simp [learned,h]

omit [Fintype J] [Fintype R] [Fintype C] [DecidableEq R] in
theorem missing_at (sub : ∀ i, A i ⊆ B i) (p : Option (R × C))
    (diff : signAt x p ≠ learned x B p) :
    signAt x p ≠ learned x A p := by
  rcases p with _ | ⟨i,j⟩
  · contradiction
  by_cases h : j ∈ A i
  · simp [learned,signAt,sub i h] at diff
  by_cases u : x i = some j <;> simp_all [signAt,learned]

omit [Fintype R] [Fintype C] in
theorem alloc_pos (h : 0 ≤ H) (L : Locations J R C) (v : J → ℝ) (i : R) (j : C) :
    0 ≤ allocated L H v i j :=
  sum_nonneg fun _ _ => by split <;> positivity

theorem alloc_sum (h : 0 ≤ H) (L : Locations J R C) (norm : mass v univ ≤ 1) :
    ∑ i, ∑ j, allocated L H v i j ≤ H := by
  let f (p : R × C) (q : J) := if L q = some p then H * (v q)^2 else 0
  change (∑ i, ∑ j, ∑ q, f (i,j) q) ≤ H
  rw [← Fintype.sum_prod_type (fun p => ∑ q, f p q),sum_comm]
  calc
    _ ≤ ∑ q, H*(v q)^2 := by
      refine sum_le_sum fun q _ => ?_
      cases e : L q with
      | none => simp [f,e]; positivity
      | some p => simp [f,e]
    _ ≤ _ := by
      rw [← mul_sum]
      exact mul_le_of_le_one_right h norm

theorem paid {a : Weights R C} {s : ℕ} (w : Word R C)
    (step : a s = allocated L H v) :
    ∑ i, chargeAt a s i (w i) =
      H * missed (signAt w ∘ L) (learned w (seen a (s+1)) ∘ L) v := by
  let f (i : R) (q : J) := match w i with
    | none => (0:ℝ)
    | some c => if c ∉ seen a (s+1) i ∧ L q = some (i,c) then H*(v q)^2 else 0
  have eq (i : R) : chargeAt a s i (w i) = ∑ q, f i q := by
    cases e : w i with
    | none => simp [f,e,chargeAt]
    | some c =>
      by_cases h : c ∈ seen a (s+1) i <;> simp [f,e,h,step,allocated,chargeAt]
  simp_rw [eq]
  rw [sum_comm,missed,mul_sum]
  refine sum_congr rfl fun q _ => ?_
  simp only [Function.comp_apply]
  rcases (show ∃ u, L q = u from ⟨_,rfl⟩) with ⟨_|⟨r,c⟩,e⟩
  · rw [show ∑ i, f i q = 0 from sum_eq_zero (fun i _ => by cases h : w i <;> simp [f,h,e])]
    simp [signAt,learned,e]
  · rw [sum_eq_single r]
    · cases h : w r with
      | none => simp [f,e,h,signAt,learned]
      | some u =>
        by_cases a₁ : u = c
        · subst u
          by_cases a₂ : c ∈ seen a (s+1) r <;> simp [f,e,h,signAt,learned,a₂]
        simp [f,e,h,signAt,learned,a₁,Ne.symm a₁]
    · intro i _ ne
      cases h : w i <;> simp [f,h,e,Ne.symm ne]
    simp

end Knowing.SparseQueries
