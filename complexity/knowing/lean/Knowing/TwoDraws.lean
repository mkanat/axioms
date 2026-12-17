import Knowing.AffineScreen

/-! # Sampling two different inputs from a large inverse image -/

noncomputable section
namespace Knowing.PublicFilter
open Finset
open scoped Classical

variable {X Y Ω Ψ : Type} [Fintype Ω] [Fintype Ψ] {k d : ℕ}
variable (F : Screen X Ω k) (H : Screen Y Ψ d) (f : X → Y) (S : Finset X)

def multiple : Finset (Ω × Ω) :=
  univ.filter (fun w => ∃ x ∈ S, ∃ y ∈ S, x ≠ y ∧ w.1 ∈ F.pass x ∧ w.2 ∈ F.pass y)

theorem pick_disjoint (large : 2*k ≤ S.card) :
    ∃ A B : Finset X, A ⊆ S ∧ B ⊆ S ∧ Disjoint A B ∧ A.card = k ∧ B.card = k := by
  obtain ⟨A,sub,n⟩ := exists_subset_card_eq (s:=S) (show k ≤ S.card by omega)
  have t : k ≤ (S \ A).card := by
    rw [card_sdiff_of_subset sub]
    omega
  obtain ⟨B,bt,m⟩ := exists_subset_card_eq t
  exact ⟨A,B,sub,bt.trans sdiff_subset,disjoint_left.mpr (fun _ ha hb =>
    (mem_sdiff.mp (bt hb)).2 ha),n,m⟩

theorem at_least_half (full : S.card = k) :
    Fintype.card Ω ≤ 2 * (hits F S).card := by
  apply Nat.le_of_mul_le_mul_left _ F.pos
  have h := hit_lower F S full.le
  rw [full] at h
  exact h.trans_eq (by ring)

theorem two_draws (large : 2*k ≤ S.card) :
    Fintype.card (Ω × Ω) ≤ 4 * (multiple F S).card := by
  obtain ⟨A,B,u,v,dis,hA,hB⟩ := pick_disjoint S large
  have sub : hits F A ×ˢ hits F B ⊆ multiple F S := by
    rintro ⟨a,b⟩ hab
    obtain ⟨x,hx,ax⟩ := (hit_iff F A _).mp (mem_product.mp hab).1
    obtain ⟨y,hy,by'⟩ := (hit_iff F B _).mp (mem_product.mp hab).2
    exact mem_filter.mpr ⟨mem_univ _,x,u hx,y,v hy,
      fun eq => disjoint_left.mp dis hx (eq.symm ▸ hy),ax,by'⟩
  rw [Fintype.card_prod]
  refine (Nat.mul_le_mul (at_least_half F A hA) (at_least_half F B hB)).trans ?_
  refine le_trans ?_ (Nat.mul_le_mul_left _ (card_le_card sub))
  rw [card_product]
  exact le_of_eq (by ring)

end Knowing.PublicFilter
