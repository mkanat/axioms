import Knowing.HashImage

/-! # Counting repeated differences among acceptable multipliers -/

noncomputable section
namespace Knowing.Routing
open Finset
open scoped Classical

variable {M h T : ℕ} {A : Finset ℕ}

def box (M h : ℕ) (z : ℕ × ℕ) := z.2 + h*(M-z.1)

def quadruples (M h : ℕ) (A : Finset ℕ) :=
  (A ×ˢ A).offDiag.filter fun p => box M h p.1 = box M h p.2

def slope (h : ℕ) (A : Finset ℕ) (v : ℕ × ℕ × ℕ) :=
  v.2.1 ∈ A ∧ v.2.2 ∈ A ∧ v.2.1 + v.1 ∈ A ∧ v.2.2 + h*v.1 ∈ A

def axes (M : ℕ) (t : Finset ℕ) := t ×ˢ range M ×ˢ range M

def atSlope (M h : ℕ) (t : Finset ℕ) (A : Finset ℕ) :=
  (axes M t).filter (slope h A)

def joinPairs (h : ℕ) (v : ℕ × ℕ × ℕ) : (ℕ × ℕ) × (ℕ × ℕ) :=
  ((v.2.1+v.1,v.2.2+h*v.1),v.2)

private theorem cauchy_cap {Y : Type} {S : Finset (ℕ × ℕ)} {H : Finset Y}
    (f : ℕ × ℕ → Y) (range_f : ∀ x ∈ S, f x ∈ H) :
    S.card^2 ≤ H.card * (S.card +
      (S.offDiag.filter (fun p => f p.1 = f p.2)).card) := by
  have small : S.image f ⊆ H := by
    intro x hx
    obtain ⟨y,hy,rfl⟩ := mem_image.mp hx
    exact range_f y hy
  have s := Hash.cauchy f S
  unfold Hash.clash at s
  exact s.trans (Nat.mul_le_mul_right _ (card_le_card small))

theorem fourth_power (small : A ⊆ range M) (pos : 0 < h) :
    A.card^4 ≤ 2*M*h * (M^2+(quadruples M h A).card) := by
  have rangebox : ∀ v ∈ A ×ˢ A, box M h v ∈ range (2*M*h) := by
    rintro ⟨a,b⟩ hv
    apply mem_range.mpr
    obtain ⟨_,hb⟩ := mem_product.mp hv
    have lb : b < M := mem_range.mp (small hb)
    have mx := Nat.mul_le_mul_left h (Nat.sub_le M a)
    simp only [box]
    nlinarith
  have bound := cauchy_cap (box M h) rangebox
  rw [card_product,card_range] at bound
  refine (le_of_eq (by ring : A.card^4 = (A.card*A.card)^2)).trans (bound.trans
    (Nat.mul_le_mul_left _ (Nat.add_le_add ?_ ?_)))
  have lo : A.card ≤ M := (card_le_card small).trans_eq (card_range M)
  · exact (Nat.mul_le_mul lo lo).trans_eq (sq M).symm
  · exact le_of_eq (by unfold quadruples; congr!)

private theorem oriented (small : A ⊆ range M) (width : M ≤ h*T)
    {a b c d : ℕ} (ha : a ∈ A) (hb : b ∈ A) (hc : c ∈ A) (hd : d ∈ A)
    (eq : box M h (a,b) = box M h (c,d)) (ac : c < a) :
    ((a,b),(c,d)) ∈ (atSlope M h (range T) A).image (joinPairs h) := by
  have lt : a < M := mem_range.mp (small ha)
  have lb : b < M := mem_range.mp (small hb)
  simp only [box] at eq
  have cut : M-c = (a-c)+(M-a) := by omega
  rw [cut,Nat.mul_add,← Nat.add_assoc] at eq
  have db : d + h*(a-c) = b := by omega
  have less : a-c < T := by
    by_contra! ge
    have bad := Nat.mul_le_mul_left h ge
    omega
  refine mem_image.mpr ⟨(a-c,c,d),mem_filter.mpr
    ⟨mem_product.mpr ⟨mem_range.mpr less,mem_product.mpr ⟨small hc,small hd⟩⟩,?_⟩,?_⟩
  · simp only [slope,Nat.add_sub_of_le ac.le,db]
    exact ⟨hc,hd,ha,hb⟩
  · simp only [joinPairs,Nat.add_sub_of_le ac.le,db]

theorem difference_bound (small : A ⊆ range M) (width : M ≤ h*T) :
    (quadruples M h A).card ≤ 2*(atSlope M h (range T) A).card := by
  let S := atSlope M h (range T) A
  have sub : quadruples M h A ⊆ S.image (joinPairs h) ∪ S.image (Prod.swap ∘ joinPairs h) := by
    rintro ⟨⟨a,b⟩,c,d⟩ hq
    obtain ⟨hh,eq⟩ := mem_filter.mp hq
    obtain ⟨h₁,h₂,ne⟩ := mem_offDiag.mp hh
    obtain ⟨ha,hb⟩ := mem_product.mp h₁
    obtain ⟨hc,hd⟩ := mem_product.mp h₂
    rcases lt_trichotomy c a with h₁|h₁|h₁
    · exact mem_union_left _ (oriented small width ha hb hc hd eq h₁)
    · subst c
      simp only [box] at eq
      exact (ne (Prod.ext rfl (show b = d by omega))).elim
    · obtain ⟨v,hv,hj⟩ := mem_image.mp (oriented small width hc hd ha hb eq.symm h₁)
      exact mem_union_right _ (mem_image.mpr ⟨v,hv,by rw [Function.comp_apply,hj]; rfl⟩)
  rw [two_mul]
  exact (card_le_card sub).trans ((card_union_le ..).trans
    (Nat.add_le_add card_image_le card_image_le))

end Knowing.Routing
