import Knowing.NegativeFamily

/-! # Counting sets whose images can be decoded unambiguously -/

noncomputable section
namespace Knowing.Compression
open Finset
open scoped Classical

open Blocks Fast Batch Computability ComplexityTheory

variable {X : Type} [Fintype X] {u : X → Word} {f : Encoder} {t : ℕ}

def outputs (f : Encoder) (u : X → Word) (t : ℕ) :=
  (univ.filter (fun a : Fin t → X => Function.Injective a)).image
    (fun a => f (List.ofFn (u ∘ a)))

theorem mem_outputs {w} (mem : w ∈ outputs f u t) :
    ∃ a : Fin t → X, Function.Injective a ∧ f (List.ofFn (u ∘ a)) = w := by
  obtain ⟨a,ha,eq⟩ := mem_image.mp mem
  exact ⟨a,(mem_filter.mp ha).2,eq⟩

theorem Recovers.count (ok : Recovers f u) (le : t ≤ Fintype.card X) :
    (Fintype.card X).choose t ≤ (outputs f u t).card := by
  let T := (univ : Finset X).powersetCard t
  let e := fun s : ↥T => (Fintype.equivFinOfCardEq (α:=↥s.val)
    (show Fintype.card ↥s.val = t by
      rw [Fintype.card_coe]; exact (mem_powersetCard.mp s.property).2)).symm
  let a := fun (s : ↥T) (j : Fin t) => (e s j).val
  have inj (s : ↥T) : Function.Injective (a s) :=
    fun _ _ h => (e s).injective (Subtype.ext h)
  let g := fun s => f (List.ofFn (u ∘ a s))
  have sub (s v : ↥T) (same : g s = g v) : s.val ⊆ v.val := by
    intro x h
    obtain ⟨j,eq⟩ := (e s).surjective ⟨x,h⟩
    obtain ⟨i,hi⟩ := ok t le (a s) (a v) (inj s) same j
    have val : (e v i).val = x := hi.trans (congrArg Subtype.val eq)
    exact val ▸ (e v i).property
  have unique : Function.Injective g :=
    fun _ _ h => Subtype.ext (Subset.antisymm (sub _ _ h) (sub _ _ h.symm))
  have bound := card_le_card (show univ.image g ⊆ outputs f u t by
    intro w mem
    obtain ⟨s,_,rfl⟩ := mem_image.mp mem
    exact mem_image.mpr ⟨a s,mem_filter.mpr ⟨mem_univ _,inj s⟩,rfl⟩)
  rw [card_image_of_injective _ unique,card_univ,Fintype.card_coe] at bound
  simpa only [T,card_powersetCard,card_univ] using bound

/-- A block of independent choices at each slot gives the convenient
product version of the binomial estimate without rounding. -/
theorem Recovers.product (ok : Recovers f u) {r : ℕ}
    (room : t * 2^r ≤ Fintype.card X) : 2^(t*r) ≤ (outputs f u t).card := by
  have size : Fintype.card (Fin t × Masks r) ≤ Fintype.card X := by
    simpa [Masks,Fintype.card_fun] using room
  obtain ⟨e⟩ := Function.Embedding.nonempty_of_card_le size
  let a := fun (x : Fin t → Masks r) (j : Fin t) => e (j,x j)
  let g := fun x => f (List.ofFn (u ∘ a x))
  have le : t ≤ Fintype.card X :=
    (Nat.le_mul_of_pos_right t (Nat.two_pow_pos _)).trans room
  have inj (x) : Function.Injective (a x) :=
    fun _ _ h => congrArg Prod.fst (e.injective h)
  have unique : Function.Injective g := by
    intro x y h
    funext j
    obtain ⟨i,eq⟩ := ok t le (a x) (a y) (inj x) h j
    have pair := e.injective eq
    have fix : i = j := congrArg Prod.fst pair
    subst i
    exact (congrArg Prod.snd pair).symm
  have bound := card_le_card (show univ.image g ⊆ outputs f u t by
    intro w mem
    obtain ⟨x,_,rfl⟩ := mem_image.mp mem
    exact mem_image.mpr ⟨a x,mem_filter.mpr ⟨mem_univ _,inj x⟩,rfl⟩)
  rw [card_image_of_injective _ unique,card_univ] at bound
  simpa only [Masks,Fintype.card_fun,Fintype.card_fin,Fintype.card_bool,← pow_mul,
    Nat.mul_comm r t] using bound

end Knowing.Compression
