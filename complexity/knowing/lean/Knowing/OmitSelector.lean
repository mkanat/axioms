import Knowing.CapsOnCopies

/-! # Small compatible choices exclude one entire copy -/

noncomputable section
namespace Knowing.RetainedClique
open Finset Knowing.CliqueBits Knowing.CircuitBanks
open scoped Classical

abbrev Index (D : Type) := D × D
abbrev Slot (I : Type) (k : ℕ) := Option I × Fin k
abbrev Choice (I D P R : Type) (k : ℕ) := Slot I k × (D × P) × R

variable {I D P R X : Type} {k : ℕ} {S : Finset (Choice I D P R k)}
    {g : I → D → P}

def rule (g : I → D → P) (x y : Choice I D P R k) :=
  x.1 ≠ y.1 ∧ match x.1.1, y.1.1 with
    | none, none => x.2.1.1 = y.2.1.1
    | some _, some _ => x.2.1.1 = y.2.1.1
    | some i, none => x.2.1.2 = g i y.2.1.1
    | none, some i => y.2.1.2 = g i x.2.1.1

def part (f : I → D → P → P) (g : I → D → P) (i : I) (t : Index D) :=
  f i t.1 (g i t.2)

def fits (f : I → D → P → P) (g : I → D → P) (mark : Index D → X → I)
    (x : Index D × X) (y : Choice I D P R k) :=
  let i := mark x.1 x.2
  y.1.1 = some i → part f g i x.1 ≠ f i y.2.1.1 y.2.1.2

theorem at_most_one (cl : compatible (rule g) S) :
    Set.InjOn Prod.fst (S : Set (Choice I D P R k)) :=
  fun _ hx _ hy h => by_contra fun ne => (cl _ hx _ hy ne).1 h

variable [Fintype I]

omit [Fintype I] in
theorem limit (cl : compatible (rule g) S) (A : Finset (Option I))
    (all : ∀ y ∈ S, y.1.1 ∈ A) : S.card ≤ A.card*k := by
  have sub : S.image Prod.fst ⊆ A ×ˢ (univ : Finset (Fin k)) := by
    intro t ht
    obtain ⟨y,hy,rfl⟩ := mem_image.mp ht
    exact mem_product.mpr ⟨all _ hy,mem_univ _⟩
  have := card_le_card sub
  rwa [card_product,card_image_of_injOn (at_most_one cl),card_univ,Fintype.card_fin] at this

theorem represented (cl : compatible (rule g) S) (big : Fintype.card I*k < S.card)
    (i : Option I) : ∃ y ∈ S, y.1.1 = i := by
  by_contra! no
  have b := limit cl (univ.erase i) (fun y hy => mem_erase.mpr ⟨no _ hy,mem_univ _⟩)
  rw [card_erase_of_mem (mem_univ _),card_univ,Fintype.card_option] at b
  exact big.not_ge (by simpa using b)

theorem exclude [Nonempty I] (cl : compatible (rule g) S) (big : Fintype.card I*k < S.card)
    (f : I → D → P → P) (mark : Index D → X → I) :
    ∃ t : Index D, ∀ x, ∃ y ∈ S, ¬fits f g mark (t,x) y := by
  obtain ⟨z,hz,key⟩ := represented cl big none
  choose y hy index using fun i => represented cl big (some i)
  obtain ⟨j⟩ := ‹Nonempty I›
  let t : Index D := ((y j).2.1.1,z.2.1.1)
  refine ⟨t,?_⟩
  intro x
  let i := mark t x
  have diff : y i ≠ z := by
    intro eq
    have e := index i
    rw [eq,key] at e
    contradiction
  have val : (y i).2.1.2 = g i z.2.1.1 := by
    simpa only [index,key] using (cl _ (hy i) _ hz diff).2
  have head : (y i).2.1.1 = (y j).2.1.1 := by
    by_cases eq : y i = y j
    · rw [eq]
    simpa only [index] using (cl _ (hy i) _ (hy j) eq).2
  refine ⟨y i,hy i,?_⟩
  intro good
  apply good (index i)
  change f i (y j).2.1.1 (g i z.2.1.1) = _
  rw [head,val]

end Knowing.RetainedClique
