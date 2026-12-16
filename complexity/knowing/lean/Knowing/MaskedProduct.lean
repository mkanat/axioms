import Knowing.ListCompose
import Knowing.UpperDigit

/-! # A list for a fixed multiplier under uniformly chosen local constants -/

noncomputable section
namespace Knowing.Routing
open Finset
open scoped Classical

variable {R G F B N Z : ℕ} [NeZero R]

def digitsGood (v : Fin R) (rel : Fin (R*R) → Finset (Fin R)) :=
  univ.filter fun u => ∃ e : Fin 3, upperDigit R (R+v.val) u + residue R e.val ∈ rel u

def maskedProduct (v : Fin R) (rel : Fin (R*R) → Finset (Fin R)) (z : Fin R)
    (b : Fin (R*R)) :=
  (rel (translateBy z b) ×ˢ (univ : Finset (Fin 3))).image fun p =>
    p.1 - residue R p.2.val - upperDigit R (R+v.val) b

theorem masked_performance {v : Fin R} {rel : Fin (R*R) → Finset (Fin R)}
    (good : G ≤ (digitsGood v rel).card) (few : ∑ u, (rel u).card ≤ F) :
    Performance (maskedProduct v rel) (multBy R v.val) G (F*3) := by
  constructor
  · intro z
    refine good.trans (card_le_card_of_injOn (translateBy z).symm ?_
      (translateBy z).symm.injective.injOn)
    intro u hu
    obtain ⟨e,he⟩ := (mem_filter.mp hu).2
    have eq := translated_digit v z ((translateBy z).symm u)
    rw [Equiv.apply_symm_apply] at eq
    refine mem_answers.mpr (mem_image.mpr
      ⟨(upperDigit R (R+v.val) u + residue R e.val,e),
        mem_product.mpr ⟨by rwa [Equiv.apply_symm_apply],mem_univ _⟩,?_⟩)
    simp only [add_sub_cancel_right,eq,add_sub_cancel_left]
  · intro z
    have e := Equiv.sum_comp (translateBy z) (fun u => (rel u).card)
    calc
      _ ≤ ∑ b, (rel (translateBy z b)).card*3 := by
        apply sum_le_sum
        intro b _
        exact card_image_le.trans_eq (by rw [card_product,card_univ,Fintype.card_fin])
      _ ≤ _ := by rw [← sum_mul,e]; exact Nat.mul_le_mul_right _ few

/-- The small probability in this theorem is measured by exact
counts of masks, with no independence assumption about the answers. -/
theorem products_from_rows {v : Fin R} {rel : Fin (R*R) → Finset (Fin R)}
    (A : Finset (Fin (R*R))) (pB : 0 < B) (near : N ≤ B)
    (step : B ≤ N*Z)
    (meets : G*Z ≤ A.card) (small : ∑ u, (rel u).card ≤ F)
    (rows : ∀ r ∈ A, residue R ((R+v.val)*(N*r.val)/(B*R)) ∈
      rel (residue (R*R) (N*r.val/B))) :
    Performance (maskedProduct v rel) (multBy R v.val) G (F*3) := by
  apply masked_performance _ small
  have far : R+v.val < 2*R := by omega
  have uniq (r) (hr : r ∈ A) : residue (R*R) (N*r.val/B) ∈ digitsGood v rel := by
    obtain ⟨e,eq⟩ := digit_of_product pB far (N*r.val)
    exact mem_filter.mpr ⟨mem_univ _,e,eq ▸ rows r hr⟩
  have pZ : 0 < Z := Nat.pos_of_ne_zero fun e => by rw [e,mul_zero] at step; omega
  have cnt : A.card ≤ (A.image (fun r => N*r.val/B%(R*R))).card * Z := by
    simpa using high_fibers (U:=1) 0 A (by decide) pB near step
  have cap : (A.image (fun r => N*r.val/B%(R*R))).card ≤ (digitsGood v rel).card := by
    rw [← card_image_of_injective _ (Fin.val_injective (n:=R*R))]
    refine card_le_card ?_
    intro i hi
    obtain ⟨r,hr,rfl⟩ := mem_image.mp hi
    exact mem_image.mpr ⟨_,uniq r hr,rfl⟩
  exact Nat.le_of_mul_le_mul_right ((meets.trans cnt).trans (Nat.mul_le_mul_right _ cap)) pZ

end Knowing.Routing
