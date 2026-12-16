import Knowing.TableDraw
import Mathlib.Data.Nat.Choose.Bounds

/-! # How many polynomial graphs can a specified set of cells certify? -/

noncomputable section
namespace Knowing.Packing.Split
open Finset Inversions
open scoped Classical

open Cslib.Circuits.Monotone.RealWPluck

variable {l : ℕ}

def through (R : Finset (Cells l)) : Finset (Vector l) :=
  univ.filter fun p => R ⊆ hrGraph 2 l p

theorem through_count (big : 10 ≤ l) (R : Finset (Cells l))
    (ok : IsValid R) (few : R.card ≤ 2*l) :
    (through R).card * (hrQ 2 l)^R.card = (hrQ 2 l)^(2*l) := by
  have p := hrPolyProb_subset_hrGraph (hrCol_lt_hrQ (by decide : 2 ≤ 2) big).le R ok few
  have h : (through R).card / ((hrQ 2 l : ℝ) ^ (2*l)) = ((hrQ 2 l:ℝ)^R.card)⁻¹ := by
    simp only [through,card_filter,Nat.cast_sum,Nat.cast_ite,Nat.cast_one,Nat.cast_zero,
      hrPolyProb,hrD] at p ⊢
    refine Eq.trans ?_ p
    apply congrArg (fun x : ℝ => x / ((hrQ 2 l:ℝ) ^ (2*l)))
    exact sum_congr rfl (fun i _ => by by_cases a : R ⊆ hrGraph 2 l i <;> simp [a])
  have pos := hrQ_pos 2 l
  rw [← one_div,div_eq_div_iff (by positivity) (by positivity),one_mul] at h
  exact_mod_cast h

theorem through_bound (big : 10 ≤ l) (R : Finset (Cells l)) :
    (through R).card * R.card.choose l ≤ (hrQ 2 l)^l := by
  by_cases empty : through R = ∅
  · simp [empty]
  obtain ⟨p,hp⟩ := ne_empty_iff_nonempty.mp empty
  have sub := (mem_filter.mp hp).2
  have ok := isValid_subset sub (isValid_hrGraph 2 l p)
  have few := card_le_card sub
  rw [hrGraph_card] at few
  have le := few.trans (hrCol_lt_hrQ (by decide : 2 ≤ 2) big).le
  by_cases small : R.card < l
  · simp [Nat.choose_eq_zero_of_lt small]
  by_cases enough : R.card ≤ 2*l
  · obtain ⟨t,ht⟩ := Nat.exists_eq_add_of_le (le_of_not_gt small)
    have eq := through_count big R ok enough
    have lt : (through R).card * (hrQ 2 l)^t = (hrQ 2 l)^l := by
      apply Nat.eq_of_mul_eq_mul_right (pow_pos (hrQ_pos 2 l) l)
      rw [mul_assoc,← pow_add,← pow_add,add_comm t,← ht,← two_mul]
      exact eq
    rw [← lt,← Nat.choose_symm (le_of_not_gt small),show R.card-l=t by omega]
    exact Nat.mul_le_mul_left _ ((Nat.choose_le_pow ..).trans (Nat.pow_le_pow_left le _))
  obtain ⟨T,subT,cardT⟩ := exists_subset_card_eq (le_of_not_ge enough)
  have eq := through_count big T (isValid_subset subT ok) cardT.le
  rw [cardT] at eq
  have uniq : (through T).card = 1 := Nat.eq_of_mul_eq_mul_right
    (pow_pos (hrQ_pos 2 l) (2*l)) (eq.trans (one_mul _).symm)
  have mono : through R ⊆ through T := fun _ h =>
    mem_filter.mpr ⟨mem_univ _,subT.trans (mem_filter.mp h).2⟩
  exact (Nat.mul_le_mul_right _ (card_le_card mono)).trans
    (by rw [uniq,one_mul]; exact (Nat.choose_le_pow ..).trans (Nat.pow_le_pow_left le _))

end Knowing.Packing.Split
