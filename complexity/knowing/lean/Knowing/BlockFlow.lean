import Knowing.Stages
import Mathlib.Data.Finset.Prod

/-!
# From paths to one matching matrix

Use a square block of edges at each arc. A path of permutation blocks
supplies a perfect matching if we can return from the end to the start
and match unused vertices to themselves. Across a cut we count how many
members of a matching can leave it, even along overlapping routes.
-/

noncomputable section
namespace Knowing.Inversions
open Matching Finset
open scoped Classical

variable {U V : Type} {n z : ℕ}
abbrev Blocks (U V : Type) := U → U → Graph V

def matrix (g : Blocks U V) : Graph (U × V) := fun x y => g x.1 y.1 x.2 y.2

def Thin (z : ℕ) (g : Graph V) :=
  ∃ a b : Finset V, a.card + b.card ≤ z ∧ ∀ i j, g i j → i ∈ a ∨ j ∈ b

private theorem product_matching [Finite U] (g : Blocks U V)
    (next : U → U) (full : Function.Surjective next)
    (avail : ∀ i, perfect (g i (next i))) : perfect (matrix g) := by
  choose σ hs using avail
  let f : U ≃ U := Equiv.ofBijective next ⟨Finite.injective_iff_surjective.mpr full,full⟩
  let pair : Equiv.Perm (U × V) := {
    toFun := fun x => (f x.1, σ x.1 x.2)
    invFun := fun y => (f.symm y.1,(σ (f.symm y.1)).symm y.2)
    left_inv := by rintro ⟨i,j⟩; simp
    right_inv := by rintro ⟨i,j⟩; simp }
  exact ⟨pair,fun x => hs _ _⟩

/-- The recorded height identifies the position of a vertex on the path. -/
theorem send [Finite U] (g : Blocks U V) (v : ℕ → U) (level : U → ℕ)
    (rank : ∀ i ≤ n, level (v i) = i)
    (step : ∀ i < n, perfect (g (v i) (v (i+1))))
    (back : perfect (g (v n) (v 0)))
    (other : ∀ i, i ≠ v 0 → perfect (g i i)) :
    perfect (matrix g) := by
  let hop := fun j => v (if j < n then j+1 else 0)
  let next := fun i => if level i ≤ n ∧ v (level i) = i then hop (level i) else i
  have visit (j) (le : j ≤ n) : next (v j) = hop j := by simp [next,rank j le,le]
  apply product_matching g next
  · intro i
    by_cases ok : level i ≤ n ∧ v (level i) = i
    · rw [← ok.2]
      generalize e : level i = j at *
      cases j with
      | zero => exact ⟨v n,by simp [visit n le_rfl,hop]⟩
      | succ j =>
        have h : j < n := ok.1
        exact ⟨v j,by rw [visit j h.le]; simp [hop,h]⟩
    exact ⟨i,by simp [next,ok]⟩
  intro i
  unfold next
  split
  · rename_i h
    unfold hop
    split
    · rename_i lt
      simpa only [h.2] using step (level i) lt
    have e : level i = n := by omega
    rw [e] at h
    rw [← h.2]
    exact back
  rename_i no
  apply other
  rintro rfl
  exact no (by simp [rank 0 (Nat.zero_le _)])

variable [Fintype U] [Fintype V]

/-- In a single thin block, bound the number of departing rows. -/
private theorem load_le {g : Blocks U V} (σ : Equiv.Perm (U × V))
    (ok : ∀ p, matrix g p (σ p)) {r c : U} (thin : Thin z (g r c)) :
    (univ.filter fun p => p.1 = r ∧ (σ p).1 = c).card ≤ z := by
  obtain ⟨a,b,cost,cover⟩ := thin
  let A := a.image (fun i => (r,i))
  let B := b.image (fun j => σ.symm (c,j))
  have sub : (univ.filter fun p => p.1 = r ∧ (σ p).1 = c) ⊆ A ∪ B := by
    intro p hp
    obtain ⟨e,f⟩ := (mem_filter.mp hp).2
    have h := ok p
    unfold matrix at h
    rw [e,f] at h
    rcases cover _ _ h with x|y
    · exact mem_union_left _ (mem_image.mpr ⟨p.2,x,by rw [← e]⟩)
    exact mem_union_right _ (mem_image.mpr ⟨(σ p).2,y,by rw [← f]; simp⟩)
  exact (card_le_card sub).trans ((card_union_le ..).trans
    ((Nat.add_le_add card_image_le card_image_le).trans cost))

/-- The source must send one whole block across the boundary. Identity
edges and the return to the source cannot help supply this amount. -/
theorem barrier (g : Blocks U V) (s : U) (R : Finset U) (hs : s ∈ R)
    (cut : Finset (U × U))
    (thin : ∀ e ∈ cut, Thin z (g e.1 e.2))
    (closed : ∀ i ∈ R, ∀ j a b, g i j a b → j ∈ R.erase s ∨ (i,j) ∈ cut)
    (cap : cut.card*z < Fintype.card V) : ¬perfect (matrix g) := by
  rintro ⟨σ,ok⟩
  let D := (R.erase s ×ˢ (univ : Finset V)).image σ.symm
  let flow := fun e : U × U => univ.filter fun p => p.1 = e.1 ∧ (σ p).1 = e.2
  have sub : R ×ˢ (univ : Finset V) ⊆ D ∪ cut.biUnion flow := by
    intro p hp
    rcases closed _ (mem_product.mp hp).1 _ _ _ (ok p) with h|h
    · exact mem_union_left _ (mem_image.mpr ⟨σ p,mem_product.mpr ⟨h,mem_univ _⟩,by simp⟩)
    exact mem_union_right _ (mem_biUnion.mpr ⟨_,h,mem_filter.mpr ⟨mem_univ _,rfl,rfl⟩⟩)
  have le := (card_le_card sub).trans ((card_union_le ..).trans
    (Nat.add_le_add (show D.card ≤ _ from card_image_le)
     (card_biUnion_le_card_mul cut flow z fun e he => load_le σ ok (thin e he))))
  rw [card_product,card_product,card_univ,← card_erase_add_one hs,add_mul,one_mul] at le
  omega

end Knowing.Inversions
