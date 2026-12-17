import Knowing.ThirdTable

/-! # Every answer checked without floating point arithmetic -/

noncomputable section
namespace Knowing.AffineAdvice.Three
open Finset Batch
open Matrix
open scoped Classical ComplexOrder

def part (l : Row) (u : Wire) (x : X) (y : Y) (b : Wire) : G :=
  times (amp l u b)
    (add (times (main x y b) (bar (amp l u b)))
      (times (side x y b) (bar (amp l u (shift x b)))))

set_option maxHeartbeats 3000000 in
/-- Expectation of the unnormalized observable on the unnormalized
state. The eight nonclassical rows have weight eight, the ninth has one. -/
theorem table (l : Row) : ∀ u x y, eight (part l u x y) =
    (weight l * pm (target l u x y), 0) := by
  fin_cases l <;> decide +kernel

end Knowing.AffineAdvice.Three
