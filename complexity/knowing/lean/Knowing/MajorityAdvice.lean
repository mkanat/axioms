import Knowing.PanelErrors

/-! # Reading one bit from the advised sites and the exclusions -/

noncomputable section
namespace Knowing.Advice
open Finset
open scoped Classical

open Patterns
variable {X J : Type} {s r : ℕ} {R : Rules X} {c U : Finset X} {x : X} {b : Prop}

def options (R : Rules X) (U : Finset X) (x : X) (b : Prop) :=
  (answers R (insert x U)).filter (fun z => x ∈ z ↔ b)

theorem mem_options {z : Finset X} :
    z ∈ options R U x b ↔ z ∈ answers R (insert x U) ∧ (x ∈ z ↔ b) :=
  mem_filter

def side (R : Rules X) (U : Finset X) (x : X) (b : Prop) :=
  (options R U x b).card

/-- A good panel admits many words on the true side. -/
theorem large_side {P : Panel X s r} (good : ¬Bad R c P x) :
    3*r < 4*side R P.sites x (x ∈ c) := by
  let F := Forced R c P x
  let V := insert x P.sites
  let G := options R P.sites x (x ∈ c)
  have sub : (univ.filter (fun i => ¬ F i)).image P.word ⊆
      G.image (fun z => P.sites ∩ z) := by
    intro b hb
    obtain ⟨i,hi,rfl⟩ := mem_image.mp hb
    have witness := (mem_filter.mp hi).2
    unfold F Forced at witness
    push Not at witness
    obtain ⟨z,hz,word,ok⟩ := witness
    refine mem_image.mpr ⟨V ∩ z, mem_options.mpr ⟨restrict_word hz (Subset.refl _),?_⟩,?_⟩
    · simpa [V] using ok
    rw [← inter_assoc,inter_eq_left.mpr (subset_insert x P.sites),word]
  have e := (card_le_card sub).trans card_image_le
  rw [card_image_of_injective _ P.inj] at e
  have b := card_filter_add_card_filter_not (s:=univ) F
  rw [card_univ,Fintype.card_fin] at b
  unfold Bad at good
  rw [count_card] at good
  change 3*r < 4*G.card
  unfold F at b e
  omega

def Narrow (R : Rules X) (s r : ℕ) :=
  ∀ Y : Finset X, Y.card = s+1 → 3 * (answers R Y).card ≤ 4*r

abbrev Label (X : Type) := Finset X × Finset X

def label (c U : Finset X) : Label X := (U,U ∩ c)

def Vote (R : Rules X) (r : ℕ) (A : Label X) (x : X) (b : Prop) :=
  if x ∈ A.1 then (x ∈ A.2 ↔ b) else 3*side R A.1 x (¬b) ≤ 2*r

theorem exact_vote {P : Panel X s r} (narrow : Narrow R s r)
    (good : ¬Bad R c P x) :
    Vote R r (label c P.sites) x b ↔ (x ∈ c ↔ b) := by
  by_cases hx : x ∈ P.sites
  · simp [Vote,label,hx]
  simp only [Vote,label,hx,ite_false]
  have large := large_side good
  have size := narrow (insert x P.sites) (by rw [card_insert_of_notMem hx,P.size])
  by_cases eq : x ∈ c ↔ b
  · have opp : side R P.sites x (¬b) + side R P.sites x (x ∈ c) =
        (answers R (insert x P.sites)).card := by
      rw [← propext eq]
      rw [add_comm]
      let Y := answers R (insert x P.sites)
      let p := fun z : Finset X => x ∈ z ↔ x ∈ c
      have e : options R P.sites x (x ∈ c) = Y.filter p := by ext; simp [options,Y,p]
      have d : options R P.sites x (x ∉ c) = Y.filter (fun z => ¬p z) := by
        ext; simp [options,Y,p]; tauto
      unfold side
      rw [e,d]
      exact card_filter_add_card_filter_not _
    exact iff_of_true (by omega) eq
  have e : (¬b) = (x ∈ c) := by apply propext; tauto
  rw [e]
  exact iff_of_false (by omega) eq

variable [Fintype J]

def Accept (R : Rules X) (r : ℕ) (A : J → Label X) (u : J → Bool) (x : X) (b : Prop) :=
  count (fun j => u j = true) < 2*count (fun j => u j = true ∧ Vote R r (A j) x b)

/-- The selected words of the panels do not occur in the advice. -/
theorem exact_accept {f : J → Panel X s r} {u : J → Bool}
    (narrow : Narrow R s r) (most : Majority R c f u) :
    Accept R r (fun j => label c (f j).sites) u x b ↔ (x ∈ c ↔ b) := by
  have few := most x
  simp only [Accept]
  constructor
  · intro more
    by_contra wrong
    apply more.not_ge
    apply le_trans _ few.le
    refine Nat.mul_le_mul_left _ (count_mono fun j h => ⟨h.1,?_⟩)
    exact Classical.byContradiction fun good => wrong ((exact_vote narrow good).mp h.2)
  intro eq
  have t : count (fun j => u j = true) ≤ count (fun j => u j = true ∧ Bad R c (f j) x) +
      count (fun j => u j = true ∧ Vote R r (label c (f j).sites) x b) := by
    refine count_cases fun j hj => ?_
    by_cases bad : Bad R c (f j) x
    · exact .inl ⟨hj,bad⟩
    exact .inr ⟨hj,(exact_vote narrow bad).mpr eq⟩
  omega

end Knowing.Advice
