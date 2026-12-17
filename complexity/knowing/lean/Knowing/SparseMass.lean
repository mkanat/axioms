import Knowing.RecordHits
import Knowing.Coins

/-! # A weighted count of records with few owners and small total multiplicity -/

noncomputable section
namespace Knowing.Capacity
open Finset
open scoped Classical

variable {c N b : ℕ} {I : Type} [Fintype I] {d : ℝ}

def charge (c : ℕ) (d : ℝ) := 2*c*d^2
def rate (d : ℝ) := 1 + 1/d
def weight (d : ℝ) (x : Option (Field c N)) : ℝ :=
  (charge c d)⁻¹ ^ occupied x * (d/(d+1))^amount x

theorem series (hd : 0 < d) (N : ℕ) :
    ∑ i : Fin N, (d/(d+1))^(i.val+1) ≤ d := by
  rw [Fin.sum_univ_eq_sum_range (fun n => (d/(d+1))^(n+1))]
  induction N with
  | zero => simpa using hd.le
  | succ N ih =>
    rw [sum_range_succ']
    simp_rw [pow_succ' _ (_+1)]
    rw [← mul_sum,pow_one]
    calc
      _ ≤ d/(d+1)*d + d/(d+1) := by gcongr
      _ = d := by field_simp

theorem weight_sum (hc : 0 < c) (hd : 0 < d) (N : ℕ) :
    ∑ x : Option (Field c N), weight d x ≤ rate d := by
  rw [Fintype.sum_option]
  have emp : weight d (c:=c) (N:=N) none = 1 := by simp [weight,occupied,amount]
  have some_sum : (∑ x : Field c N, weight d (some x)) =
      (2*c*(charge c d)⁻¹) * ∑ i : Fin N, (d/(d+1))^(i.val+1) := by
    simp only [Field,Fintype.sum_prod_type,weight,occupied,amount,Option.elim,pow_one,
      sum_const,card_univ,Fintype.card_bool,Fintype.card_fin,nsmul_eq_mul,← mul_sum]
    push_cast
    ring
  rw [emp,some_sum,rate]
  have pos : 0 < charge c d := by unfold charge; positivity
  have exactCost : 2*c*(charge c d)⁻¹*d = 1/d := by
    unfold charge
    field_simp
  have bound := (mul_le_mul_of_nonneg_left (series hd N)
    (show 0 ≤ 2*c*(charge c d)⁻¹ by positivity)).trans_eq exactCost
  linarith

theorem charge_one (hc : 0 < c) (hd : 1 ≤ d) : 1 ≤ charge c d := by
  have pos : (1:ℝ) ≤ c := by exact_mod_cast hc
  apply le_trans (b:=2*1*1^2) (by norm_num)
  unfold charge
  gcongr

theorem enough (hc : 0 < c) (hd : 1 ≤ d) {r : Row I c} (ok : Allowed r b) :
    1 ≤ charge c d ^ b * rate d ^ Fintype.card I * ∏ i, weight d (r i) := by
  have cd := charge_one hc hd
  have pos : 0 < d := by linarith
  have rd : 1 ≤ rate d := by unfold rate; simp; positivity
  have beta : d/(d+1) = (rate d)⁻¹ := by unfold rate; field_simp
  have pos1 : 0 < charge c d := by linarith
  have pos2 : 0 < rate d := by linarith
  simp only [weight,beta,prod_mul_distrib,prod_pow_eq_pow_sum]
  rw [inv_pow,inv_pow,← mul_inv_rev,mul_comm ((rate d)^_),← div_eq_mul_inv]
  apply (one_le_div (by positivity)).mpr
  exact mul_le_mul (pow_le_pow_right₀ cd ok.1) (pow_le_pow_right₀ rd ok.2)
    (by positivity) (by positivity)


def archive (I : Type) [Fintype I] (c b : ℕ) :=
  (univ : Finset (Row I c)).filter (fun r => Allowed r b)

theorem record_count (I : Type) [Fintype I] (b : ℕ) (hc : 0 < c) (hd : 1 ≤ d) :
    ((archive I c b).card : ℝ) ≤ charge c d ^ b * (rate d ^ Fintype.card I)^2 := by
  let N := Fintype.card I
  let W := fun r : Row I c => ∏ i, weight d (r i)
  let P := charge c d ^ b * rate d ^ N
  have hd' : 0 < d := by linarith
  have cd : 0 < charge c d := by unfold charge; positivity
  have rd : 0 < rate d := by unfold rate; positivity
  have nonneg (r : Row I c) : 0 ≤ W r := prod_nonneg fun i _ => by unfold weight; positivity
  have all : (∑ r, W r) ≤ rate d ^ N := by
    rw [show (∑ r, W r) = ∏ _ : I, ∑ x : Option (Field c N), weight d x from
      (Fintype.prod_sum (fun _ : I => weight (c:=c) (N:=N) d)).symm,prod_const,card_univ]
    exact pow_le_pow_left₀ (sum_nonneg (fun _ _ => by unfold weight; positivity))
      (weight_sum hc hd' N) _
  calc
    _ = ∑ _r ∈ archive I c b, (1:ℝ) := by simp
    _ ≤ ∑ r ∈ archive I c b, P * W r :=
      sum_le_sum fun _ h => enough hc hd (mem_filter.mp h).2
    _ = P * ∑ r ∈ archive I c b, W r := (mul_sum ..).symm
    _ ≤ P * rate d ^ N := mul_le_mul_of_nonneg_left
      ((sum_le_sum_of_subset_of_nonneg (subset_univ _) (fun r _ _ => nonneg r)).trans all)
      (by unfold P; positivity)
    _ = _ := by rw [sq,← mul_assoc]

end Knowing.Capacity
