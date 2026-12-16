import Knowing.Sharp
import Knowing.SwapCount

/-!
# Two ways to escape the bound

With one triple and no repetition the swap lower bound is sharp.
One piece reserves all columns used by the first half of the rows,
checking absence on a single rectangle. Another piece covers the
remaining rows. With repeated positives we can instead use the whole
problem as one predicate.
-/

namespace Knowing.Split
open Finset Matching
variable {V : Type} [Fintype V] [DecidableEq V]

def reserve (S : Finset V) : Triple V := fun t g =>
  if t = 0 then ∃ σ : Equiv.Perm V, (∀ i ∈ S, g i (σ i)) ∧
      ∀ i ∈ S, ∀ j ∉ S, ¬ g j (σ i)
  else if t = 1 then ∃ τ : Equiv.Perm V, ∀ j ∉ S, g j (τ j)
  else True

theorem reserve_sound (S : Finset V) : Sound (reserve S) := by
  intro g h
  have u := h 0
  have v := h 1
  simp [reserve] at u v
  obtain ⟨σ,hσ,ban⟩ := u
  obtain ⟨τ,hτ⟩ := v
  let f (i : V) := if i ∈ S then σ i else τ i
  have dis (i j) (hi : i ∈ S) (hj : j ∉ S) : τ j ≠ σ i := by
    intro e
    exact ban i hi j hj (e ▸ hτ j hj)
  have inj : Function.Injective f := by
    intro i j e
    unfold f at e
    split at e <;> split at e
    · exact σ.injective e
    · exact (dis _ _ ‹i ∈ S› ‹j ∉ S› e.symm).elim
    · exact (dis _ _ ‹j ∈ S› ‹i ∉ S› e).elim
    · exact τ.injective e
  refine ⟨Equiv.ofBijective f ⟨inj,Finite.surjective_of_injective inj⟩,?_⟩
  intro i
  change g i (if i ∈ S then σ i else τ i)
  split
  · exact hσ i ‹_›
  · exact hτ i ‹_›

def rectangle (S : Finset V) (σ : Equiv.Perm V) := Sᶜ ×ˢ S.image σ

theorem reserve_full (S : Finset V) (hs : S.card = Fintype.card V/2) (σ : Equiv.Perm V) :
    ∃ s, Explains (reserve S) 0 ((Fintype.card V/2) * ((Fintype.card V+1)/2)) σ s := by
  refine ⟨⟨two S,∅,rectangle S σ⟩,halves_balanced S hs,le_rfl,?_,?_,?_⟩
  · change (rectangle S σ).card ≤ _
    rw [rectangle,card_product,card_compl,card_image_of_injective _ σ.injective,hs,
      show Fintype.card V - Fintype.card V/2 = (Fintype.card V+1)/2 by omega,mul_comm]
  · intro i hi
    obtain ⟨h₁,h₂⟩ := mem_product.mp hi
    obtain ⟨j,hj,eq⟩ := mem_image.mp h₂
    exact mem_compl.mp h₁ (σ.injective eq ▸ hj)
  · intro t g hp hz
    fin_cases t
    · refine ⟨σ,fun i hi => hp i (Or.inl (by simp [two,hi])),?_⟩
      intro i hi j hj
      exact hz (j,σ i) (mem_product.mpr ⟨mem_compl.mpr hj,mem_image_of_mem σ hi⟩)
    · exact ⟨σ,fun j hj => hp j (Or.inl (by simp [two,hj]))⟩
    · trivial

theorem single_exact (V : Type) [Fintype V] [DecidableEq V] (w : ℕ) :
    (∃ f : Triple V, Sound f ∧ ∀ σ : Equiv.Perm V, ∃ s, Explains f 0 w σ s) ↔
    (Fintype.card V/2) * ((Fintype.card V+1)/2) ≤ w := by
  constructor
  · rintro ⟨_,hf,all⟩
    exact one_needs hf all
  · intro hw
    obtain ⟨S,_,hS⟩ := exists_subset_card_eq
      (s := (univ : Finset V)) (n := Fintype.card V/2) (by rw [card_univ]; omega)
    refine ⟨reserve S,reserve_sound S,?_⟩
    intro σ
    obtain ⟨s,h⟩ := reserve_full S hS σ
    exact ⟨s,{h with misses := h.misses.trans hw}⟩

theorem repeat_half (V : Type) [Fintype V] [DecidableEq V] :
    ∃ f : Triple V, Sound f ∧
      ∀ σ : Equiv.Perm V, ∃ s, Explains f (Fintype.card V / 2) 0 σ s := by
  let f : Triple V := fun t g => t = 1 → perfect g
  obtain ⟨S,_,hS⟩ := exists_subset_card_eq
    (s := (univ : Finset V)) (n := Fintype.card V/2) (by rw [card_univ]; omega)
  refine ⟨f,fun g h => h 1 rfl,?_⟩
  intro σ
  refine ⟨⟨two S,S,∅⟩,halves_balanced S hS,hS.le,le_rfl,by simp,?_⟩
  intro t g hp _ ht
  subst t
  refine ⟨σ,fun i => hp i ?_⟩
  by_cases hi : i ∈ S
  · exact Or.inr hi
  · exact Or.inl (by simp [two,hi])

end Knowing.Split
