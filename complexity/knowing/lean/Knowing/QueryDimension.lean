import Knowing.EffortScale

/-! # The adaptive dimension to within an additive multiple of the number of leaves -/

noncomputable section
namespace Knowing.Capacity
open Finset
open scoped Classical

variable {q k n : ℕ}

theorem high_accuracy (big : q ≤ 4*k) {A I : Type} [Fintype I] {M : I → Finset A}
    (size : ∀ i, (M i).card ≤ k) (full : Universal M q) :
    Fintype.card I ≤ effort q k + 62 * layer q k := by
  obtain ⟨x,ideal,low⟩ := set_scale q k
  have all : labels M q = univ := by
    exact eq_univ_of_forall fun f => labels_iff.mpr (full f)
  have le := outcomes (show 0 < x+1 by omega) q size
  rw [all,card_univ,Fintype.card_fun,Fintype.card_bool] at le
  have n := (Nat.pow_le_pow_iff_right (by decide : 1 < 2)).mp le
  have h := high big
  have totalCost := payment_bound (x+1) q k
  rw [leaves_sum] at totalCost
  apply pay_back _ ideal (refund_bound q _ x)
  unfold allowanceBits at n
  omega

theorem accurate (h : Attain q k n) : n ≤ effort q k + 62*layer q k := by
  obtain ⟨A,I,_,M,rfl,s,ok⟩ := h
  by_cases big : q ≤ 4*k
  · exact high_accuracy big s ok
  have b := sparse_effort (Nat.le_of_not_ge big)
  have u := upper_general s ok
  have := positive_layer q k
  omega

theorem height_cost (q k : ℕ) :
    costs (fun h _ => 2*h+1) q k + 1 = 2*heights q k + layer q k := by
  induction q generalizing k with
  | zero => simp [costs,heights,layer_zero]
  | succ q ih =>
    cases k with
    | zero => simp [costs,heights,zero_layer]
    | succ k =>
      have r := ih k
      have l := ih (k+1)
      unfold heights at *
      rw [layer_add,costs,costs]
      omega

theorem near (q k : ℕ) : effort q k ≤ costs gain q k + 11*layer q k := by
  by_cases big : q ≤ 4*k
  · have u := high big
    have b := height_cost q k
    have h := additive q k
    omega
  have b := sparse_effort (Nat.le_of_not_ge big)
  omega

theorem sharp (q k : ℕ) :
    ∃ n, Attain q k n ∧ effort q k ≤ n + 11*layer q k ∧
      ∀ m, Attain q k m → m ≤ effort q k + 62*layer q k :=
  ⟨_,actual q k,near q k,fun _ h => accurate h⟩

end Knowing.Capacity
