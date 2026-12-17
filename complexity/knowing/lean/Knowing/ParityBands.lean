import Knowing.LinearCost
import Knowing.Numbering
import Knowing.PowerTable
import Mathlib.Data.Nat.Choose.Bounds

/-! # Bands of addresses arranged by the number of earlier hits -/

noncomputable section
namespace Knowing.SparseParity
open Finset
open scoped Classical

open Fast Blocks Batch Hash

abbrev Board (m : ℕ) := Fin m → Finset Word
abbrev Loads := Word → ℕ
variable {m : ℕ}

def sites (v : Board m) := univ.biUnion v

def orderCount (u : Finset Word) (l : Loads) (a : Word) :=
  (u.filter fun c => l a ≤ l c).card

def top (u : Finset Word) (l : Loads) (t : ℕ) :=
  u.filter fun a => orderCount u l a ≤ t

def mass (u : Finset Word) (l : Loads) := ∑ a ∈ u, 2^l a

theorem small_top (u : Finset Word) (l : Loads) (t : ℕ) : (top u l t).card ≤ t := by
  by_cases ne : (top u l t).Nonempty
  · obtain ⟨a,ha,least⟩ := exists_min_image _ l ne
    apply le_trans _ (mem_filter.mp ha).2
    apply card_le_card
    exact fun c hc => mem_filter.mpr ⟨(mem_filter.mp hc).1,least c hc⟩
  simp [not_nonempty_iff_eq_empty.mp ne]

theorem cheap {u : Finset Word} {l : Loads} {a : Word} {t : ℕ}
    (here : a ∈ u) (low : a ∉ top u l t) : t * 2^l a ≤ mass u l := by
  have le : t ≤ orderCount u l a :=
    le_of_not_ge fun bad => low (mem_filter.mpr ⟨here,bad⟩)
  let s := u.filter fun c => l a ≤ l c
  calc
    _ ≤ s.card * 2^l a := Nat.mul_le_mul_right _ le
    _ = ∑ _c ∈ s, 2^l a := by simp
    _ ≤ ∑ c ∈ s, 2^l c :=
      sum_le_sum fun c hc => Nat.pow_le_pow_right (by decide) (mem_filter.mp hc).2
    _ ≤ _ := sum_le_sum_of_subset (filter_subset ..)

def scale (b j : ℕ) := 2^(b*(j+1))

def count (b h : ℕ) := 4 * h * scale b h ^ 2

theorem scale_pos (b j : ℕ) : 0 < scale b j := by unfold scale; positivity

theorem scale_mono (b : ℕ) {i j : ℕ} (h : i ≤ j) : scale b i ≤ scale b j :=
  Nat.pow_le_pow_right (by decide) (Nat.mul_le_mul_left _ (Nat.succ_le_succ h))

theorem scale_next (b j : ℕ) : scale b (j+1) = scale b j * 2^b := by
  unfold scale
  rw [mul_add b (j+1) 1,mul_one,pow_add]

def band (u : Finset Word) (l : Loads) (b j : ℕ) :=
  top u l (scale b (j+1)) \ top u l (scale b j)

def light (v : Board m) (r : Bits m) (g : Finset Word) (h : ℕ) :=
  r.filter fun i => ((v i) ∩ g).card ≤ h

def winners (v : Board m) (r : Bits m) (l : Loads) (b h : ℕ) :=
  (range h).filter fun j =>
    4 * scale b h ^ 2 ≤ (light v r (band (sites v) l b j) h).card

theorem one_light (u s : Finset Word) (l : Loads) (b : ℕ) {h : ℕ}
    (pos : 0 < h) (few : s.card ≤ h^2) :
    ∃ j ∈ range h, (s ∩ band u l b j).card ≤ h := by
  let f := fun j => s ∩ band u l b j
  have apart : (↑(range h) : Set ℕ).PairwiseDisjoint f := by
    intro i hi j hj ne
    wlog ij : i < j generalizing i j
    · exact (this hj hi (Ne.symm ne) (by omega)).symm
    apply disjoint_left.mpr
    intro a hi hj
    have e := mem_filter.mp (mem_sdiff.mp (mem_inter.mp hi).2).1
    exact (mem_sdiff.mp (mem_inter.mp hj).2).2
      (mem_filter.mpr ⟨e.1,e.2.trans (scale_mono b ij)⟩)
  have le : (∑ j ∈ range h, (f j).card) ≤ h^2 := by
    rw [← card_biUnion apart]
    exact (card_le_card (biUnion_subset.mpr fun _ _ => inter_subset_left)).trans few
  by_contra! all
  have lt := sum_lt_sum_of_nonempty (show (range h).Nonempty from ⟨0,mem_range.mpr pos⟩)
    (f:=fun _ => h) (g:=fun j => (f j).card) all
  simp only [sum_const,card_range,smul_eq_mul,← sq] at lt
  exact (not_lt_of_ge le) lt

theorem winner {v : Board m} {r : Bits m} (l : Loads) {b h : ℕ} (pos : 0 < h)
    (many : count b h ≤ r.card) (width : ∀ i ∈ r, (v i).card ≤ h^2) :
    (winners v r l b h).Nonempty := by
  let f := fun j => light v r (band (sites v) l b j) h
  have cover : r ⊆ (range h).biUnion f := by
    intro i hi
    obtain ⟨j,hj,le⟩ := one_light (sites v) _ l b pos (width i hi)
    exact mem_biUnion.mpr ⟨j,hj,mem_filter.mpr ⟨hi,le⟩⟩
  by_contra none
  have tiny (j) (hj : j ∈ range h) : (f j).card < 4 * scale b h ^ 2 :=
    lt_of_not_ge fun ge => none ⟨_,mem_filter.mpr ⟨hj,ge⟩⟩
  have lt := sum_lt_sum_of_nonempty (show (range h).Nonempty from ⟨0,mem_range.mpr pos⟩) tiny
  have bad := (many.trans ((card_le_card cover).trans card_biUnion_le)).trans_lt lt
  rw [sum_const,card_range,smul_eq_mul,count] at bad
  linarith

end Knowing.SparseParity
