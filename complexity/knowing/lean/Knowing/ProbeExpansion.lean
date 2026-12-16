import Knowing.SparsePaths
import Knowing.SparseVote
import Mathlib.Data.Nat.Choose.Sum

/-! # Cancellation on the incorrect paths of an adaptive computation -/

noncomputable section
namespace Knowing.Probes
open Blocks Fast Finset
open scoped Classical

open Patterns

abbrev Output := Word → Word → Bool
abbrev Term := Sheet × Sheet

def terms (q k : ℕ) := small (range q) k ×ˢ small (range q) k

def support (ask : Processor) (x : Word) (t : Term) : Addresses :=
  (t.1 ∪ t.2).image (address ask x t.1)

def coeff (post : Output) (x : Word) (q : ℕ) (t : Term) : ℤ :=
  if t.2 ∩ t.1 = ∅ then Pairs.sign (post x (flags q t.1)) * (-1)^t.2.card else 0

variable {q k : ℕ} {y z : Sheet} {A : Addresses} {ask : Processor} {x : Word}

theorem term_limit (q k : ℕ) :
    (terms q k).card ≤ ((q+k).choose k)^2 := by
  have b := count_small (range q) k
  rw [card_range] at b
  rw [terms,card_product,sq]
  exact Nat.mul_le_mul b b

theorem support_limit {t : Term} (h : t ∈ terms q k) :
    (support ask x t).card ≤ q := by
  obtain ⟨a,b⟩ := mem_product.mp h
  exact card_image_le.trans ((card_le_card
    (union_subset (mem_small.mp a).1 (mem_small.mp b).1)).trans_eq (card_range q))

theorem support_iff (hy : y ⊆ range q) (hz : z ⊆ range q) :
    support ask x (y,z) ⊆ A ↔
      y ⊆ marked q A ask x y ∧ z ⊆ marked q A ask x y := by
  let f := address ask x y
  have eq {u : Sheet} (sub : u ⊆ range q) :
      u ⊆ marked q A ask x y ↔ ∀ j ∈ u, f j ∈ A :=
    ⟨fun h _ hj => (mem_filter.mp (h hj)).2,fun h _ hj => mem_filter.mpr ⟨sub hj,h _ hj⟩⟩
  rw [eq hy,eq hz]
  change (y ∪ z).image f ⊆ A ↔ _
  simp only [image_union,union_subset_iff,image_subset_iff]

theorem one_path (post : Output) (hy : y ∈ small (range q) k)
    (few : y ⊆ marked q A ask x y → (marked q A ask x y).card ≤ k) :
    (∑ z ∈ small (range q) k, if support ask x (y,z) ⊆ A then coeff post x q (y,z) else 0) =
      if y = marked q A ask x y then Pairs.sign (post x (flags q y)) else 0 := by
  let V := marked q A ask x y
  by_cases sub : y ⊆ V
  · have each (z : Sheet) (hz : z ∈ small (range q) k) :
        (if support ask x (y,z) ⊆ A then coeff post x q (y,z) else 0) =
          if z ⊆ V \ y then Pairs.sign (post x (flags q y)) * (-1 : ℤ)^z.card else 0 := by
      simp only [support_iff (mem_small.mp hy).1 (mem_small.mp hz).1,subset_sdiff]
      change (if y ⊆ V ∧ z ⊆ V then coeff post x q (y,z) else 0) = _
      simp only [coeff,sub,disjoint_iff_inter_eq_empty, true_and]
      split_ifs <;> grind
    have eq : (small (range q) k).filter (fun z => z ⊆ V \ y) = (V \ y).powerset := by
      ext z
      rw [mem_filter,mem_powerset]
      refine and_iff_right_of_imp (fun hz => mem_small.mpr ⟨?_,?_⟩)
      · exact hz.trans (sdiff_subset.trans (filter_subset _ _))
      · exact (card_le_card (hz.trans sdiff_subset)).trans (few sub)
    rw [sum_congr rfl each,← sum_filter,eq,← mul_sum,sum_powerset_neg_one_pow_card]
    have e : V \ y = ∅ ↔ y = V :=
      sdiff_eq_empty_iff_subset.trans ⟨fun h => Subset.antisymm sub h,fun h => h ▸ Subset.rfl⟩
    by_cases b : y = V
    · rw [ite_eq_left (e.mpr b),ite_eq_left b,mul_one]
    · rw [ite_eq_right (mt e.mp b),ite_eq_right b,mul_zero]
  · rw [ite_eq_right (show y ≠ marked q A ask x y from fun e => sub (e ▸ Subset.rfl))]
    apply sum_eq_zero
    intro z hz
    rw [ite_eq_right (fun e => sub ((support_iff (mem_small.mp hy).1
      (mem_small.mp hz).1).mp e).1)]

theorem expanded (post : Output) (light : ∀ y, y ⊆ marked q A ask x y → (marked q A ask x y).card ≤ k) :
    (∑ t ∈ terms q k, if support ask x t ⊆ A then coeff post x q t else 0) =
      Pairs.sign (post x (transcript (lookup A) ask x q)) := by
  rw [terms,sum_product]
  let w := transcript (lookup A) ask x q
  obtain ⟨realPath,unique⟩ := consistent light
  rw [sum_eq_single_of_mem (printed w) realPath,one_path post realPath (light _),
    ite_eq_left ((unique _ realPath).mpr rfl)]
  have exact_word : flags q (printed w) = w := by
    have len : w.length = q := length_transcript ..
    rw [← len,flags_print]
  · exact congrArg (Pairs.sign ∘ post x) exact_word
  intro y hy ny
  rw [one_path post hy (light _),ite_eq_right (mt (unique y hy).mp ny)]

end Knowing.Probes
