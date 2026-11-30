import RelationalSpace.Comparison.Order
import Mathlib.Data.Set.Basic

/-! Dissimilarity loci (space §3.1). -/

namespace ObserverAxioms.Comparison

variable {P : Type*} (C : Comparison P)

def ballAt (a : P) (radius : P × P) : Set P := {x | C.Le (a,x) radius}

def ball (a b : P) : Set P := C.ballAt a (a,b)

def sphereAt (a : P) (radius : P × P) : Set P := {x | C.Congruent (x,a) radius}

theorem mem_sphereAt (a x : P) (radius : P × P) :
    x ∈ C.sphereAt a radius ↔ C.Congruent (a,x) radius :=
  ⟨C.congruent_equivalence.trans (C.reverse a x), C.congruent_equivalence.trans (C.reverse x a)⟩

def bisector (a b : P) : Set P := {x | C.Congruent (x,a) (x,b)}

/-- Represent the maximum component difference by one of the two input pairs. -/
def maxComponent (p q : P × P) : P × P :=
  @ite _ (C.lt p q) (C.decidableLt p q) q p

theorem maxComponent_le (p q radius : P × P) :
    C.Le (C.maxComponent p q) radius ↔ C.Le p radius ∧ C.Le q radius := by
  unfold maxComponent
  split
  · next h => exact ⟨fun hq => ⟨C.le_trans (Or.inl h) hq, hq⟩, And.right⟩
  · next h => exact ⟨fun hp => ⟨hp, C.le_trans (C.le_iff.mpr h) hp⟩, And.left⟩

theorem product_ball (first second : Set P) (a b : P) (radius : P × P) :
    {x : P × P | x.1 ∈ first ∧ x.2 ∈ second ∧ C.Le (C.maxComponent (a,x.1) (b,x.2)) radius} =
      (C.ballAt a radius ∩ first) ×ˢ (C.ballAt b radius ∩ second) := by
  ext x
  simp only [Set.mem_ofPred_eq, maxComponent_le, Set.mem_prod, Set.mem_inter_iff, ballAt]
  exact ⟨fun ⟨hf, hs, ha, hb⟩ => ⟨⟨ha, hf⟩, hb, hs⟩,
    fun ⟨⟨ha, hf⟩, hb, hs⟩ => ⟨hf, hs, ha, hb⟩⟩

theorem center_mem (a b : P) : a ∈ C.ball a b := by
  apply C.le_iff.mpr
  intro smaller
  have distinct : a ≠ b := by
    rintro rfl
    exact C.order.irrefl _ smaller
  exact C.lt_asymm smaller (C.positive distinct)

theorem boundary_mem (a b : P) : b ∈ C.ball a b := C.le_refl _

theorem ball_self (a : P) : C.ball a a = {a} := by
  ext x
  change C.Le (a,x) (a,a) ↔ x = a
  constructor
  · intro h
    by_contra ne
    exact C.le_iff.mp h (C.positive (Ne.symm ne))
  · rintro rfl
    exact C.le_refl _

end ObserverAxioms.Comparison

namespace RelationalSpace.Comparison
export ObserverAxioms.Comparison
  (ballAt ball sphereAt mem_sphereAt bisector maxComponent maxComponent_le product_ball
   center_mem boundary_mem ball_self)
end RelationalSpace.Comparison
