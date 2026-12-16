import Knowing.AdviceProfile

/-! # Lowering the arity by advising a labeled set -/

noncomputable section
namespace Knowing.Advice
open Finset
open scoped Classical

open Patterns
variable {X : Type} [Fintype X] {R : Rules X} {c S U b : Finset X} {B h s : ℕ}

/-- Only the position names and their labels are stored. An extra
set D can be guessed separately each time an exclusion is checked. -/
def descend (R : Rules X) (s B : ℕ) (L : Label X) : Rules X :=
  univ.filter fun p => p.1.card = s ∧ p.2 ⊆ p.1 ∧
    ∃ D : Finset X, D.card ≤ B ∧ ¬Extends R L.2 p.1 p.2 L.1 D

theorem mem_descend {L : Label X} :
    (U,b) ∈ descend R s B L ↔ U.card = s ∧ b ⊆ U ∧
      ∃ D : Finset X, D.card ≤ B ∧ ¬Extends R L.2 U b L.1 D := by
  simp [descend]

theorem uniform_descend (R : Rules X) (s B : ℕ) (L : Label X) :
    Uniform (descend R s B L) s := by
  rintro ⟨U,b⟩ m
  exact (mem_descend.mp m).1

theorem sound_descend (ok : Allowed R univ c) (s B : ℕ) (S : Finset X) :
    Allowed (descend R s B (label c S)) univ c := by
  rintro ⟨U,b⟩ m _ eq
  obtain ⟨_,_,D,_,fail⟩ := mem_descend.mp m
  exact fail ⟨c,weaken ok (subset_univ _),eq,fun x hx => by change x ∈ S at hx; simp [label,hx]⟩

theorem survives {D : Finset X} (sz : U.card = s) (little : D.card ≤ B)
    (legal : b ∈ answers (descend R s B (label c S)) U) :
    Extends R c U b S D := by
  obtain ⟨hb,valid⟩ := mem_filter.mp legal
  have sub := mem_powerset.mp hb
  by_contra bad
  apply valid (U,b) _ (Subset.refl _) (inter_eq_right.mpr sub)
  refine mem_descend.mpr ⟨sz,sub,D,little,?_⟩
  rintro ⟨z,hz,eq,labels⟩
  refine bad ⟨z,hz,eq,fun x hx => ?_⟩
  simpa [label,hx] using labels x hx

theorem lift_profile {k : ℕ} (p : 0 < k) (ok : Covers R k) :
    Profile (descend R (12*k) 0 (label c ∅)) (12*k) := by
  intro Y size
  refine lt_of_le_of_lt (card_le_card ?_) (initial_profile ok p Y size)
  intro b hb
  obtain ⟨z,legal,rfl,_⟩ := survives (D:=∅) size (by simp) hb
  exact restrict_word legal (by simp)

theorem descend_or_support (R : Rules X) (s B : ℕ) (c : Finset X) :
    (∃ S : Finset X, S.card ≤ B ∧ Profile (descend R s (2*B) (label c S)) s)
      ∨ Support s (target s) B R c := by
  refine or_iff_not_imp_left.mpr ?_
  intro no S small
  have fail : ¬Profile (descend R s (2*B) (label c S)) s :=
    fun v => no ⟨S,small,v⟩
  unfold Profile at fail
  push Not at fail
  obtain ⟨U,size,big⟩ := fail
  let T := answers (descend R s (2*B) (label c S)) U
  have lower : Fintype.card (Fin (target s)) ≤ Fintype.card T := by simpa [T] using big
  obtain ⟨e⟩ := Function.Embedding.nonempty_of_card_le lower
  let P : Panel X s (target s) := {
    sites := U
    size := size
    word := fun i => (e i).val
    inside := fun i => mem_powerset.mp (mem_filter.mp (e i).property).1
    inj := fun _ _ eq => e.injective (Subtype.ext eq) }
  exact .intro P (fun i _ little => survives size little (e i).property)

theorem zero_impossible (ok : Profile R 0) (legal : Allowed R univ c) : False := by
  have v := ok ∅ rfl
  have m := card_pos.mpr (show (answers R ∅).Nonempty from
    ⟨_,restrict_word legal (empty_subset _)⟩)
  have e : target 0 = 1 := by decide
  omega

end Knowing.Advice
