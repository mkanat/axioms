import Knowing.LocalAdvantage

/-! # One-sided stochastic domination up to the trigger error -/

noncomputable section
namespace Knowing.Packing.Local
open Knowing.Packing.Smaller
open Finset
open scoped Classical

open Cslib.Combinatorics.BernoulliSubset
variable {X I : Type} [DecidableEq X] [Fintype X] [Fintype I]
    {D Q t k : ℕ} {P : I → Finset X} {f : Value X} {g : Test X}
    {C : Finset X} {e : ℝ}

omit [Fintype I] in
theorem mass_of_trigger (hit : miss (1/4) g C ≤ e) :
    ((1:ℝ)/4)^C.card ≤ bernProb univ (1/4) g + e := by
  rw [← bernProb_subset (subset_univ C) (1/4)]
  apply le_trans _ (add_le_add le_rfl hit)
  apply le_trans _ (bernProb_or_le univ (by norm_num : 0 ≤ (1:ℝ)/4) (by norm_num)
    g (fun Y => ¬g (C ∪ Y)))
  exact bernProb_mono (by norm_num) (by norm_num) fun Y _ sub =>
    or_iff_not_imp_left.mpr fun no => by rwa [union_eq_right.mpr sub]

theorem dominate (c : Plan P Q D k t) (last : Final c) (live : 0 < Fintype.card I)
    (thinF : thin t f) (τ : ℝ) :
    (accepts P (cut f τ)).card / (Fintype.card I:ℝ) ≤
      bernProb univ (1/4) (cut f τ) + c.a.eps := by
  let A := accepts P (cut f τ)
  by_cases emp : A = ∅
  · have z := bernProb_nonneg univ (by norm_num : 0 ≤ (1:ℝ)/4) (by norm_num) (cut f τ)
    change (A.card:ℝ)/_ ≤ _
    rw [emp,card_empty,Nat.cast_zero,zero_div]
    exact add_nonneg z c.a.tiny.le
  have ne := ne_empty_iff_nonempty.mp emp
  choose w sub small ok using fun i => thinF.2 (P i)
  let d := D+D
  obtain ⟨C,best⟩ := take_core A w c.a.R (d+d)
  have sz (i) (_ : i ∈ A) : (w i).card ≤ d :=
    (small i).trans (c.width.trans (Nat.le_add_right _ D))
  have key (i) (m : i ∈ A) : force c.a.p 0 0 (cut f τ) (w i) :=
    triggered le_rfl (fun _ => le_trans (show τ ≤ f (P i) from (mem_filter.mp m).2)
      ((ok i).trans (thinF.1 subset_union_left)))
  obtain ⟨i,m,st,hit⟩ := core_trigger c.a thinF.1 best ne sz (y:=fun _ => τ) (h:=0)
    (le_refl 0) key
  simp only [zero_add] at hit
  apply le_trans _ (mass_of_trigger (hit.larger c.a.pos.le c.a.one last.level
    (by norm_num) (cut_mono thinF.1 _)))
  have flat : diffuse univ P Q d := by simpa [diffuse,Flat,d,part] using c.flat
  have scale : 4*c.a.R ≤ Q := (Nat.mul_le_mul_right _ (by decide : 4 ≤ 16)).trans last.size
  have bound := best.exception flat (subset_univ A) (fun j _ => sub j) scale
    (by decide) le_rfl ((card_le_card st).trans (sz i m))
  rw [card_univ] at bound
  rw [one_div,inv_pow,div_le_iff₀ (Nat.cast_pos.mpr live),le_inv_mul_iff₀ (by positivity)]
  exact_mod_cast bound

theorem Plan.error_one (c : Plan P Q D k t) : (2:ℝ)^t * c.a.eps ≤ 1 := by
  have le : 1 ≤ ((Fintype.card X+t).choose t : ℝ) :=
    by exact_mod_cast Nat.choose_pos (Nat.le_add_left _ _)
  have r := c.a.tiny
  refine le_trans (mul_le_mul_of_nonneg_left ?_ (by positivity)) c.error
  exact (le_add_of_nonneg_left (by positivity : (0:ℝ) ≤ k*c.a.eps)).trans
    (le_mul_of_one_le_left (by positivity) le)

end Knowing.Packing.Local
