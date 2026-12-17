import Knowing.TwoDraws

/-! # Selecting an output and two distinct preimages -/

noncomputable section
namespace Knowing.PublicFilter
open Finset
open scoped Classical

variable {X Y Ω Ψ : Type} [Fintype Ω] [Fintype Ψ] {k d : ℕ}
variable (F : Screen X Ω k) (H : Screen Y Ψ d) (f : X → Y) (S : Finset X)

def fiber (z : Y) := S.filter (fun x => f x = z)

/-- The public test uses one draw on the output and two on the inputs. -/
def accepts : Finset (Ψ × Ω × Ω) :=
  univ.filter fun w => ∃ z, w.1 ∈ H.pass z ∧ w.2 ∈ multiple F (fiber f S z)

theorem accepts_iff (w : Ψ × Ω × Ω) :
    w ∈ accepts F H f S ↔ ∃ x ∈ S, ∃ y ∈ S, x ≠ y ∧ f x = f y ∧
      w.1 ∈ H.pass (f x) ∧ w.2.1 ∈ F.pass x ∧ w.2.2 ∈ F.pass y := by
  simp only [accepts,multiple,fiber,mem_filter,mem_univ,true_and]
  constructor
  · rintro ⟨z,h,x,⟨hx,eq⟩,y,⟨hy,eq'⟩,ne,a,b⟩
    exact ⟨x,hx,y,hy,ne,eq.trans eq'.symm,eq.symm ▸ h,a,b⟩
  rintro ⟨x,hx,y,hy,ne,e,h,a,b⟩
  exact ⟨_,h,x,⟨hx,rfl⟩,y,⟨hy,e.symm⟩,ne,a,b⟩

theorem conditional (w : Ψ) {z : Y}
    (hit : w ∈ H.pass z) (large : 2*k ≤ (fiber f S z).card) :
    Fintype.card (Ω × Ω) ≤
      4 * #(univ.filter (fun a => (w,a) ∈ accepts F H f S)) := by
  refine (two_draws F _ large).trans (Nat.mul_le_mul_left _ (card_le_card ?_))
  intro a ha
  exact mem_filter.mpr ⟨mem_univ _, mem_filter.mpr ⟨mem_univ _,z,hit,ha⟩⟩

theorem bucket (T : Finset Y) (few : T.card ≤ d)
    (all : ∀ z ∈ T, 2*k ≤ (fiber f S z).card) :
    T.card * Fintype.card (Ψ × Ω × Ω) ≤ 8*d*(accepts F H f S).card := by
  let g (w : Ψ) := #(univ.filter (fun a => (w,a) ∈ accepts F H f S))
  have count : (accepts F H f S).card = ∑ w, g w := by
    simp only [g,accepts,card_filter,Fintype.sum_prod_type,mem_filter,mem_univ,true_and]
  have t : (hits H T).card * Fintype.card (Ω × Ω) ≤ 4 * ∑ w, g w := by
    have h (w) (hw : w ∈ hits H T) : Fintype.card (Ω × Ω) ≤ 4*g w := by
      obtain ⟨z,hz,hit⟩ := (hit_iff H T _).mp hw
      exact conditional F H f S w hit (all z hz)
    have x := sum_le_sum h
    rw [sum_const,Nat.nsmul_eq_mul,← mul_sum] at x
    exact x.trans (Nat.mul_le_mul_left _ (sum_le_univ_sum_of_nonneg (fun _ => Nat.zero_le _)))
  rw [Fintype.card_prod Ψ, count,← mul_assoc]
  refine (Nat.mul_le_mul_right _ (hit_lower H T few)).trans ?_
  rw [mul_assoc]
  exact (Nat.mul_le_mul_left _ t).trans_eq (by ring)

end Knowing.PublicFilter
