import Mathlib.Tactic.TypeStar

/-! The qualitative language. No field, coordinates or metric on the effects. -/
namespace ReasonSpace

/-- A term can only mention the supplied point labels. -/
inductive Term (P : Type*) where
  /-- A single point label. -/
  | point : P → Term P
  /-- Two terms joined into one description. -/
  | joint : Term P → Term P → Term P

/-- Evaluate a term with the operation `j`, sending each point label through `p`. -/
def Term.eval {P E : Type*} (j : E → E → E) (p : P → E) : Term P → E
  | .point a => p a
  | .joint t u => j (t.eval j p) (u.eval j p)

/-- Each input has equal influence. A redundant fork just keeps its input.
Algebraically this is an idempotent, commutative and medial binary operation. -/
structure Grouping (E : Type*) where
  /-- Join two effects. -/
  j : E → E → E
  /-- A redundant fork keeps its input. -/
  idem : ∀ x, j x x = x
  /-- The order of the two inputs does not matter. -/
  comm : ∀ x y, j x y = j y x
  /-- Exchanging the inner members of two joined pairs keeps the effect. -/
  medial : ∀ a b c d, j (j a b) (j c d) = j (j a c) (j b d)

end ReasonSpace
