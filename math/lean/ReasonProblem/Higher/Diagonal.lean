import ReasonProblem.Finite.Key

/-! A diagonal obstruction on any type of inputs that can distinguish
the proposed names. Neither arithmetic nor choice enters this step. -/
namespace ReasonProblem.Higher.Diagonal
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

variable {S W : Type*}

def Except (name : S → W) (holds : S → W → Prop) (x : W) :=
  ∃ s, name s = x ∧ ¬holds s x

theorem omitted (name : S → W) (sep : Function.Injective name) (holds : S → W → Prop) :
    ∃ P : W → Prop, ∀ s, ¬∀ w, holds s w ↔ P w := by
  refine ⟨Except name holds,fun s h => ?_⟩
  have no : ¬holds s (name s) := by
    intro e
    obtain ⟨t,g,r⟩ := (h _).mp e
    cases sep g
    exact r e
  exact no ((h _).mpr ⟨s,rfl,no⟩)

end ReasonProblem.Higher.Diagonal
