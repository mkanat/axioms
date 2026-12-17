import Knowing.CircuitBanks

/-! # Alon's shift graph supplies a full cut after erasures -/

noncomputable section
namespace Knowing.CircuitBanks
open Finset Knowing.CliqueBits
open scoped Classical

abbrev Arc (u : ℕ) := {p : Fin (2*u) × Fin (2*u) // p.1 ≠ p.2}
variable {u : ℕ}
def side (x y : Arc u) := x.val.1 ≠ y.val.2 ∧ y.val.1 ≠ x.val.2

/-- The possible tails and heads of a clique are disjoint. -/
theorem side_cap (u : ℕ) : Capped (side (u:=u)) (u^2) := by
  intro W cl
  let A := W.image (fun z => z.val.1)
  let B := W.image (fun z => z.val.2)
  have dis : Disjoint A B := by
    rw [disjoint_left]
    intro i hi hj
    obtain ⟨x,hx,rfl⟩ := mem_image.mp hi
    obtain ⟨y,hy,eq⟩ := mem_image.mp hj
    rcases eq_or_ne x y with rfl|ne
    · exact x.property eq.symm
    exact (cl _ hx _ hy ne).1 eq.symm
  have total := card_le_univ (A ∪ B)
  rw [card_union_of_disjoint dis,Fintype.card_fin] at total
  have fit : W.card ≤ (A ×ˢ B).card :=
    card_le_card_of_injOn Subtype.val
      (fun _ hx => mem_product.mpr ⟨mem_image_of_mem _ hx,mem_image_of_mem _ hx⟩)
      (fun _ _ _ _ eq => Subtype.ext eq)
  rw [card_product] at fit
  have sq : (A.card+B.card)^2 ≤ (2*u)^2 := Nat.pow_le_pow_left total _
  nlinarith [Nat.mul_le_mul_left 4 fit, sq_nonneg ((A.card : ℤ) - B.card)]

def cut (A : Finset (Fin (2*u))) : Finset (Arc u) :=
  (A ×ˢ Aᶜ).subtype (fun p => p.1 ≠ p.2)

theorem cut_mem {A : Finset (Fin (2*u))} {x : Arc u} :
    x ∈ cut A ↔ x.val.1 ∈ A ∧ x.val.2 ∉ A := by
  rw [cut,mem_subtype,mem_product,mem_compl]

theorem cut_all (A : Finset (Fin (2*u))) (size : A.card = u) :
    compatible side (cut A) ∧ (cut A).card = u^2 := by
  constructor
  · intro x hx y hy _
    obtain ⟨l,r⟩ := cut_mem.mp hx
    obtain ⟨l',r'⟩ := cut_mem.mp hy
    exact ⟨fun eq => r' (eq ▸ l),fun eq => r (eq ▸ l')⟩
  rw [cut,card_subtype,filter_eq_self.mpr,card_product,card_compl,
    Fintype.card_fin,size,show 2*u-u=u by omega,pow_two]
  intro p hp eq
  exact (mem_compl.mp (mem_product.mp hp).2) (eq ▸ (mem_product.mp hp).1)

/-- Deleting at most u symbols leaves some clique of maximum size. -/
theorem survive (lost : Finset (Arc u)) (few : lost.card ≤ u) :
    ∃ W, compatible side W ∧ W.card = u^2 ∧ ∀ z ∈ W, z ∉ lost := by
  let B := lost.image (fun z => z.val.1)
  have size : u ≤ Bᶜ.card := by
    rw [card_compl,Fintype.card_fin]
    have : B.card ≤ lost.card := card_image_le
    omega
  obtain ⟨A,ha,eq⟩ := exists_subset_card_eq size
  exact ⟨cut A,(cut_all A eq).1,(cut_all A eq).2,fun z hz hl =>
    mem_compl.mp (ha (cut_mem.mp hz).1) (mem_image_of_mem _ hl)⟩

end Knowing.CircuitBanks
