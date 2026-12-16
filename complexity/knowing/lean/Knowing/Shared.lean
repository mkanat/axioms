import Knowing.Advice
import Mathlib.Topology.Compactness.Compact

/-!
# Choosing one assignment for all lengths

Every event depends on finitely many coordinates. For each finite
set of events we can count in a finite space containing all its
relevant coordinates. The space may depend on the set of events.
-/

noncomputable section
namespace Knowing.Layers
open Finset
open scoped Classical

variable {J Y W : Type} {D : Y → Type}

def LocalEvent (e : (∀ i, D i) → Prop) :=
  ∃ u : Finset Y, ∀ x y : ∀ i, D i, (∀ i ∈ u, x i = y i) → e x → e y

theorem finite_avoid [Fintype W] (nz : Nonempty W) (s : Finset J) (cost : J → ℝ)
    (tiny : ∑ j ∈ s, cost j < 1) (bad : J → W → Prop)
    (bound : ∀ j ∈ s, ((univ.filter (bad j)).card:ℝ) ≤ cost j * Fintype.card W) :
    ∃ w, ∀ j ∈ s, ¬bad j w := by
  by_contra! h
  have covers : univ ⊆ s.biUnion (fun j => univ.filter (bad j)) := by
    intro w _
    obtain ⟨j,mem,yes⟩ := h w
    exact mem_biUnion.mpr ⟨_,mem,mem_filter.mpr ⟨mem_univ _,yes⟩⟩
  have le := (Nat.cast_le (α:=ℝ)).mpr ((card_le_card covers).trans card_biUnion_le)
  rw [card_univ,Nat.cast_sum] at le
  have u := le.trans (sum_le_sum bound)
  rw [← sum_mul] at u
  have pos := (Nat.cast_pos (α:=ℝ)).mpr (Fintype.card_pos_iff.mpr nz)
  exact (not_lt_of_ge u) (mul_lt_of_lt_one_left pos tiny)

theorem shared [∀ i, Finite (D i)]
    (bad : J → (∀ i, D i) → Prop) (uses : ∀ j, LocalEvent (bad j))
    (cost : J → ℝ) (tiny : ∀ s : Finset J, ∑ j ∈ s, cost j < 1)
    (bound : ∀ s : Finset J, ∃ (W : Type) (_ : Fintype W) (_ : Nonempty W)
      (draw : W → ∀ i, D i), ∀ j ∈ s,
      ((univ.filter fun w => bad j (draw w)).card:ℝ) ≤ cost j * Fintype.card W) :
    ∃ a, ∀ j, ¬bad j a := by
  let : ∀ i, TopologicalSpace (D i) := fun _ => ⊥
  let : ∀ i, DiscreteTopology (D i) := fun _ => ⟨rfl⟩
  let good := fun j => {x | ¬bad j x}
  have closed (j) : IsClosed (good j) := by
    rw [← isOpen_compl_iff]
    refine isOpen_iff_forall_mem_open.mpr ?_
    intro x hx
    obtain ⟨u,rule⟩ := uses j
    let f := fun (i : Y) => {a : ∀ i, D i | a i = x i}
    have op (i) : IsOpen (f i) :=
      (isOpen_discrete ({x i} : Set (D i))).preimage (continuous_apply i)
    refine ⟨⋂ i ∈ u, f i,?_,isOpen_biInter_finset (fun i _ => op i),by simp [f]⟩
    intro y hy
    simp only [good,Set.mem_compl_iff,Set.mem_ofPred_eq,not_not] at hx ⊢
    exact rule x y (fun i hi => (Set.mem_iInter₂.mp hy i hi : y i = x i).symm) hx
  have finite (s : Finset J) : (⋂ j ∈ s, good j).Nonempty := by
    obtain ⟨W,inst,nz,draw,small⟩ := bound s
    obtain ⟨w,ok⟩ := finite_avoid nz s cost (tiny s) (fun j w => bad j (draw w)) small
    exact ⟨draw w,Set.mem_iInter₂.mpr ok⟩
  obtain ⟨x,h⟩ := CompactSpace.iInter_nonempty closed finite
  exact ⟨x,Set.mem_iInter.mp h⟩

end Knowing.Layers
