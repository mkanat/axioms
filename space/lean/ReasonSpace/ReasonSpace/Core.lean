import Mathlib.Analysis.InnerProductSpace.Convex

/-! The qualitative language. No field, coordinates or metric on the effects. -/
namespace ReasonSpace

/-- A term can only mention the supplied point labels. -/
inductive Term (P : Type*) where
  | point : P → Term P
  | joint : Term P → Term P → Term P

def Term.eval (j : E → E → E) (p : P → E) : Term P → E
  | .point a => p a
  | .joint t u => j (t.eval j p) (u.eval j p)

/-- Each input has equal influence. A redundant fork just keeps its input. -/
structure Grouping (E : Type*) where
  j : E → E → E
  idem : ∀ x, j x x = x
  comm : ∀ x y, j x y = j y x
  medial : ∀ a b c d, j (j a b) (j c d) = j (j a c) (j b d)

end ReasonSpace
