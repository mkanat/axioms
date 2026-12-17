import Knowing.AdaptiveOutcomes

/-! # Counting leaves by the remaining number of marks -/

noncomputable section
namespace Knowing.Capacity
open Finset
open scoped Classical

variable {q k X : ℕ}

def layer (q k : ℕ) := ∑ i ∈ range (k+1), q.choose i

theorem layer_zero (k : ℕ) : layer 0 k = 1 := by
  rw [layer,sum_range_succ']
  simp

theorem zero_layer (q : ℕ) : layer q 0 = 1 := by simp [layer]

theorem layer_add (q k : ℕ) : layer (q+1) (k+1) = layer q (k+1) + layer q k := by
  have e : layer (q+1) (k+1) = (∑ i ∈ range (k+1), (q+1).choose (i+1)) + 1 := by
    rw [layer,sum_range_succ',Nat.choose_zero_right]
  rw [e]
  have a : layer q (k+1) = (∑ i ∈ range (k+1), q.choose (i+1)) + 1 := by
    rw [layer,sum_range_succ',Nat.choose_zero_right]
  rw [a]
  simp only [Nat.choose_succ_succ',sum_add_distrib,layer]
  omega

theorem leaves_sum (q k : ℕ) : leaves q k = layer q k := by
  induction q generalizing k with
  | zero => rw [leaves,layer_zero]
  | succ q ih =>
    cases k with
    | zero => rw [leaves,zero_layer]
    | succ k => rw [leaves,layer_add,ih,ih]

theorem marked_price (f : ℕ → ℕ) (q k : ℕ) :
    costs (fun _ i => f i) q k = ∑ i ∈ range k, f (k-1-i) * q.choose (i+1) := by
  induction q generalizing k with
  | zero => simp [costs]
  | succ q ih =>
    cases k with
    | zero => simp [costs]
    | succ k =>
      have u : (∑ i ∈ range (k+1), f (k-i)*q.choose i) =
          (∑ i ∈ range k, f (k-1-i)*q.choose (i+1)) + f k := by
        rw [sum_range_succ']
        simp [Nat.sub_sub,add_comm]
      rw [costs,ih,ih]
      simp only [Nat.add_sub_cancel,Nat.choose_succ_succ',mul_add,sum_add_distrib,u]
      omega

def multiplicity (q k a : ℕ) := q.choose (k-a)

theorem prices (f : ℕ → ℕ) (q k : ℕ) :
    costs (fun _ i => f i) q k + f k =
      ∑ a ∈ range (k+1), multiplicity q k a * f a := by
  rw [marked_price,sum_range_succ]
  simp only [multiplicity,Nat.sub_self,Nat.choose_zero_right,one_mul]
  congr 1
  rw [← sum_range_reflect (fun a => q.choose (k-a) * f a)]
  apply sum_congr rfl
  intro i hi
  have := mem_range.mp hi
  rw [show k-(k-1-i) = i+1 by omega,mul_comm]

theorem total (q k : ℕ) : ∑ a ∈ range (k+1), multiplicity q k a = layer q k := by
  unfold layer multiplicity
  rw [← sum_range_reflect (fun a => q.choose a)]
  simp

theorem positive_layer (q k : ℕ) : 0 < layer q k := by
  rw [layer,sum_range_succ',Nat.choose_zero_right]
  omega

def heights := costs (fun h _ => h)
def losses (X) := costs (fun _ i => gap X (i+1))

theorem payment_bound (X q k : ℕ) :
    payment X q k + 11 =
      effort q k + 12*leaves q k + 2*heights q k + 2*losses X q k := by
  rw [← cost_eq]
  induction q generalizing k with
  | zero => simp [payment,leaves,heights,losses,costs]
  | succ q ih =>
    cases k with
    | zero => simp [payment,leaves,heights,losses,costs]
    | succ k =>
      have l := ih (k+1)
      have r := ih k
      unfold heights losses at *
      rw [payment_succ,leaves,costs,costs,costs,localCost]
      omega

end Knowing.Capacity
