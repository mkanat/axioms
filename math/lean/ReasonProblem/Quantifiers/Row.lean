import ReasonProblem.Higher.Loop

/-! One positive row. The control has no bound on the number
of trials and has no instruction for declaring failure. -/
namespace ReasonProblem.Quantifiers.Row
open Current Selection Higher.Loop
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

inductive Action where
  | consult (row : Count) (s : State)
  | extend (row : Count) (s : State)
  | finish

def run : Action → Bool ⊕ (Count × (Bool → Action))
  | .consult i s => .inr (table (slot i s),fun b => if b then .finish else .extend i s)
  | .extend i s =>
    .inr (data s.position,fun b => .consult i ⟨next s.position,front b s.seen⟩)
  | .finish => .inl true

def begin (i : Count) := Action.consult i initial

end ReasonProblem.Quantifiers.Row
