import Knowing.GateBounds

/-! # Charging an approximation error once at each gate of a shared circuit -/

noncomputable section
namespace Knowing.Packing.Smaller
open Finset
open scoped Classical

open Cslib.Combinatorics.BernoulliSubset

variable {Ω X I : Type} [DecidableEq X] [Fintype X] [Fintype I]
  {n s q D t Z : ℕ} {P : I → Finset X} {A base : Set (Signal Ω)} {u : Signal Ω}

inductive Network (n : ℕ) (base : Set (Signal Ω)) : ℕ → Set (Signal Ω) → Prop
  | start : Network n base 0 base
  | step {s : ℕ} {A : Set (Signal Ω)} (F : Choice n) (f : Edge n → Signal Ω)
      (prev : Network n base s A) (available : ∀ e, f e ∈ A) :
      Network n base (s+1) (insert (gate F f) A)

def runs (n : ℕ) (base : Set (Signal Ω)) (s : ℕ) (u : Signal Ω) :=
  ∃ A, Network n base s A ∧ u ∈ A

def tracks (P : I → Finset X) (E : Finset I) (N : Test X) (u v : Test X) :=
  (∀ i, i ∉ E → u (P i) → v (P i)) ∧ (∀ Y, ¬ N Y → v Y → u Y)

omit [DecidableEq X] [Fintype X] [Fintype I] in
theorem tracks.weaken {E E' : Finset I} {N N' : Test X} {u v : Test X}
    (h : tracks P E N u v) (le : E ⊆ E') (imp : ∀ Y, N Y → N' Y) :
    tracks P E' N' u v :=
  ⟨fun i hi => h.1 i (mt (fun hi' => le hi') hi),fun Y hy => h.2 Y (mt (imp Y) hy)⟩

omit [DecidableEq X] [Fintype X] [Fintype I] in
theorem tracks.step {E : Finset I} {N : Test X} {f g : Edge n → Test X}
    (F : Choice n) (prev : ∀ e, tracks P E N (f e) (g e)) :
    tracks P E N (gate F f) (gate F g) :=
  ⟨fun i hi => gate_mono (fun e => (prev e).1 i hi),
    fun Y hy => gate_mono (fun e => (prev e).2 Y hy)⟩

theorem Network.track (c : Budget P q D n t Z) (r : Finset X → Ω)
    (init : ∀ a ∈ base, narrow t (a ∘ r)) (run : Network n base s A) :
    ∃ (E : Finset I) (N : Test X),
      Z * E.card ≤ 2 * s * Fintype.card I ∧
      (Z:ℝ) * bernProb univ (1/4) N ≤ s ∧
      ∀ u ∈ A, ∃ v, narrow t v ∧ tracks P E N (u ∘ r) v := by
  induction run with
  | start =>
    exact ⟨∅,fun _ => False,by simp,by rw [bernProb_false]; simp,
      fun u hu => ⟨_,init u hu,fun _ _ => id,fun _ _ => id⟩⟩
  | @step s A F f _ avail ih =>
    obtain ⟨E,N,bE,bN,wires⟩ := ih
    choose g good prev using fun e => wires _ (avail e)
    have mid := tracks.step F prev
    obtain ⟨w,hw,⟨B,bB,hit⟩,b⟩ := replace_gate c F good
    let wrong Y := w Y ∧ ¬gate F g Y
    refine ⟨E ∪ B,fun Y => N Y ∨ wrong Y,?_,?_,?_⟩
    · apply (Nat.mul_le_mul_left Z (card_union_le ..)).trans
      rw [mul_add,Nat.mul_succ,add_mul]
      exact Nat.add_le_add bE bB
    · apply (mul_le_mul_of_nonneg_left
        (bernProb_or_le univ (by norm_num : 0 ≤ (1:ℝ)/4) (by norm_num) N wrong)
        (Nat.cast_nonneg Z)).trans
      rw [mul_add,Nat.cast_succ]
      exact add_le_add bN b
    rintro u (rfl|hu)
    · refine ⟨w,hw,?_,?_⟩
      · intro i hi
        simp only [mem_union,not_or] at hi
        exact fun h => hit i hi.2 (mid.1 i hi.1 h)
      intro Y hy yes
      have h : gate F g Y := by
        by_contra no
        exact hy (.inr ⟨yes,no⟩)
      exact mid.2 Y (fun bad => hy (.inl bad)) h
    obtain ⟨v,hv,ok⟩ := wires u hu
    exact ⟨v,hv,ok.weaken subset_union_left (fun _ => Or.inl)⟩

end Knowing.Packing.Smaller
