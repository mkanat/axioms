import Knowing.LastKey

/-! # A distributional lower bound for networks of smaller graph oracles -/

noncomputable section
namespace Knowing.Packing.Smaller
open Finset
open scoped Classical

open Cslib.Combinatorics.BernoulliSubset

variable {Ω X I : Type} [DecidableEq X] [Fintype X] [Fintype I]
  {n s q D t Z : ℕ} {P : I → Finset X} {base : Set (Signal Ω)} {u : Signal Ω}

omit [DecidableEq X] [Fintype X] in
theorem rare_yes {E : Finset I} {N f g : Test X} (pos : 0 < Z) (few : 32*s ≤ Z)
    (err : Z * E.card ≤ 2*s*Fintype.card I) (ok : tracks P E N f g)
    (rare : 16 * (accepts P g).card ≤ Fintype.card I) :
    8 * (accepts P f).card ≤ Fintype.card I := by
  have cover : accepts P f ⊆ E ∪ accepts P g := by
    intro i h
    by_cases bad : i ∈ E
    · exact mem_union_left _ bad
    exact mem_union_right _ (mem_filter.mpr ⟨mem_univ _,ok.1 i bad (mem_filter.mp h).2⟩)
  have le : 16*E.card ≤ Fintype.card I := by
    apply Nat.le_of_mul_le_mul_left _ pos
    rw [mul_left_comm]
    exact (Nat.mul_le_mul_left _ err).trans
      (by rw [← mul_assoc,← mul_assoc]; exact Nat.mul_le_mul_right _ few)
  have bound := (card_le_card cover).trans (card_union_le ..)
  omega

omit [Fintype I] in
theorem many_no {E : Finset I} {N f g : Test X} (pos : 0 < Z) (few : 32*s ≤ Z)
    (err : (Z:ℝ) * bernProb univ (1/4) N ≤ s) (ok : tracks P E N f g)
    (hits : miss (1/4) g ∅ ≤ 1/16) :
    1 - bernProb univ (1/4) f ≤ 1/8 := by
  have z : (0:ℝ) < Z := by exact_mod_cast pos
  have b : (32:ℝ)*s ≤ Z := by exact_mod_cast few
  have le : bernProb univ (1/4) N ≤ 1/32 := by
    apply le_of_mul_le_mul_left _ z
    linarith only [b,err]
  have a : bernProb univ (1/4) (fun Y => ¬g Y) ≤ 1/16 := by simpa [miss] using hits
  rw [← bernProb_compl]
  apply le_trans _ ((bernProb_or_le univ (by norm_num : 0 ≤ (1:ℝ)/4) (by norm_num) N
    (fun Y => ¬g Y)).trans ((add_le_add le a).trans (by norm_num : (1:ℝ)/32+1/16 ≤ 1/8)))
  refine bernProb_mono (by norm_num) (by norm_num) (fun Y _ fail => ?_)
  exact or_iff_not_imp_left.mpr fun clean => mt (ok.2 Y clean) fail

theorem advantage (c : Budget P q D n t Z) (b : Finish I q D) (one : 1 ≤ D)
    (pos : 0 < Z) (live : 0 < Fintype.card I) (few : 32*s ≤ Z) (r : Finset X → Ω)
    (init : ∀ a ∈ base, narrow t (a ∘ r)) (run : runs n base s u) :
    (accepts P (u ∘ r)).card / (Fintype.card I:ℝ) -
      bernProb univ (1/4) (u ∘ r) ≤ 1/8 := by
  obtain ⟨A,net,hu⟩ := run
  obtain ⟨E,N,bE,bN,wires⟩ := net.track c r init
  obtain ⟨g,hg,ok⟩ := wires _ hu
  have width : t ≤ D := c.le.trans ((Nat.le_mul_of_pos_left _ (by decide : 0 < 2)).trans c.twice)
  have card : (0:ℝ) < Fintype.card I := by exact_mod_cast live
  rcases narrow_gap b c.flat one width hg with low|low
  · apply le_trans (sub_le_self _ (bernProb_nonneg univ (by norm_num) (by norm_num) _))
    rw [div_le_div_iff₀ card (by norm_num),one_mul,mul_comm]
    exact_mod_cast rare_yes pos few bE ok low
  apply le_trans _ (many_no pos few bN ok low)
  refine sub_le_sub ?_ le_rfl
  rw [div_le_one card]
  exact_mod_cast card_le_univ _

end Knowing.Packing.Smaller
