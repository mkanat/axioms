import ReasonSpace.Foundations.Questions

namespace ReasonSpace.Paper
variable {I : Type*} [Fintype I]

/-- The two bits are weak preference in the named and reversed orders.
Both true encodes a tie. An entry must pass Participation. -/
structure Entry (I : Type*) [Fintype I] where
  subject : W I
  first : W I
  second : W I
  legal : Ask subject first second
  forward : Bool
  backward : Bool
  answer : forward ∨ backward

def Entry.holds (e : Entry I) (r : Weak I) :=
  (e.forward ↔ r e.subject e.first e.second) ∧ (e.backward ↔ r e.subject e.second e.first)

def Fits (r : Weak I) (l : List (Entry I)) := ∀ e ∈ l, e.holds r

end ReasonSpace.Paper
