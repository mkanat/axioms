import Knowing.MassTrade

/-! # Paying for rare small supports at the mean scale -/

noncomputable section
namespace Knowing.Capacity
open Finset
open scoped Classical

variable {x a q k : ℕ}

def cutoff (x : ℕ) := 2^(x/4)

theorem below (h : 0 < gap (x+1) (a+1)) : a+1 ≤ cutoff x := by
  have cost : bits (a+1) ≤ x/4 := by unfold gap at h; omega
  have e : a+2 ≤ 2^bits (a+1) := Nat.le_pow_clog (by decide) _
  exact (Nat.le_succ _).trans (e.trans (Nat.pow_le_pow_right (by decide) cost))

theorem small_charge (x : ℕ) : (x+1)*cutoff x*cutoff x ≤ 4*2^x := by
  have e : x/4+1 ≤ cutoff x := Nat.lt_pow_self (by decide)
  apply le_trans (Nat.mul_le_mul_right _ (Nat.mul_le_mul_right _
    (show x+1 ≤ 4*cutoff x by omega)))
  unfold cutoff
  rw [mul_assoc,mul_assoc,← pow_add,← pow_add]
  exact Nat.mul_le_mul_left _ (Nat.pow_le_pow_right (by decide) (by omega))

theorem loss_at (many : 2^x * layer q k ≤ moment q k) (a : ℕ)
    (m : a ∈ range (cutoff x)) :
    multiplicity q k a * gap (x+1) (a+1) * cutoff x ≤ 4*layer q k := by
  let V := layer q k
  let T := moment q k
  let P := multiplicity q k a
  let t := cutoff x
  let g := gap (x+1) (a+1)
  have pos : 0 < V := positive_layer q k
  have le : a+1 ≤ t := mem_range.mp m
  have ge : g ≤ x+1 := Nat.sub_le ..
  have cap : (a+1)*g*t ≤ 4*2^x := by
    apply le_trans _ (small_charge x)
    rw [mul_comm (x+1)]
    exact Nat.mul_le_mul_right _ (Nat.mul_le_mul le ge)
  apply Nat.le_of_mul_le_mul_right _ (show 0 < 2^x * V by positivity)
  calc
    _ ≤ P*g*t*T := Nat.mul_le_mul_left _ many
    _ = (P*T)*g*t := by ring
    _ ≤ ((a+1)*V^2)*g*t := Nat.mul_le_mul_right _ (Nat.mul_le_mul_right _ (one_level ..))
    _ = (a+1)*g*t*V^2 := by ring
    _ ≤ 4*2^x*V^2 := Nat.mul_le_mul_right _ cap
    _ = 4*V*(2^x*V) := by ring

theorem lost (many : 2^x * layer q k ≤ moment q k) :
    losses (x+1) q k ≤ 4*layer q k := by
  let f := fun a => multiplicity q k a * gap (x+1) (a+1)
  have p : losses (x+1) q k ≤ ∑ a ∈ range (k+1), f a :=
    (Nat.le_add_right ..).trans_eq (prices (fun i => gap (x+1) (i+1)) q k)
  have sub : (∑ a ∈ range (k+1), f a) ≤ ∑ a ∈ range (cutoff x), f a := by
    calc
      _ = ∑ a ∈ (range (k+1)).filter (fun a => 0 < gap (x+1) (a+1)), f a := by
        refine (sum_subset (filter_subset ..) (fun i h no => ?_)).symm
        have z : ¬0 < gap (x+1) (i+1) := fun m => no (mem_filter.mpr ⟨h,m⟩)
        simp [f,Nat.eq_zero_of_not_pos z]
      _ ≤ _ := sum_le_sum_of_subset fun _ h => mem_range.mpr (below (mem_filter.mp h).2)
  apply (p.trans sub).trans
  apply Nat.le_of_mul_le_mul_right _ (show 0 < cutoff x by unfold cutoff; positivity)
  rw [sum_mul]
  exact (sum_le_sum (loss_at many)).trans_eq (by simp [mul_comm])

end Knowing.Capacity
