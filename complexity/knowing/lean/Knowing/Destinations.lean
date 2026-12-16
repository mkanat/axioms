import Knowing.PriceBits

/-! # Many possible destinations on one fixed graph -/

noncomputable section
namespace Knowing.Routing
open Finset
open scoped Classical

open Real

variable {I J T : Type} [Fintype I] [Fintype J] [Fintype T]
    {dest : T → I → J} {dist : I → J → ℝ} {D W : ℝ} {r : ℕ}

/-- For one input, distinct settings give distinct destinations.
There is no independence requirement across inputs. -/
def Distinct (dest : T → I → J) : Prop :=
  ∀ i, Function.Injective (fun t => dest t i)

def SmallBalls (dist : I → J → ℝ) (D : ℝ) (r : ℕ) : Prop :=
  ∀ i, (univ.filter fun j => dist i j < D).card ≤ r

abbrev lengths (dist : I → J → ℝ) (dest : T → I → J) (t : T) (i : I) :=
  dist i (dest t i)

theorem close_total (inj : Distinct dest) (balls : SmallBalls dist D r) :
    (∑ t, (close (lengths dist dest t) D univ).card) ≤ Fintype.card I * r := by
  simp only [close,card_filter]
  rw [sum_comm]
  simp only [← card_filter]
  calc
    _ ≤ ∑ _i : I, r := by
      refine sum_le_sum fun i _ => le_trans ?_ (balls i)
      apply card_le_card_of_injOn (fun t => dest t i)
      · intro t ht
        exact mem_filter.mpr ⟨mem_univ _,(mem_filter.mp ht).2⟩
      · exact (inj i).injOn
    _ = _ := by simp

/-- A single supply bound W suffices for all the settings. Exterior
supports and weights may be chosen afresh at each setting. -/
def Supplied (dist : I → J → ℝ) (dest : T → I → J) (W : ℝ)
    (A : T → Finset (I → Bool)) : Prop :=
  ∀ t, ∃ P : Price (lengths dist dest t), P.value (A t) ≤ W

theorem destinations (hp : 0 < D) (inj : Distinct dest) (balls : SmallBalls dist D r)
    {A : T → Finset (I → Bool)} (ok : ∀ t, (A t).Nonempty)
    (supply : Supplied dist dest W A) :
    D * ((∑ t, log (A t).card) - (Fintype.card I : ℝ) * r * log 2) ≤
      Fintype.card T * W := by
  have total := close_total inj balls
  let c t := (close (lengths dist dest t) D univ).card
  have scaled : ∑ t, (c t : ℝ) ≤ (Fintype.card I : ℝ) * r := by
    exact_mod_cast total
  calc
    _ ≤ D * ((∑ t, log (A t).card) - (∑ t, (c t : ℝ)) * log 2) :=
      mul_le_mul_of_nonneg_left
        (sub_le_sub_left (mul_le_mul_of_nonneg_right scaled (log_nonneg (by norm_num))) _) hp.le
    _ = ∑ t, D * (log (A t).card - c t * log 2) := by
      rw [sum_mul,← sum_sub_distrib,mul_sum]
    _ ≤ ∑ _t : T, W := by
      apply sum_le_sum
      intro t _
      obtain ⟨P,h⟩ := supply t
      exact (price_log P hp (ok t)).trans h
    _ = _ := by simp

end Knowing.Routing
