import Knowing.GateNetwork

/-! # Removing the last cell of a trigger by a second sample -/

noncomputable section
namespace Knowing.Packing.Smaller
open Finset
open scoped Classical

open Cslib.Combinatorics.BernoulliSubset

variable {X I : Type} [DecidableEq X] [Fintype X] [Fintype I]
  {t q D R K : ℕ} {P : I → Finset X} {f : Test X}

omit [Fintype X] [Fintype I] in
theorem singleton_peak {H : Finset (Finset X)} {C : Finset X}
    (size : ∀ W ∈ H, W.card ≤ 1) (ne : H.Nonempty)
    (max : peak R H C) (nz : C ≠ ∅) : H.card ≤ R := by
  have live := max.opening ne
  have pos := card_pos.mpr (ne_empty_iff_nonempty.mp nz)
  have eq (W) (hw : W ∈ above H C) : W = C := by
    obtain ⟨a,b⟩ := mem_filter.mp hw
    exact (eq_of_subset_of_card_le b ((size W a).trans pos)).symm
  have one : (above H C).card ≤ 1 := card_le_one.mpr fun U hU V hV => (eq U hU).trans (eq V hV).symm
  obtain ⟨W,hw⟩ := live
  have le : C.card ≤ 1 := (card_le_card (mem_filter.mp hw).2).trans (size _ (mem_filter.mp hw).1)
  have h := max.bound
  rw [show C.card = 1 by omega,pow_one] at h
  exact h.trans ((Nat.mul_le_mul_left _ one).trans_eq (mul_one _))

def accepts (P : I → Finset X) (f : Test X) := univ.filter fun i => f (P i)

omit [Fintype X] in
theorem singleton_count (flat : Flat P q D) (one : 1 ≤ D) (H : Finset (Finset X))
    (size : ∀ W ∈ H, W.card ≤ 1) (nz : ∅ ∉ H) :
    q * (univ.filter (fun i => ∃ W ∈ H, W ⊆ P i)).card ≤ H.card * Fintype.card I := by
  let J W := univ.filter fun i => W ⊆ P i
  have le (W) (hw : W ∈ H) : q * (J W).card ≤ Fintype.card I := by
    have pos := card_pos.mpr (ne_empty_iff_nonempty.mp (show W ≠ ∅ from fun h => nz (h ▸ hw)))
    have eq := le_antisymm (size W hw) pos
    simpa only [eq,pow_one,J] using flat W (eq.trans_le one)
  have sub : (univ.filter (fun i => ∃ W ∈ H, W ⊆ P i)) ⊆ H.biUnion J := by
    intro i hi
    obtain ⟨W,m,u⟩ := (mem_filter.mp hi).2
    exact mem_biUnion.mpr ⟨W,m,mem_filter.mpr ⟨mem_univ _,u⟩⟩
  apply (Nat.mul_le_mul_left _ ((card_le_card sub).trans card_biUnion_le)).trans
  rw [mul_sum]
  exact (sum_le_sum le).trans_eq (by simp)

theorem singleton_gap (a : Noise D) (flat : Flat P q D) (one : 1 ≤ D)
    (scale : 32*a.R ≤ q) (pos : 0 < q) (mon : Monotone f)
    (levels : rate a.p 2 ≤ 1/4) :
    32 * (accepts P (hasKey a.p 1 a.eps 1 f)).card ≤ Fintype.card I ∨
      miss (1/4) f ∅ ≤ a.eps+a.eps := by
  let H := univ.filter (fun W : Finset X => W.card ≤ 1 ∧ force a.p 1 a.eps f W)
  have cap (W) (hw : W ∈ H) := (mem_filter.mp hw).2.1
  have hit (W) (hw : W ∈ H) := (mem_filter.mp hw).2.2
  have small (low : H.card ≤ a.R) (nz : ∅ ∉ H) :
      32 * (accepts P (hasKey a.p 1 a.eps 1 f)).card ≤ Fintype.card I := by
    have cover : accepts P (hasKey a.p 1 a.eps 1 f) ⊆
        univ.filter (fun i => ∃ W ∈ H, W ⊆ P i) := by
      intro i hi
      obtain ⟨W,w,k,h⟩ := (mem_filter.mp hi).2
      exact mem_filter.mpr ⟨mem_univ _,W,mem_filter.mpr ⟨mem_univ _,k,h⟩,w⟩
    apply Nat.le_of_mul_le_mul_left _ pos
    rw [mul_left_comm]
    apply (Nat.mul_le_mul_left 32 ((Nat.mul_le_mul_left q (card_le_card cover)).trans
      (singleton_count flat one H cap nz))).trans
    rw [← mul_assoc]
    exact Nat.mul_le_mul_right _ ((Nat.mul_le_mul_left _ low).trans scale)
  by_cases emp : H = ∅
  · exact Or.inl (small (by simp [emp]) (by simp [emp]))
  have ne := ne_empty_iff_nonempty.mp emp
  by_cases nil : ∅ ∈ H
  · right
    have z := hit ∅ nil
    apply force.larger a.pos.le a.one levels (by norm_num) mon
    exact add_noise a a.tiny.le (fun _ => True)
      (by rw [bernProb_true]; linarith [a.tiny]) (fun Y _ =>
        extend_force a.pos.le a.one z (fun _ => mon (union_subset_union subset_union_left Subset.rfl)))
  obtain ⟨C,max⟩ := get_peak a.R H
  by_cases z : C = ∅
  · subst C
    exact .inr (force.larger a.pos.le a.one levels (by norm_num) mon
      (peak.force a max ne (fun W h => (cap W h).trans one) mon a.tiny.le hit))
  exact .inl (small (singleton_peak cap ne max z) nil)


/-- A final, cheaper round uses constant error and a correspondingly
smaller spread parameter. -/
structure Finish (I : Type) [Fintype I] (q D : ℕ) where
  a : Noise D
  K : ℕ
  pos : 0 < K
  scale : K*a.R ≤ q
  wide : 32*a.R ≤ q
  enough : 32 * (2*bins I) ≤ K^2
  low : a.eps+a.eps ≤ 1/16
  levels : rate a.p 2 ≤ 1/4

theorem narrow_gap (b : Finish I q D) (flat : Flat P q D) (one : 1 ≤ D)
    (width : t ≤ D) (thin : narrow t f) :
    16 * (accepts P f).card ≤ Fintype.card I ∨ miss (1/4) f ∅ ≤ 1/16 := by
  obtain ⟨A,hA,hh⟩ := shorten_more b.a flat b.scale b.pos thin.1 (le_refl 0) 1 0
  have aq : 32*A.card ≤ Fintype.card I :=
    scale_loss (pow_pos b.pos 2) (L:=1) (by rw [one_mul]; exact hA)
      (by rw [one_mul]; exact b.enough)
  have pos := (Nat.mul_pos b.pos b.a.scale).trans_le b.scale
  rcases singleton_gap b.a flat one b.wide pos thin.1 b.levels with le|le
  · left
    have sub : accepts P f ⊆ A ∪ accepts P (hasKey b.a.p 1 b.a.eps 1 f) := by
      intro i hi
      by_cases ha : i ∈ A
      · exact mem_union_left _ ha
      have ok := hh i ha (thin.key width le_rfl (mem_filter.mp hi).2)
      simp only [zero_add] at ok
      exact mem_union_right _ (mem_filter.mpr ⟨mem_univ _,ok⟩)
    have bound := (card_le_card sub).trans (card_union_le ..)
    omega
  exact .inr (le.trans b.low)

end Knowing.Packing.Smaller
