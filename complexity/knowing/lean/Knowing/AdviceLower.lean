import Knowing.AdviceProgram

/-! # The exact number of possible truth tables without a time limit -/

noncomputable section
namespace Knowing.Advice
open Finset
open scoped Classical

open Patterns
variable {X A : Type} [Fintype X] [Fintype A] {R : Rules X} {d : ℕ}

def few (X : Type) [Fintype X] (d : ℕ) : Rules X :=
  univ.filter fun p => p.1.card = d+1 ∧ p.2 = p.1

theorem few_covers (X : Type) [Fintype X] (d : ℕ) : Covers (few X d) (d+1) :=
  fun U size => ⟨U,Subset.refl _,by simp [few,size]⟩

theorem few_uniform (X : Type) [Fintype X] (d : ℕ) : Uniform (few X d) (d+1) :=
  fun _ m => (mem_filter.mp m).2.1

theorem possible (ok : Covers R (d+1)) :
    (answers R univ).card ≤ (small (univ : Finset X) d).card :=
  (card_le_card_shatterer _).trans (card_le_card
    (shattered univ (le_refl (d+1)) (fun u _ => ok u)))

theorem all_small (X : Type) [Fintype X] (d : ℕ) :
    answers (few X d) univ = small (univ : Finset X) d := by
  symm
  apply eq_of_subset_of_card_le _ (possible (few_covers X d))
  intro c hc
  have cap := (mem_small.mp hc).2
  refine mem_filter.mpr ⟨mem_powerset.mpr (subset_univ _),fun p m _ eq => ?_⟩
  obtain ⟨size,word⟩ := (mem_filter.mp m).2
  have le : p.1.card ≤ c.card := card_le_card (inter_eq_left.mp (eq.trans word))
  omega

/-- Each advice value singles out at most one labeling, regardless
of nondeterminism or the cost of reading it. -/
theorem insufficient (short : Fintype.card A < (small (univ : Finset X) d).card)
    (read : A → X → Prop) :
    ∃ c : Finset X, Allowed (few X d) univ c ∧
      ∀ a, ¬∀ x, (x ∈ c ↔ read a x) := by
  let res := univ.image fun a => univ.filter (read a)
  have cap : res.card < (answers (few X d) univ).card := by
    rw [all_small]
    exact lt_of_le_of_lt (card_image_le.trans_eq card_univ) short
  obtain ⟨c,hc,no⟩ := not_subset.mp (fun sub => cap.not_ge (card_le_card sub))
  refine ⟨c,(mem_filter.mp hc).2,fun a eq => no ?_⟩
  exact mem_image.mpr ⟨a,mem_univ _,by ext x; simp [eq]⟩

end Knowing.Advice
