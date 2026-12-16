import Knowing.CoreForce

/-! # Approximating a real test by the best quantile from a small subset -/

noncomputable section
namespace Knowing.Packing.Local
open Knowing.Packing.Smaller
open Finset
open scoped Classical

open Cslib.Combinatorics.BernoulliSubset Patterns
variable {X : Type} [DecidableEq X] [Fintype X]
    {p e : ℝ} {h t : ℕ} {g : Value X}

theorem quantile (mon : Monotone g) (p : ℝ) (h : ℕ) (e0 : 0 ≤ e) (T : Finset X) :
    ∃ v : ℝ, force p h e (cut g v) T ∧
      ∀ W, force p h e (cut g (g W)) T → g W ≤ v := by
  let S := univ.filter (fun W : Finset X => force p h e (cut g (g W)) T)
  have ne : S.Nonempty :=
    ⟨∅,mem_filter.mpr ⟨mem_univ _,triggered e0 (fun _ => mon (empty_subset _))⟩⟩
  obtain ⟨W,hW,top⟩ := S.exists_max_image g ne
  exact ⟨g W,(mem_filter.mp hW).2,fun U m => top U (mem_filter.mpr ⟨mem_univ _,m⟩)⟩

omit [DecidableEq X] [Fintype X] in
theorem envelope (t : ℕ) (v : Value X) :
    ∃ u, thin t u ∧ (∀ W, ∃ T ⊆ W, T.card ≤ t ∧ u W = v T) ∧
      ∀ W, ∀ T ⊆ W, T.card ≤ t → v T ≤ u W := by
  have pick (W : Finset X) := (small W t).exists_max_image v
    ⟨∅,mem_small.mpr ⟨empty_subset _,by simp⟩⟩
  choose T hit top using pick
  let u := fun W => v (T W)
  have le (W S) (s : S ⊆ W) (c : S.card ≤ t) : v S ≤ u W :=
    top W S (mem_small.mpr ⟨s,c⟩)
  have ok (W) := mem_small.mp (hit W)
  refine ⟨u,⟨?_,?_⟩,fun W => ⟨_,(ok W).1,(ok W).2,rfl⟩,le⟩
  · exact fun U V h => le V (T U) ((ok U).1.trans h) (ok U).2
  exact fun W => ⟨T W,(ok W).1,(ok W).2,le _ _ Subset.rfl (ok W).2⟩

theorem quantile_bound (mon : Monotone g) (p0 : 0 ≤ p) (p1 : p ≤ 1)
    (e0 : 0 ≤ e) (le : rate p h ≤ 1/4) (t : ℕ) :
    ∃ u, thin t u ∧ (∀ W, hasKey p h e t (cut g (g W)) W → g W ≤ u W) ∧
      bernProb univ (1/4) (fun Y => g Y < u Y) ≤
        ((Fintype.card X+t).choose t:ℝ)*e := by
  choose v hit high using quantile mon p h e0
  obtain ⟨u,good,best,low⟩ := envelope t v
  refine ⟨u,good,?_,?_⟩
  · rintro W ⟨T,s,c,hT⟩
    exact (high T W hT).trans (low W T s c)
  have sz : (small (univ : Finset X) t).card ≤ (Fintype.card X+t).choose t := by
    simpa using Probes.count_small (univ : Finset X) t
  refine le_trans (many_misses (by norm_num) (by norm_num) (small univ t)
    (fun T Y => ¬cut g (v T) (T ∪ Y)) ?_ ?_)
      (mul_le_mul_of_nonneg_right (Nat.cast_le.mpr sz) e0)
  · intro Y fail
    obtain ⟨T,sub,c,eq⟩ := best Y
    refine ⟨T,mem_small.mpr ⟨subset_univ _,c⟩,?_⟩
    rw [union_eq_right.mpr sub]
    exact (fail.trans_eq eq).not_ge
  exact fun T _ => force.larger p0 p1 le (by norm_num) (cut_mono mon _) (hit T)

end Knowing.Packing.Local
