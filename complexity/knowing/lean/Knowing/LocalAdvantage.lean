import Knowing.LocalNetwork

/-! # A distributional lower bound against high fan-in monotone real circuits -/

noncomputable section
namespace Knowing.Packing.Local
open Knowing.Packing.Smaller
open Finset
open scoped Classical

open Cslib.Combinatorics.BernoulliSubset
variable {Ω X I : Type} [DecidableEq X] [Fintype X] [Fintype I]
    {D Q t k s : ℕ} {P : I → Finset X} {g : Value X} {base : Set (Ω → ℝ)} {u : Signal Ω}

structure Final (c : Plan P Q D k t) : Prop where
  size : 16*c.a.R ≤ Q
  tiny : c.a.eps ≤ 1/16
  level : rate c.a.p 1 ≤ 1/4

theorem last_value (c : Plan P Q D k t) (last : Final c) (good : thin t g) (τ : ℝ) :
    16 * (accepts P (cut g τ)).card ≤ Fintype.card I ∨ miss (1/4) (cut g τ) ∅ ≤ 1/16 := by
  by_cases h : force c.a.p 1 c.a.eps (cut g τ) ∅
  · exact .inr ((h.larger c.a.pos.le c.a.one last.level (by norm_num)
      (cut_mono good.1 _)).trans last.tiny)
  left
  have law : diffuse univ P Q (D+D) := by simpa [Flat,diffuse,part] using c.flat
  have le : t ≤ D+D := by have := c.width; omega
  have ht (i) (m : i ∈ accepts P (cut g τ)) :
      hasKey c.a.p 0 0 (D+D) (cut g τ) (P i) :=
    (good.cut _).key le le_rfl (mem_filter.mp m).2
  have a : 16^(0+1) * (accepts P (cut g τ)).card ≤ (univ : Finset I).card := by
    refine rare_values c.a good.1 law last.size (by decide)
      (subset_univ (accepts P (cut g τ))) (y:=fun _ => τ) (h:=0) le_rfl ht ?_
    rintro i _ ⟨T,_,sz,hit⟩
    rw [card_eq_zero.mp (Nat.eq_zero_of_le_zero sz)] at hit
    exact h (by simpa using hit)
  simpa using a

theorem low_advantage (c : Plan P Q D k t) (last : Final c)
    (live : 0 < Fintype.card I) (few : 32*s ≤ 2^t) (r : Finset X → Ω)
    (init : ∀ a ∈ base, thin t (a ∘ r)) (run : computes k base s u) :
    (accepts P (u ∘ r)).card / (Fintype.card I:ℝ) -
      bernProb univ (1/4) (u ∘ r) ≤ 1/8 := by
  obtain ⟨E,N,v,τ,bE,bN,hv,ok⟩ := threshold_track c r init run
  have card : (0:ℝ) < Fintype.card I := by exact_mod_cast live
  have pos : 0 < (2:ℕ)^t := by positivity
  rcases last_value c last hv τ with low|low
  · apply le_trans (sub_le_self _ (bernProb_nonneg univ (by norm_num) (by norm_num) _))
    rw [div_le_div_iff₀ card (by norm_num),one_mul,mul_comm]
    exact_mod_cast rare_yes pos few bE ok low
  have cap : ((2^t:ℕ):ℝ) * bernProb univ (1/4) N ≤ s := by simpa using bN
  apply le_trans _ (many_no pos few cap ok low)
  refine sub_le_sub ?_ le_rfl
  rw [div_le_one card]
  exact_mod_cast card_le_univ _

end Knowing.Packing.Local
