import Mathlib.Data.Bool.Basic
import Mathlib.Data.Nat.Basic

/-! # Local exact-one gadgets. All auxiliary bits have determined values. -/

namespace Knowing.Lift

/-- Weight one on three Boolean variables. Use false for an unused port. -/
abbrev One (x y z : Bool) : Prop := x.toNat + y.toNat + z.toNat = 1

theorem link (x a y : Bool) :
    One x a false ∧ One a y false ↔ a = !x ∧ y = x := by
  cases x <;> cases a <;> cases y <;> decide

/-- Choose the z port for AND or the complement of c for XOR. -/
theorem gate (x y z a b c : Bool) :
    One z a (!x) ∧ One z b (!y) ∧ One a b c ↔
    z = (x && y) ∧ a = (x && !y) ∧ b = (!x && y) ∧ c = !(x ^^ y) := by
  cases x <;> cases y <;> cases z <;> cases a <;> cases b <;> cases c <;> decide

/-- Three successive updates of parallel wires implement a crossing. -/
theorem cross (x y r s t : Bool) :
    r = (x ^^ y) ∧ s = (r ^^ y) ∧ t = (r ^^ s) ↔
    r = (x ^^ y) ∧ s = x ∧ t = y := by
  cases x <;> cases y <;> cases r <;> cases s <;> cases t <;> decide

end Knowing.Lift
