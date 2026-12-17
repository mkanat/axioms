import Knowing.RouteJoin

/-! # A single linear address distinguishes every label at most seed pairs -/

noncomputable section
namespace Knowing.ProofCut
open Finset
open scoped Classical

open CoreGap

variable {X V L : Type} [Fintype X] [AddCommGroup X] [AddCommGroup V]
    [DecidableEq V] [DecidableEq L] {S : Finset L}

/-- With a nontrivial kernel every nonempty fiber has at least two points. -/
theorem at_most_half (f : X →+ V) (bad : ¬ Function.Injective f) :
    2*(univ.image f).card ≤ Fintype.card X := by
  obtain ⟨x,y,h,ne⟩ := Function.not_injective_iff.mp bad
  have k : x-y ≠ 0 := sub_ne_zero.mpr ne
  let T := (univ : Finset X).image f
  have count (z) (hz : z ∈ T) : 2 ≤ (univ.filter fun i => f i = z).card := by
    obtain ⟨a,_,rfl⟩ := mem_image.mp hz
    have distinct : a+(x-y) ≠ a := by simpa using k
    have size : ({a+(x-y),a} : Finset X).card = 2 := by simp [distinct]
    rw [← size]
    apply card_le_card
    simp [insert_subset_iff,h]
  have q := sum_le_sum count
  rw [sum_const,smul_eq_mul,← card_eq_sum_card_fiberwise
    (f:=f) (s:=univ) (fun _ h => mem_image_of_mem f h),card_univ,mul_comm] at q
  exact q

def allAddresses (S : Finset L) (f : L × L → X →+ V) :=
  univ.biUnion (locations S (fun x s k => f (s,k) x))

/-- Lossless expansion on a subspace controls the number of maps
which fail injectivity anywhere on the entire subspace. -/
theorem separated_pairs (f : L × L → X →+ V)
    (growth : 7*S.card^2 * Fintype.card X ≤ 8*(allAddresses S f).card) :
    4*((S ×ˢ S).filter (fun a => ¬ Function.Injective (f a))).card ≤ S.card^2 := by
  let pairs := S ×ˢ S
  let size a := (univ.image (f a)).card
  let row (a : L × L) := (univ.image (f a)).image (fun v => (a.1,a.2,v))
  have ub : (allAddresses S f).card ≤ ∑ a ∈ pairs, size a := by
    have sub : allAddresses S f ⊆ pairs.biUnion row := by
      intro y hy
      obtain ⟨x,_,k⟩ := mem_biUnion.mp hy
      obtain ⟨a,ha,rfl⟩ := mem_image.mp k
      exact mem_biUnion.mpr ⟨a,ha,mem_image.mpr ⟨_,mem_image_of_mem (f a) (mem_univ x),rfl⟩⟩
    exact (card_le_card sub).trans (card_biUnion_le.trans (sum_le_sum fun _ _ => card_image_le))
  let loss a := if ¬ Function.Injective (f a) then Fintype.card X else 0
  have atPair (a) (_ : a ∈ pairs) : 2*size a + loss a ≤ 2*Fintype.card X := by
    unfold loss
    split
    · rename_i e
      have q : 2*size a ≤ Fintype.card X := at_most_half _ e
      omega
    have q : size a ≤ Fintype.card X := card_image_le.trans_eq card_univ
    omega
  have bound := sum_le_sum atPair
  rw [sum_add_distrib,← mul_sum,show (∑ a ∈ pairs, loss a) =
      (pairs.filter (fun a => ¬Function.Injective (f a))).card * Fintype.card X by
    simp only [loss,← sum_filter,sum_const,smul_eq_mul],sum_const,smul_eq_mul] at bound
  change 4*(pairs.filter (fun a => ¬Function.Injective (f a))).card ≤ _
  have sizePairs : pairs.card = S.card^2 := by rw [show pairs = _ from rfl,card_product,sq]
  rw [sizePairs,mul_left_comm] at bound
  refine Nat.le_of_mul_le_mul_right ?_ (Fintype.card_pos (α:=X))
  rw [mul_assoc]
  rw [mul_assoc] at growth
  omega

theorem separating_seed (f : L × L → X →+ V)
    (growth : 7*S.card^2 * Fintype.card X ≤ 8*(allAddresses S f).card)
    {R : Finset (L × L)} (inside : R ⊆ S ×ˢ S) (many : 7*S.card^2 < 8*R.card) :
    ∃ s ∈ S, ∃ T ⊆ S, S.card < 2*T.card ∧
      ∀ k ∈ T, (s,k) ∈ R ∧ Function.Injective (f (s,k)) := by
  let B := (S ×ˢ S).filter (fun a => ¬ Function.Injective (f a))
  have cost : 4*B.card ≤ S.card^2 := separated_pairs _ growth
  have sub : R ⊆ R \ B ∪ B := by
    intro x hx
    by_cases h : x ∈ B
    · exact mem_union_right _ h
    exact mem_union_left _ (mem_sdiff.mpr ⟨hx,h⟩)
  have count := (card_le_card sub).trans (card_union_le ..)
  obtain ⟨s,e,T,h,k,p⟩ := many_columns (sdiff_subset.trans inside : R \ B ⊆ S ×ˢ S) (by omega)
  refine ⟨s,e,T,h,k,?_⟩
  intro t ht
  obtain ⟨a,b⟩ := mem_sdiff.mp (p t ht)
  exact ⟨a,fun _ _ eq => Classical.byContradiction fun ne =>
    b (mem_filter.mpr ⟨inside a,fun hj => ne (hj eq)⟩)⟩

end Knowing.ProofCut
