import Mathlib.Data.Fintype.Basic
import Mathlib.Data.Fin.VecNotation

/-! Finite checks for the three pairs of drawings in §3.
Enter the three lengths in AB, AC, BC order.
A permutation of these entries picks the two incident sides in order. -/
namespace ReasonComplexity

abbrev Sides := Fin 3 → Nat

def agrees (k : Nat) (s t : Sides) : Prop :=
  ∀ i j, compare (k * s i) (s j) = compare (k * t i) (t j)

instance (k : Nat) (s t : Sides) : Decidable (agrees k s t) := by
  unfold agrees
  infer_instance

theorem ordinary_insufficient :
    agrees 1 ![1,4,5] ![3,4,7] ∧ ¬ agrees 2 ![1,4,5] ![3,4,7] := by decide

theorem half_insufficient :
    agrees 2 ![3,4,1] ![4,3,1] ∧ ¬ agrees 1 ![3,4,1] ![4,3,1] := by decide

theorem nested_separation :
    agrees 1 ![1,8,9] ![3,8,11] ∧ agrees 2 ![1,8,9] ![3,8,11] ∧
    ¬ agrees 4 ![1,8,9] ![3,8,11] := by decide

end ReasonComplexity
