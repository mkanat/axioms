import Knowing.Sprinkle

/-! # A short trigger on most positive inputs -/

noncomputable section
namespace Knowing.Packing.Smaller
open Finset
open scoped Classical

variable {X I : Type} [DecidableEq X] [Fintype X] [Fintype I]
    {q D K d h : ℕ} {P : I → Finset X} {e : ℝ} {f : Test X}

def hasKey (p : ℝ) (h : ℕ) (e : ℝ) (d : ℕ) (f : Test X) (W : Finset X) :=
  ∃ T ⊆ W, T.card ≤ d ∧ force p h e f T

def loss (I : Type) [Fintype I] := 2 * bins I * Fintype.card I

theorem shorten_more (a : Noise D) (flat : Flat P q D) (scale : K*a.R ≤ q) (pos : 0 < K)
    (mon : Monotone f) (e0 : 0 ≤ e) (d h : ℕ) :
    ∃ A : Finset I, K^(d+1) * A.card ≤ loss I ∧
      ∀ i, i ∉ A → hasKey a.p h e D f (P i) → hasKey a.p (h+1) (e+a.eps) d f (P i) := by
  let A := univ.filter fun i => hasKey a.p h e D f (P i) ∧
    ¬ hasKey a.p (h+1) (e+a.eps) d f (P i)
  have pick (i : I) : ∃ T : Finset X, i ∈ A → T ⊆ P i ∧ T.card ≤ D ∧ force a.p h e f T := by
    by_cases bad : i ∈ A
    · obtain ⟨T,hT,small,ok⟩ := (mem_filter.mp bad).2.1
      exact ⟨T,fun _ => ⟨hT,small,ok⟩⟩
    exact ⟨∅,fun hi => (bad hi).elim⟩
  choose w hw using pick
  refine ⟨A,rare A w flat (fun i hi => (hw i hi).1)
    (fun i hi => (hw i hi).2.1) scale pos ?_,?_⟩
  · intro H sub ne C max
    by_contra! small
    have inside (W) (hw' : W ∈ H) : W.card ≤ D ∧ force a.p h e f W := by
      obtain ⟨i,hi,rfl⟩ := mem_image.mp (sub hw')
      exact (hw i hi).2
    have hit := peak.force a max ne (fun W u => (inside W u).1) mon e0
      (fun W u => (inside W u).2)
    obtain ⟨W,hW⟩ := max.opening ne
    obtain ⟨u,v⟩ := mem_filter.mp hW
    obtain ⟨i,hi,rfl⟩ := mem_image.mp (sub u)
    exact (mem_filter.mp hi).2.2 ⟨C,v.trans (hw i hi).1,Nat.lt_succ_iff.mp small,hit⟩
  intro i clean ready
  by_contra bad
  exact clean (mem_filter.mpr ⟨mem_univ _,ready,bad⟩)

theorem shorten (a : Noise D) (flat : Flat P q D) (scale : K*a.R ≤ q) (pos : 0 < K)
    (mon : Monotone f) (e0 : 0 ≤ e) (d h : ℕ) :
    ∃ A : Finset I, K^d * A.card ≤ loss I ∧
      ∀ i, i ∉ A → hasKey a.p h e D f (P i) → hasKey a.p (h+1) (e+a.eps) d f (P i) := by
  obtain ⟨A,le,ok⟩ := shorten_more a flat scale pos mon e0 d h
  exact ⟨A,(Nat.mul_le_mul_right _ (Nat.pow_le_pow_right pos (Nat.le_succ d))).trans le,ok⟩

def narrow (t : ℕ) (f : Test X) :=
  Monotone f ∧ ∀ W, f W → ∃ T ⊆ W, T.card ≤ t ∧ f T

omit [Fintype I] in
theorem narrow.key {t : ℕ} (g : narrow t f) (le : t ≤ d)
    {p : ℝ} (e0 : 0 ≤ e) {W : Finset X} (yes : f W) : hasKey p h e d f W := by
  obtain ⟨T,sub,small,ok⟩ := g.2 W yes
  exact ⟨T,sub,small.trans le,triggered e0 fun _ => g.1 subset_union_left ok⟩

end Knowing.Packing.Smaller
