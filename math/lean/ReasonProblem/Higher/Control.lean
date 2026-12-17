import ReasonProblem.Higher.Loop

/-! A single rule for every table. Test the yes and no rows of the
current observation. If neither settles the matter, extend it once. -/
namespace ReasonProblem.Higher.Loop
open Current Selection
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

inductive Action where
  | ask (row : Count) (s : State) (b : Bool)
  | extend (row : Count) (s : State)
  | finish (b : Bool)

def answered (i : Count) (s : State) (b a : Bool) : Action :=
  if a then .finish b else if b then .ask i s false else .extend i s

def run : Action → Bool ⊕ (Count × (Bool → Action))
  | .ask i s b => .inr (table (slot (front b i) s),answered i s b)
  | .extend i s =>
    .inr (data s.position,fun a => .ask i ⟨next s.position,front a s.seen⟩ true)
  | .finish b => .inl b

def begin (i : Count) := Action.ask i initial true

end ReasonProblem.Higher.Loop
