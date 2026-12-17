import Knowing.OutputFilter

/-! # Bounding all adaptive witnesses with an erroneous endpoint -/

noncomputable section
namespace Knowing.PublicFilter
open Finset
open scoped Classical

variable {X Y Ω Ψ : Type} [Fintype Ω] [Fintype Ψ] {k d : ℕ}
variable (F : Screen X Ω k) (H : Screen Y Ψ d) (f : X → Y) (S : Finset X)

def danger (x : X) := H.pass (f x) ×ˢ
  ((F.pass x ×ˢ (univ : Finset Ω)) ∪ ((univ : Finset Ω) ×ˢ F.pass x))

def risk (B : Finset X) := B.biUnion (danger F H f)

theorem per_input (x : X) :
    k*d * (danger F H f x).card ≤ 2 * Fintype.card (Ψ × Ω × Ω) := by
  rw [danger,card_product]
  refine le_trans (Nat.mul_le_mul_left _ (Nat.mul_le_mul_left _ (card_union_le ..))) ?_
  rw [card_product,card_product,card_univ,Fintype.card_prod,Fintype.card_prod]
  calc
    _ = 2*(d * (H.pass (f x)).card * (k * (F.pass x).card * Fintype.card Ω)) := by ring
    _ ≤ _ := by rw [F.one,H.one]

/-- The bound covers the existence of any bad witness after seeing all coins. -/
theorem corruption (B : Finset X) :
    k*d * (risk F H f B).card ≤ 2*B.card * Fintype.card (Ψ × Ω × Ω) := by
  refine (Nat.mul_le_mul_left _ card_biUnion_le).trans ?_
  rw [mul_sum]
  refine (sum_le_sum fun x _ => per_input F H f x).trans_eq ?_
  rw [sum_const,Nat.nsmul_eq_mul]
  ring

theorem endpoint {B : Finset X} {x y : X} {w : Ψ × Ω × Ω}
    (same : f x = f y) (out : w.1 ∈ H.pass (f x))
    (left : w.2.1 ∈ F.pass x) (right : w.2.2 ∈ F.pass y)
    (safe : w ∉ risk F H f B) : x ∉ B ∧ y ∉ B := by
  constructor
  · intro hx
    exact safe (mem_biUnion.mpr ⟨x,hx,mem_product.mpr ⟨out,mem_union_left _
      (mem_product.mpr ⟨left,mem_univ _⟩)⟩⟩)
  · intro hy
    rw [same] at out
    exact safe (mem_biUnion.mpr ⟨y,hy,mem_product.mpr ⟨out,mem_union_right _
      (mem_product.mpr ⟨mem_univ _,right⟩)⟩⟩)

end Knowing.PublicFilter
