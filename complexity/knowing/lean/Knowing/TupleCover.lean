import Mathlib.Data.Fintype.BigOperators
import Mathlib.Data.Fintype.Pi
import Mathlib.Data.Finset.Max
import Mathlib.Tactic.Linarith
import Mathlib.Algebra.Order.BigOperators.Group.Finset

/-! # From certificates for each tuple to a cover of all questions -/

noncomputable section
namespace Knowing.Packing.Smaller
open Finset
open scoped Classical

variable {E L : Type} {r B : ℕ}
variable (ok : E → L → Prop) (U : Finset E) (F : Finset L)

def handles (r : ℕ) :=
  ∀ f : Fin r → E, (∀ i, f i ∈ U) → ∃ b ∈ F, ∀ i, ok (f i) b

theorem popular (pop : F.Nonempty) (pos : 0 < r)
    (joint : handles ok U F r) (few : F.card ≤ B^r) :
    ∃ b ∈ F, U.card ≤ B * (U.filter (fun e => ok e b)).card := by
  let A b := U.filter (fun e => ok e b)
  let tuples (V : Finset E) := Fintype.piFinset (fun _ : Fin r => V)
  have total (V : Finset E) : (tuples V).card = V.card^r := by
    simp [tuples,Fintype.card_piFinset]
  have cover : tuples U ⊆ F.biUnion fun b => tuples (A b) := by
    intro x hx
    obtain ⟨b,hb,h⟩ := joint x (Fintype.mem_piFinset.mp hx)
    exact mem_biUnion.mpr ⟨b,hb,Fintype.mem_piFinset.mpr fun i =>
      mem_filter.mpr ⟨Fintype.mem_piFinset.mp hx i,h i⟩⟩
  obtain ⟨b,hb,maximal⟩ := F.exists_max_image (fun b => (A b).card) pop
  have cap := (card_le_card cover).trans
    (card_biUnion_le_card_mul _ _ ((A b).card ^ r) (fun a ha =>
      (total _).trans_le (Nat.pow_le_pow_left (maximal a ha) r)))
  rw [total] at cap
  have h := cap.trans (Nat.mul_le_mul_right _ few)
  rw [← mul_pow] at h
  exact ⟨b,hb,le_of_not_gt (fun gt => h.not_gt (Nat.pow_lt_pow_left gt pos.ne'))⟩

def missed (C : Finset L) := U.filter fun e => ∀ b ∈ C, ¬ok e b

theorem add_one (C : Finset L) (b : L) :
    (missed ok U (insert b C)).card +
      ((missed ok U C).filter (fun e => ok e b)).card = (missed ok U C).card := by
  have rem : missed ok U (insert b C) = (missed ok U C).filter (fun e => ¬ok e b) := by
    ext
    simp only [missed,mem_filter,forall_mem_insert,and_left_comm,and_comm]
  rw [rem,add_comm]
  exact card_filter_add_card_filter_not ..

theorem round_bound (pop : F.Nonempty) (pos : 0 < r)
    (joint : handles ok U F r) (few : F.card ≤ B^r) (u : ℕ) :
    ∃ C ⊆ F, C.card ≤ u ∧ (B+u)*(missed ok U C).card ≤ B*U.card := by
  induction u with
  | zero => exact ⟨∅,empty_subset _,by simp [missed]⟩
  | succ u ih =>
    obtain ⟨C,sub,width,le⟩ := ih
    have localOk : handles ok (missed ok U C) F r :=
      fun x hx => joint x (fun i => (mem_filter.mp (hx i)).1)
    obtain ⟨b,hb,gain⟩ := popular _ _ _ pop pos localOk few
    have eq := add_one ok U C b
    refine ⟨insert b C,insert_subset hb sub,(card_insert_le ..).trans (by omega),?_⟩
    apply le_trans _ le
    have more : (missed ok U (insert b C)).card ≤ (missed ok U C).card := by omega
    nlinarith only [Nat.mul_le_mul_left u more,gain,congrArg (B*·) eq,more]


theorem rounds (pop : F.Nonempty) (pos : 0 < r) (start : 0 < B)
    (joint : handles ok U F r) (few : F.card ≤ B^r) (h : ℕ) :
    ∃ C ⊆ F, C.card ≤ h*B ∧ 2^h*(missed ok U C).card ≤ U.card := by
  induction h with
  | zero => exact ⟨∅,empty_subset _,by simp [missed]⟩
  | succ h ih =>
    obtain ⟨C,sub,width,le⟩ := ih
    have localOk : handles ok (missed ok U C) F r :=
      fun x hx => joint x (fun i => (mem_filter.mp (hx i)).1)
    obtain ⟨D,hd,cd,cut⟩ := round_bound _ _ _ pop pos localOk few B
    have same : missed ok (missed ok U C) D = missed ok U (C ∪ D) := by
      ext; simp only [missed,mem_filter,and_assoc,forall_mem_union]
    rw [same,← mul_two, mul_assoc] at cut
    have half := Nat.le_of_mul_le_mul_left cut start
    refine ⟨C ∪ D,union_subset sub hd,(card_union_le ..).trans ?_,?_⟩
    · rw [Nat.succ_mul]
      exact Nat.add_le_add width cd
    rw [pow_succ,mul_assoc]
    exact (Nat.mul_le_mul_left _ half).trans le

theorem all_covered {h : ℕ} (pop : F.Nonempty) (pos : 0 < r) (start : 0 < B)
    (joint : handles ok U F r) (few : F.card ≤ B^r) (steps : U.card < 2^h) :
    ∃ C ⊆ F, C.card ≤ h*B ∧ ∀ e ∈ U, ∃ c ∈ C, ok e c := by
  obtain ⟨C,hc,c,le⟩ := rounds ok U F pop pos start joint few h
  refine ⟨C,hc,c,?_⟩
  intro e he
  by_contra! bad
  have z : 0 < (missed ok U C).card := card_pos.mpr ⟨e,mem_filter.mpr ⟨he,bad⟩⟩
  exact steps.not_ge ((Nat.le_mul_of_pos_right _ z).trans le)

end Knowing.Packing.Smaller
