import Knowing.WholeGate

/-! # Distinct sets for a distribution with repeated outcomes -/

noncomputable section
namespace Knowing.Packing.Local
open Knowing.Packing.Smaller
open Finset
open scoped Classical

open Cslib.Combinatorics.BernoulliSubset
variable {X I J : Type} [DecidableEq X]

omit [DecidableEq X] in
theorem project_probability (s : Finset (X ⊕ J)) (p : ℝ) (f : Test X) :
    bernProb s p (fun Y => f Y.toLeft) = bernProb s.toLeft p f := by
  induction s using Finset.induction generalizing f with
  | empty =>
    have h : (∅ : Finset (X ⊕ J)).toLeft = ∅ := by ext; simp
    simp [bernProb,h]
  | @insert z S fresh ih =>
    rw [bernProb_insert fresh]
    cases z with
    | inl x =>
      have h : x ∉ S.toLeft := by simpa using fresh
      simp_rw [toLeft_insert_inl]
      rw [bernProb_insert h,ih f,ih (fun Y => f (insert x Y))]
    | inr j =>
      simp_rw [toLeft_insert_inr]
      rw [ih]
      ring

def part (A : Finset I) (w : I → Finset X) (C : Finset X) :=
  A.filter fun i => C ⊆ w i

def diffuse (A : Finset I) (w : I → Finset X) (R D : ℕ) :=
  ∀ C : Finset X, C.card ≤ D → R^C.card * (part A w C).card ≤ A.card

def label (w : I → Finset X) (p : I × J) : Finset (X ⊕ I × J) :=
  (w p.1).disjSum {p}

def tagged (A : Finset I) (w : I → Finset X) (L : ℕ) :=
  (A ×ˢ (univ : Finset (Fin L))).image (label w)

omit [DecidableEq X] in
theorem label_inj (w : I → Finset X) : Function.Injective (label (J:=J) w) := by
  intro i j h
  have hi := congrArg Finset.toRight h
  simpa [label] using hi

theorem tag_count (A : Finset I) (w : I → Finset X) (L : ℕ) :
    (tagged A w L).card = A.card*L := by
  rw [tagged,card_image_of_injective _ (label_inj w),card_product,card_univ,Fintype.card_fin]

theorem tag_right {A : Finset I} {w : I → Finset X} {L : ℕ}
    {C : Finset (X ⊕ I × Fin L)} (j) (hit : Sum.inr j ∈ C) :
    ((tagged A w L).filter (fun Z => C ⊆ Z)).card ≤ 1 := by
  have only (Z) (hz : Z ∈ tagged A w L) (sub : C ⊆ Z) : Z = label w j := by
    obtain ⟨z,_,rfl⟩ := mem_image.mp hz
    have e : j = z := by simpa [label] using sub hit
    rw [e]
  exact card_le_one.mpr fun Z h W k =>
    (only _ (mem_filter.mp h).1 (mem_filter.mp h).2).trans
      (only _ (mem_filter.mp k).1 (mem_filter.mp k).2).symm

theorem tag_left {A : Finset I} {w : I → Finset X} {L : ℕ}
    (C : Finset (X ⊕ I × Fin L)) :
    ((tagged A w L).filter fun Z => C ⊆ Z).card ≤ (part A w C.toLeft).card*L := by
  rw [← tag_count _ w]
  apply card_le_card
  intro Z hz
  obtain ⟨m,sub⟩ := mem_filter.mp hz
  obtain ⟨z,pair,rfl⟩ := mem_image.mp m
  obtain ⟨f,g⟩ := mem_product.mp pair
  refine mem_image.mpr ⟨z,mem_product.mpr ⟨mem_filter.mpr ⟨f,?_⟩,g⟩,rfl⟩
  intro x hx
  exact inl_mem_disjSum.mp (sub (by simpa using hx : Sum.inl x ∈ C))

end Knowing.Packing.Local
