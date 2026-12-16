import Knowing.RealBudget
import Knowing.OracleGap

/-! # Nondecreasing real gates of arbitrary description and bounded fan-in -/

noncomputable section
namespace Knowing.Packing.Local
open Knowing.Packing.Smaller
open Finset
open scoped Classical

open Cslib.Combinatorics.BernoulliSubset

variable {Ω X I : Type} [DecidableEq X] [Fintype X] [Fintype I]
  {D Q t k s : ℕ} {P : I → Finset X} {base A : Set (Ω → ℝ)}

inductive Gates (k : ℕ) (base : Set (Ω → ℝ)) : ℕ → Set (Ω → ℝ) → Prop
  | start : Gates k base 0 base
  | add {s : ℕ} {A : Set (Ω → ℝ)} {F : (Fin k → ℝ) → ℝ} (mono : Monotone F)
      (f : Fin k → Ω → ℝ) (before : Gates k base s A) (present : ∀ e, f e ∈ A) :
      Gates k base (s+1) (insert (combine F f) A)

def computes (k : ℕ) (base : Set (Ω → ℝ)) (s : ℕ) (u : Signal Ω) :=
  ∃ A, Gates k base s A ∧ ∃ f ∈ A, ∃ τ : ℝ, ∀ x, u x ↔ τ ≤ f x

def follows (P : I → Finset X) (E : Finset I) (N : Test X) (u v : Value X) :=
  (∀ i, i ∉ E → u (P i) ≤ v (P i)) ∧ (∀ Y, ¬N Y → v Y ≤ u Y)

theorem Gates.bound (c : Plan P Q D k t) (r : Finset X → Ω)
    (init : ∀ a ∈ base, thin t (a ∘ r)) (run : Gates k base s A) :
    ∃ (E : Finset I) (N : Test X),
      2^t * E.card ≤ 2*s*Fintype.card I ∧ (2:ℝ)^t * bernProb univ (1/4) N ≤ s ∧
      ∀ u ∈ A, ∃ v, thin t v ∧ follows P E N (u ∘ r) v := by
  induction run with
  | start =>
    exact ⟨∅,fun _ => False,by simp,by rw [bernProb_false]; simp,
      fun u hu => ⟨_,init u hu,fun _ _ => le_rfl,fun _ _ => le_rfl⟩⟩
  | @add s A F mon f _ avail ih =>
    obtain ⟨E,N,bE,bN,wires⟩ := ih
    choose g good prev using fun e => wires _ (avail e)
    obtain ⟨w,hw,⟨B,bB,hit⟩,b⟩ := replace c mon good
    let wrong Y := combine F g Y < w Y
    refine ⟨E ∪ B,fun Y => N Y ∨ wrong Y,?_,?_,?_⟩
    · apply (Nat.mul_le_mul_left _ (card_union_le ..)).trans
      rw [mul_add,Nat.mul_succ,add_mul]
      exact Nat.add_le_add bE bB
    · apply (mul_le_mul_of_nonneg_left
        (bernProb_or_le univ (by norm_num : 0 ≤ (1:ℝ)/4) (by norm_num) N wrong)
        (by positivity : 0 ≤ (2:ℝ)^t)).trans
      rw [mul_add,Nat.cast_succ]
      exact add_le_add bN b
    rintro u (rfl|hu)
    · refine ⟨w,hw,?_,?_⟩
      · intro i hi
        simp only [mem_union,not_or] at hi
        exact le_trans (mon (fun e => (prev e).1 i hi.1)) (hit i hi.2)
      intro Y hy
      have le : w Y ≤ combine F g Y := le_of_not_gt fun z => hy (.inr z)
      exact le.trans (mon (fun e => (prev e).2 Y (fun z => hy (.inl z))))
    obtain ⟨v,hv,ok⟩ := wires u hu
    exact ⟨v,hv,fun i hi => ok.1 i (fun z => hi (mem_union_left _ z)),
      fun Y hy => ok.2 Y (fun z => hy (.inl z))⟩

theorem threshold_track (c : Plan P Q D k t) (r : Finset X → Ω)
    (init : ∀ a ∈ base, thin t (a ∘ r)) {u : Signal Ω} (run : computes k base s u) :
    ∃ (E : Finset I) (N : Test X) (v : Value X) (τ : ℝ),
      (2:ℕ)^t * E.card ≤ 2*s*Fintype.card I ∧ (2:ℝ)^t * bernProb univ (1/4) N ≤ s ∧
      thin t v ∧ tracks P E N (u ∘ r) (cut v τ) := by
  obtain ⟨_,net,f,hf,τ,eq⟩ := run
  obtain ⟨E,N,bE,bN,wires⟩ := net.bound c r init
  obtain ⟨v,hv,ok⟩ := wires f hf
  exact ⟨E,N,v,τ,bE,bN,hv,
    fun i m hi => ((eq _).mp hi).trans (ok.1 i m),
    fun Y n h => (eq _).mpr (le_trans h (ok.2 Y n))⟩

end Knowing.Packing.Local
