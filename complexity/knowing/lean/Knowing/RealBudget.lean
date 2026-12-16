import Knowing.Quantile

/-! # The two errors for one monotone real gate -/

noncomputable section
namespace Knowing.Packing.Local
open Knowing.Packing.Smaller
open Finset
open scoped Classical

open Cslib.Combinatorics.BernoulliSubset
variable {X I : Type} [DecidableEq X] [Fintype X] [Fintype I]
    {D Q K t k : ℕ} {P : I → Finset X}
    {F : (Fin k → ℝ) → ℝ} {f : Fin k → Value X}

def shorter {D : ℕ} (a : Noise (D+D+1)) : Noise (D+1) where
  p := a.p
  eps := a.eps
  R := a.R
  pos := a.pos
  one := a.one
  tiny := a.tiny
  scale := a.scale
  spread := by
    apply le_trans _ a.spread
    have hi := Nat.log_mono_right (b:=2) (Nat.mul_le_mul_left (⌈1/a.eps⌉₊) (by omega : D+1 ≤ D+D+1))
    have pos := a.pos
    gcongr

structure Plan (P : I → Finset X) (Q D k t : ℕ) where
  a : Noise (D+D+1)
  K : ℕ
  big : 2 ≤ K
  enough : 2*k ≤ K*D
  flat : Flat P Q (D+D)
  width : t ≤ D
  scale : 2*(K*a.R) ≤ Q
  le : rate a.p 2 ≤ 1/4
  error : (2:ℝ)^t * (((Fintype.card X+t).choose t:ℝ)*(k*a.eps+a.eps)) ≤ 1

theorem replace (c : Plan P Q D k t) (mon : Monotone F) (good : ∀ e, thin t (f e)) :
    ∃ u, thin t u ∧
      (∃ E : Finset I, 2^t*E.card ≤ 2*Fintype.card I ∧
        ∀ i, i ∉ E → combine F f (P i) ≤ u (P i)) ∧
      (2:ℝ)^t * bernProb univ (1/4) (fun Y => combine F f Y < u Y) ≤ 1 := by
  let g := combine F f
  let e := k*c.a.eps
  have e0 : 0 ≤ e := mul_nonneg (Nat.cast_nonneg _) c.a.tiny.le
  have m : Monotone g := combine_mono mon good
  obtain ⟨u,thinU,hit,neg⟩ :=
    quantile_bound m c.a.pos.le c.a.one (add_nonneg e0 c.a.tiny.le) c.le t
  let wide (i) := hasKey c.a.p 1 e (D+D) (cut g (g (P i))) (P i)
  let short (i) := hasKey c.a.p 2 (e+c.a.eps) t (cut g (g (P i))) (P i)
  let A := univ.filter fun i => ¬wide i
  let B := univ.filter fun i => wide i ∧ ¬ short i
  have countA : 2^D*A.card ≤ Fintype.card I := long_failure (shorter c.a) mon good
    c.width c.flat c.scale c.big c.enough (fun _ m => (mem_filter.mp m).2)
  have law : diffuse univ P Q (D+D) := by simpa only [Flat,diffuse,part,card_univ] using c.flat
  have scale : 2*c.a.R ≤ Q := by
    have := c.big
    exact (Nat.mul_le_mul_left _ (Nat.le_mul_of_pos_left _ (by omega : 0 < c.K))).trans c.scale
  have countB : 2^(t+1)*B.card ≤ Fintype.card I := by
    rw [← card_univ]
    exact rare_values c.a m law scale (by decide) (subset_univ B)
      (y:=fun i => g (P i)) (h:=1) e0 (fun _ h => (mem_filter.mp h).2.1)
        (fun _ h => (mem_filter.mp h).2.2)
  refine ⟨u,thinU,⟨A ∪ B,?_,?_⟩,(mul_le_mul_of_nonneg_left neg (by positivity)).trans c.error⟩
  · apply (Nat.mul_le_mul_left _ (card_union_le ..)).trans
    rw [mul_add,two_mul]
    exact Nat.add_le_add
      ((Nat.mul_le_mul_right _ (Nat.pow_le_pow_right (by decide) c.width)).trans countA)
      ((Nat.mul_le_mul_right _ (Nat.pow_le_pow_right (by decide) (Nat.le_succ t))).trans countB)
  intro i clean
  have w : wide i := by
    by_contra no
    exact clean (mem_union_left _ (mem_filter.mpr ⟨mem_univ _,no⟩))
  apply hit
  by_contra no
  exact clean (mem_union_right _ (mem_filter.mpr ⟨mem_univ _,w,no⟩))

end Knowing.Packing.Local
