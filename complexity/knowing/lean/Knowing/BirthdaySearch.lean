import Knowing.CrowdedColumns

/-! # A collision with constant probability for every square table with few keys -/

noncomputable section
namespace Knowing.RowSearch
open Finset
open scoped Classical

open Advice
variable {J K : Type} [Fintype J] [Nonempty J]

theorem skip_small (U : Finset (J × J)) (big : Fintype.card J ≤ U.card) :
    chance (fun f : J → J × J => ∀ i, f i ∉ U) ≤ 1/2 := by
  let n := Fintype.card J
  have pos : 0 < (n:ℝ) := by exact_mod_cast Fintype.card_pos (α:=J)
  let p := chance (fun x => x ∉ U)
  have cnt : (univ.filter fun x => x ∉ U) = univ \ U := by ext; simp
  have scale : p * (1+1/(n:ℝ)) ≤ 1 := by
    have bound : ((univ \ U).card:ℝ) + n ≤ (n:ℝ)*n := by
      exact_mod_cast (show (univ \ U).card + n ≤ n*n by
        have r := card_sdiff_add_card_eq_card (subset_univ U)
        rw [card_univ,Fintype.card_prod] at r
        unfold n
        omega)
    unfold p
    rw [chance,count_card,cnt,Fintype.card_prod,Nat.cast_mul]
    change ((univ \ U).card:ℝ) / (n*n) * (1+1/(n:ℝ)) ≤ 1
    field_simp
    nlinarith [mul_le_mul_of_nonneg_right bound pos.le]
  have power : 2 ≤ (1+1/(n:ℝ))^n := by
    have h := one_add_mul_le_pow (by linarith [show (0:ℝ) < 1/n by positivity] :
      (-2:ℝ) ≤ 1/n) n
    rwa [mul_one_div,div_self pos.ne',one_add_one_eq_two] at h
  rw [chance_pi (fun _ (x : J × J) => x ∉ U),prod_const,card_univ]
  apply (le_div_iff₀ (by norm_num : (0:ℝ)<2)).mpr
  have up : (p * (1+1/(n:ℝ)))^n ≤ 1 :=
    pow_le_one₀ (mul_nonneg (chance_nonneg _) (by positivity)) scale
  rw [mul_pow] at up
  exact (mul_le_mul_of_nonneg_left power (pow_nonneg (chance_nonneg _) _)).trans up

theorem fixed_column (a : J × J → K) (z : J) (good : useful a z) :
    Fintype.card (J → J × J) ≤ 2 * count (fun f => has_pair a (draw z f)) := by
  let P (f : J → J × J) := has_pair a (draw z f)
  have cap : chance (fun f => ¬P f) ≤ 1/2 := by
    by_cases win : has_pair a (stripe z)
    · have all (f) : P f := Classical.byContradiction fun h => (no_pair h).1 win
      simp [all,chance,count]
    exact (chance_mono fun _ h => (no_pair h).2).trans
      (skip_small _ (many_others a z good win))
  have pos : 0 < (Fintype.card (J → J × J):ℝ) := by exact_mod_cast Fintype.card_pos
  rw [chance,div_le_div_iff₀ pos (by norm_num : (0:ℝ)<2),one_mul] at cap
  have le : count (fun f => ¬P f) * 2 ≤ Fintype.card (J → J × J) := by exact_mod_cast cap
  rw [count_card] at le
  change _ ≤ 2 * count P
  rw [count_card]
  have total := card_filter_add_card_filter_not (s:=univ) P
  rw [card_univ] at total
  omega

theorem birthday [Fintype K] (a : J × J → K)
    (dense : 8*Fintype.card K ≤ Fintype.card J * Fintype.card J) :
    Fintype.card (J × (J → J × J)) ≤
      4 * count (fun p : J × (J → J × J) => has_pair a (draw p.1 p.2)) := by
  let E := univ.filter (useful a)
  let n := Fintype.card (J → J × J)
  let w (z : J) := count (fun f => has_pair a (draw z f))
  have bound : E.card * n ≤ 2 * ∑ z, w z := by
    calc
      _ = ∑ _ ∈ E, n := by simp
      _ ≤ ∑ z ∈ E, 2*w z := sum_le_sum fun z m => fixed_column a z (mem_filter.mp m).2
      _ ≤ ∑ z, 2*w z := sum_le_sum_of_subset (subset_univ _)
      _ = _ := (mul_sum ..).symm
  rw [Fintype.card_prod,count_prod]
  change Fintype.card J * n ≤ 4 * ∑ z, w z
  have cap : Fintype.card J ≤ 2*E.card := many_useful a dense
  have step := Nat.mul_le_mul_right n cap
  rw [mul_assoc] at step
  omega

end Knowing.RowSearch
