import Knowing.FlatErrors
import Mathlib.Data.Fintype.Pi

/-! # The second moment for independent choices on a finite set -/

noncomputable section
namespace Knowing.Routing
open Finset
open scoped Classical

variable {J G : Type} [Fintype J] [DecidableEq J] [Fintype G] [Nonempty G]

private def fresh (j : J) (G : Type) : Equiv.Perm ((J → G) × G) :=
  let s := fun p : (J → G) × G => (Function.update p.1 j p.2,p.1 j)
  have undo : Function.Involutive s := by rintro ⟨w,g⟩; simp [s]
  ⟨s,s,undo,undo⟩

omit [Nonempty G] in
private theorem replace_one (f : (J → G) → ℝ) (j : J) :
    ∑ w : J → G, ∑ a : G, f (Function.update w j a) =
      Fintype.card G * ∑ w, f w := by
  calc
    _ = ∑ p : (J → G) × G, f p.1 := by
      rw [← Fintype.sum_prod_type' (fun x a => f (Function.update x j a))]
      exact Fintype.sum_equiv (fresh j G) _ _ (fun _ => rfl)
    _ = _ := by simp [Fintype.sum_prod_type,mul_sum]

private theorem cross (f : J → G → ℝ) (mean : ∀ j, ∑ g, f j g = 0)
    {j k : J} (ne : k ≠ j) :
    ∑ w : J → G, f j (w j) * f k (w k) = 0 := by
  have pos : 0 < (Fintype.card G : ℝ) := Nat.cast_pos.mpr Fintype.card_pos
  apply mul_left_cancel₀ pos.ne'
  rw [← replace_one (fun w => f j (w j) * f k (w k)) j]
  simp only [Function.update_self,Function.update_of_ne ne,← sum_mul,mean,zero_mul,
    sum_const_zero,mul_zero]

theorem variance (f : J → G → ℝ) (mean : ∀ j, ∑ g, f j g = 0)
    (small : ∀ j g, (f j g)^2 ≤ 1) :
    ∑ w : J → G, (∑ j, f j (w j))^2 ≤
      (Fintype.card J : ℝ) * Fintype.card (J → G) := by
  have row (j : J) :
      ∑ k, ∑ w : J → G, f j (w j) * f k (w k) ≤ (Fintype.card (J → G) : ℝ) := by
    rw [sum_eq_single_of_mem j (mem_univ _) (fun k _ h => cross f mean h)]
    simpa [sq] using sum_le_sum (s:=univ) fun (w : J → G) _ => small j (w j)
  simp_rw [sq,sum_mul_sum]
  rw [sum_comm]
  calc
    _ ≤ ∑ _j : J, (Fintype.card (J → G) : ℝ) :=
      sum_le_sum fun j _ => by rw [sum_comm]; exact row j
    _ = _ := by simp


variable {N : Type} [Fintype N]

omit [DecidableEq J] [Nonempty G] in
private theorem absolute_loss (f : N → ℝ) :
    (∑ i, |f i|)^2 ≤ (Fintype.card N : ℝ) * ∑ i, (f i)^2 := by
  simpa using sum_mul_sq_le_sq_mul_sq univ (fun _ : N => (1:ℝ)) (fun i => |f i|)

/-- Independence is across trials. The errors at two coordinates in
the same trial can have arbitrary correlations. -/
theorem deviations (f : J → N → G → ℝ) (mean : ∀ j i, ∑ g, f j i g = 0)
    (small : ∀ j i g, (f j i g)^2 ≤ 1) :
    ∑ w : J → G, (∑ i, |∑ j, f j i (w j)|)^2 ≤
      (Fintype.card N : ℝ)^2 * Fintype.card J * Fintype.card (J → G) := by
  calc
    _ ≤ ∑ w : J → G, (Fintype.card N : ℝ) * ∑ i, (∑ j, f j i (w j))^2 :=
      sum_le_sum fun w _ => absolute_loss (fun i => ∑ j, f j i (w j))
    _ ≤ (Fintype.card N : ℝ) *
        ∑ _i : N, (Fintype.card J : ℝ) * Fintype.card (J → G) := by
      rw [← mul_sum,sum_comm]
      exact mul_le_mul_of_nonneg_left (sum_le_sum fun i _ =>
        variance (fun j => f j i) (fun j => mean j i) (fun j => small j i)) (by positivity)
    _ = _ := by simp; ring

end Knowing.Routing
