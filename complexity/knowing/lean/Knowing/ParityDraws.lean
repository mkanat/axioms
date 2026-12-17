import Knowing.LayeredBoard

/-! # Sampling a few columns with random binary coefficients -/

noncomputable section
namespace Knowing.SparseParity
open Finset
open scoped Classical

open Blocks Batch Hash Pairs
variable {m K l : ℕ} {J : Type}

def column (v : Board m) (a : Fin l → Word) (i : Fin m) : Masks l :=
  fun j => entry v (a j) i

def sample (v : Board m) (a : Fin l → Word) (y : Masks l) : Masks m :=
  fun i => column v a i ⬝ᵥ y

def active (a : Fin l → Word) (y : Masks l) :=
  (univ.image a).filter fun c => (∑ j ∈ univ.filter (fun j => a j = c), y j) = true

theorem realizable (v : Board m) (a : Fin l → Word) (y : Masks l) :
    FitsOn v univ l (sample v a y) := by
  have sub : (active a y).card ≤ l :=
    (card_filter_le ..).trans (card_image_le.trans (by simp))
  refine ⟨active a y,sub,fun i _ => ?_⟩
  have ok : Set.MapsTo a ↑(univ : Bits l) ↑(univ.image a) :=
    fun j hj => mem_image_of_mem _ hj
  unfold sample dotProduct evaluate active
  rw [← sum_fiberwise_of_maps_to ok,sum_filter]
  apply sum_congr rfl
  intro c _
  let u := univ.filter (fun j => a j = c)
  have same : (∑ j ∈ u, column v a i j * y j) =
      decide (c ∈ v i) * (∑ j ∈ u, y j) := by
    rw [mul_sum]
    exact sum_congr rfl fun j hj => by rw [column,entry,(mem_filter.mp hj).2]
  rw [same]
  change decide (c ∈ v i) * (∑ j ∈ u, y j) =
    if (∑ j ∈ u, y j) = true then decide (c ∈ v i) else 0
  cases (∑ j ∈ u, y j) <;> cases (decide (c ∈ v i)) <;> rfl

theorem coin_sum (v : Board m) (a : Fin l → Word) (s : Bits m) :
    (∑ y : Masks l, sign (parity s (sample v a y))) =
      if ∀ j, parity s (entry v (a j)) ≠ true then (Fintype.card (Masks l):ℤ) else 0 := by
  let w : Masks l := ∑ i ∈ s, column v a i
  have eq : w = 0 ↔ ∀ j, parity s (entry v (a j)) ≠ true := by
    rw [funext_iff]
    refine forall_congr' fun j => ?_
    unfold w
    rw [Finset.sum_apply]
    exact Bool.eq_false_iff
  have rewrite (y : Masks l) : parity s (sample v a y) = w ⬝ᵥ y := by
    unfold parity sample
    rw [← sum_dotProduct]
  simp_rw [rewrite,← eq]
  simpa only [zero_dotProduct,show sign 0 = 1 from rfl,mul_one] using products w 0

theorem binomial_step (a b n : ℕ) : a^n * (a+n*b) ≤ (a+b)^n * a := by
  induction n with
  | zero => simp
  | succ n ih =>
    calc
      _ ≤ a^n*(a+n*b)*(a+b) := by
        rw [pow_succ,mul_assoc,mul_assoc]
        apply Nat.mul_le_mul_left
        nlinarith [Nat.zero_le (n*b*b)]
      _ ≤ _ := (Nat.mul_le_mul_right _ ih).trans_eq (by rw [pow_succ]; ring)

theorem avoid_bound {a b : ℕ} (pos : 0 < K) (few : a+b ≤ K*b) (l : ℕ) :
    2^l * a^(K*l) ≤ (a+b)^(K*l) := by
  have half : 2*a^K ≤ (a+b)^K := by
    by_cases h : a = 0
    · simp [h,zero_pow pos.ne']
    apply Nat.le_of_mul_le_mul_right _ (Nat.pos_of_ne_zero h)
    refine le_trans ?_ (binomial_step a b K)
    rw [mul_comm 2,mul_assoc]
    exact Nat.mul_le_mul_left _ (by omega)
  rw [pow_mul,pow_mul,← mul_pow]
  exact Nat.pow_le_pow_left half _

end Knowing.SparseParity
