import Knowing.ParitySheet
import Knowing.IndependentTests

/-! # Counting maps with few singleton buckets by encoding repeats -/

noncomputable section
namespace Knowing.SparseParity
open Finset
open scoped Classical

open Blocks Batch Hash
variable {N B r : ℕ}

abbrev Draw (N B : ℕ) := Fin N → Fin B

def oddBins (f : Draw N B) (s : Bits N) :=
  univ.filter fun a => parity s (fun i => decide (a = f i)) = true

def missed (s : Bits N) (f : Draw N B) := 2*(oddBins f s).card < s.card

theorem misses_many {s : Bits N} {f : Draw N B} (bad : missed s f) :
    4*(s.image f).card ≤ 3*s.card := by
  let bit := fun a => parity s (fun i => decide (a = f i))
  have one (a : Fin B) (ha : a ∈ s.image f) :
      2 ≤ (s.filter fun i => f i = a).card + (if bit a then 1 else 0) := by
    obtain ⟨i,hi,eq⟩ := mem_image.mp ha
    have pos := card_pos.mpr (show (s.filter fun i => f i = a).Nonempty
      from ⟨i,mem_filter.mpr ⟨hi,eq⟩⟩)
    by_cases h : (s.filter fun i => f i = a).card = 1
    · have yes : bit a = true := by
        unfold bit
        rw [Fast.parity_odd]
        simp only [decide_eq_true_eq,eq_comm (a:=a),h]
      simp [yes,h]
    omega
  have total := sum_le_sum one
  rw [sum_const,smul_eq_mul,sum_add_distrib,← card_eq_sum_card_image f s,sum_boole,
    Nat.cast_id] at total
  have few : ((s.image f).filter fun a => bit a = true).card ≤ (oddBins f s).card :=
    card_le_card (filter_subset_filter _ (subset_univ _))
  unfold missed at bad
  omega

def redundant (s t : Bits N) (f : Draw N B) :=
  ∀ i ∈ t, ∃ j ∈ s, j ∉ t ∧ f j = f i

theorem repeats {s : Bits N} {f : Draw N B} (bad : missed s f) :
    ∃ t ∈ s.powersetCard ((s.card+3)/4), redundant s t f := by
  have choose (b : ↥(s.image f)) : ∃ i ∈ s, f i = b.val := mem_image.mp b.property
  choose g mem eq using choose
  let u := univ.image g
  have sub : u ⊆ s := image_subset_iff.mpr fun b _ => mem b
  have le : u.card ≤ (s.image f).card :=
    card_image_le.trans (by rw [card_univ,Fintype.card_coe])
  have num : (s.card+3)/4 ≤ (s \ u).card := by
    rw [card_sdiff_of_subset sub]
    have := misses_many bad
    omega
  obtain ⟨t,small,size⟩ := exists_subset_card_eq num
  have here : t ⊆ s := small.trans sdiff_subset
  refine ⟨t,mem_powersetCard.mpr ⟨here,size⟩,fun i hi => ?_⟩
  let b : ↥(s.image f) := ⟨f i,mem_image_of_mem f (here hi)⟩
  exact ⟨g b,mem b,fun hg => (mem_sdiff.mp (small hg)).2 (mem_image_of_mem _ (mem_univ b)),eq b⟩

def decode (s t : Bits N) (fallback : Fin B)
    (w : (↥(tᶜ) → Fin B) × (↥t → ↥s)) : Draw N B :=
  fun i =>
    let read := fun j => if h : j ∈ tᶜ then w.1 ⟨j,h⟩ else fallback
    if h : i ∈ t then read (w.2 ⟨i,h⟩).val else read i

theorem count_redundant (s t : Bits N) (pos : 0 < B) :
    Advice.count (fun f : Draw N B => redundant s t f) ≤ B^(N-t.card)*s.card^t.card := by
  rw [Advice.count_card]
  have sub : (univ.filter fun f : Draw N B => redundant s t f) ⊆
      univ.image (decode s t (⟨0,pos⟩ : Fin B)) := by
    intro f hf
    have pick (i : ↥t) : ∃ j : ↥s, j.val ∉ t ∧ f j.val = f i.val := by
      obtain ⟨j,hj,no,eq⟩ := (mem_filter.mp hf).2 i.val i.property
      exact ⟨⟨j,hj⟩,no,eq⟩
    choose g no eq using pick
    refine mem_image.mpr ⟨(fun i => f i.val,g),mem_univ _,?_⟩
    funext i
    by_cases hi : i ∈ t
    · have ne := no ⟨i,hi⟩
      simpa [decode,hi,ne] using eq ⟨i,hi⟩
    simp [decode,hi]
  refine (card_le_card sub).trans (card_image_le.trans ?_)
  simp

theorem count_missed (s : Bits N) (pos : 0 < B) :
    let r := (s.card+3)/4
    Advice.count (missed (B:=B) s) ≤ 2^s.card * (B^(N-r)*s.card^r) := by
  let r := (s.card+3)/4
  have le := Advice.count_mono (Q:=fun f : Draw N B =>
    ∃ t ∈ s.powersetCard r, redundant s t f) (fun _ h => repeats h)
  refine le.trans ((Advice.count_sum _ (redundant (B:=B) s)).trans ?_)
  have each (t) (ht : t ∈ s.powersetCard r) :
      Advice.count (redundant (B:=B) s t) ≤ B^(N-r)*s.card^r := by
    simpa only [(mem_powersetCard.mp ht).2] using count_redundant s t pos
  refine (sum_le_sum each).trans ?_
  rw [sum_const,smul_eq_mul,card_powersetCard]
  exact Nat.mul_le_mul_right _ (Nat.choose_le_two_pow _ _)

end Knowing.SparseParity
