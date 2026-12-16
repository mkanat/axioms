import ReasonProblem.Finite.Digits

/-! The variable data of a six-column interface, written and read by
finite manipulations of the two marks. The numeral spelling is available
at the start. No conversion to an external numerical type occurs. -/
namespace ReasonProblem.Simulate.Marks
open Current Selection
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

def carry : List Bool → List Bool
  | [] => [true]
  | false::w => true::w
  | true::w => false::carry w

def digits (x : Count) := Attach.iterate [] carry x

def value : List Bool → Count
  | [] => zero
  | i::w => front i (value w)

theorem carry_adds (w : List Bool) : value (carry w) = next (value w) := by
  induction w with
  | nil => rfl
  | cons i w h =>
    cases i
    · rfl
    change twice (value (carry w)) = next (next (twice (value w)))
    rw [h,twice_next]

theorem numeral : ∀ x, value (digits x) = x :=
  Attach.every (fun x => value (digits x) = x) rfl
    (fun x e => (carry_adds (digits x)).trans (congrArg next e))

def blocks : List Bool → List Bool
  | [] => [false,false,false,true,false,true]
  | i::w => false::false::true::i::blocks w

def print (x : Count) := blocks (digits x)

/-- The output is known to be well formed. No claim about malformed
columns is needed to use this decoder. -/
def read : List Bool → Count
  | false::false::true::i::w => front i (read w)
  | _ => zero

theorem read_blocks (w : List Bool) : read (blocks w) = value w := by
  induction w with
  | nil => rfl
  | cons i w h => exact congrArg (front i) h

theorem read_print (x : Count) : read (print x) = x :=
  (read_blocks (digits x)).trans (numeral x)

end ReasonProblem.Simulate.Marks
