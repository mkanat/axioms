import Knowing.ValueTrigger

/-! # Summing a geometric upper bound for the distribution of certificate lengths -/

noncomputable section
namespace Knowing.Packing.Local
open Knowing.Packing.Smaller
open Finset
open scoped Classical

variable {I : Type} {K N : ℕ}

theorem geometric (b : ℕ → ℕ) (big : 2 ≤ K)
    (tail : ∀ j, K^(j+1)*b j ≤ N) (i m : ℕ) :
    K^(i+1)*(∑ j ∈ range m, b (i+j)) ≤ 2*N := by
  induction m generalizing i with
  | zero => simp
  | succ m ih =>
    have le := ih (i+1)
    have step : K^(i+1)*(∑ j ∈ range m, b (i+1+j)) ≤ N := by
      rw [pow_succ _ (i+1),mul_comm _ K,mul_assoc] at le
      exact Nat.le_of_mul_le_mul_left
        ((Nat.mul_le_mul_right _ big).trans le) (by decide)
    rw [sum_range_succ',mul_add,add_zero,two_mul]
    refine Nat.add_le_add (le_trans ?_ step) (tail i)
    apply Nat.mul_le_mul_left
    exact sum_le_sum fun j _ => le_of_eq (congrArg b (by omega))

theorem layer_total (J : Finset I) (len : I → ℕ) (D : ℕ) (width : ∀ i ∈ J, len i ≤ D) :
    (∑ i ∈ J, len i) = ∑ j ∈ range D, (J.filter fun i => j < len i).card := by
  simp_rw [card_filter]
  rw [sum_comm]
  apply sum_congr rfl
  intro i m
  rw [← card_filter]
  have same : (range D).filter (fun j => j < len i) = range (len i) := by
    ext j
    have := width i m
    simp only [mem_filter,mem_range]
    omega
  rw [same,card_range]

theorem mean_length (J : Finset I) (len : I → ℕ) (D : ℕ) (width : ∀ i ∈ J, len i ≤ D)
    (big : 2 ≤ K) (tail : ∀ j, K^(j+1)*(J.filter fun i => j < len i).card ≤ J.card) :
    K*(∑ i ∈ J, len i) ≤ 2*J.card := by
  rw [layer_total J len D width]
  simpa using geometric (fun j => (J.filter fun i => j < len i).card) big tail 0 D

end Knowing.Packing.Local
