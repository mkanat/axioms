import Knowing.PublicCollision

/-! # Trying all scales with a shared public tape -/

noncomputable section
namespace Knowing.PublicFilter
open Finset
open scoped Classical

variable {X Y Ω Ψ : Type} [Fintype Ω] [Fintype Ψ] {p : ℕ}
    (F : ∀ j : Fin p, Screen X Ω (2^j.val))
    (H : ∀ j : Fin p, Screen Y Ψ (2^(p-(j.val+1))))
    (f : X → Y) (S : Finset X)

def found := univ.biUnion fun j => accepts (F j) (H j) f S
def exposed (B : Finset X) := univ.biUnion fun j => risk (F j) (H j) f B

theorem joint_hit (size : S.card = 2^p) (pos : 0 < p) :
    (shared f S).card * Fintype.card (Ψ × Ω × Ω) ≤
      16*p*S.card * (found F H f S).card := by
  obtain ⟨j,big⟩ := big_layer f S size pos
  refine (detection f S size j big (F j) (H j)).trans (Nat.mul_le_mul_left _ ?_)
  exact card_le_card fun _ hw => mem_biUnion.mpr ⟨j,mem_univ _,hw⟩

theorem joint_error (size : S.card = 2^p) (B : Finset X) :
    S.card * (exposed F H f B).card ≤ 4*p*B.card * Fintype.card (Ψ × Ω × Ω) := by
  refine (Nat.mul_le_mul_left _ card_biUnion_le).trans ?_
  rw [mul_sum]
  refine (sum_le_sum fun j _ => cover_error f S size j (F j) (H j) B).trans_eq ?_
  rw [sum_const,Nat.nsmul_eq_mul,card_univ,Fintype.card_fin]
  ring

variable {A : Type} [Fintype A] [Fintype X]

def pool {C : Type} [Fintype C] (T : A → Finset C) : Finset (A × C) :=
  univ.filter fun z => z.2 ∈ T z.1

theorem pool_card {C : Type} [Fintype C] (T : A → Finset C) :
    (pool T).card = ∑ a, (T a).card := by
  simp only [pool,card_filter,Fintype.sum_prod_type]
  simp

/-- The compressor and graph construction may depend on a random public
parameter independent of the filters. -/
theorem mixed_hit (g : A → X → Y) (size : S.card = 2^p) (pos : 0 < p) :
    (pool (fun a => shared (g a) S)).card * Fintype.card (Ψ × Ω × Ω) ≤
      16*p*S.card * (pool (fun a => found F H (g a) S)).card := by
  rw [pool_card,pool_card,sum_mul,mul_sum]
  exact sum_le_sum fun a _ => joint_hit F H (g a) S size pos

theorem mixed_error (g : A → X → Y) (size : S.card = 2^p) (B : A → Finset X) :
    S.card * (pool (fun a => exposed F H (g a) (B a))).card ≤
      4*p*(pool B).card * Fintype.card (Ψ × Ω × Ω) := by
  rw [pool_card,pool_card,mul_sum,mul_sum,sum_mul]
  exact sum_le_sum fun a _ => joint_error F H (g a) S size (B a)

end Knowing.PublicFilter
