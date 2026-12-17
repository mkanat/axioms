import ReasonProblem.Diagrams.TheAddressOfReflexivity

/-! After the first three negative bits there
is a fixed window. A single legal comparison in that window reads the
equality of the first name with itself. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Interval.Possibility.Approximate
open Sign Space Line Formation CollectionRatioSyntax
open Quantity CollectionOrderSyntax SetProof Completion Revision

variable {s : Sign} {F : Axis s} {n : Count} {b c d : Sign} {a : Record}

variable {v : Window}

def after (F : Axis s) (v : Window) (u : Sign) := Calculated.update F u.label v false

theorem down {u : Sign} (h : Stage F (provisional b) u.label v) (k : guess b u = false) :
    Stage F (provisional b) (next u.label) (after F v u) := by
  apply h.step
  apply Calculated.moves
  rw [Calculated.atLabel]
  exact ⟨fun t => k.trans t,fun t => k.symm.trans t⟩

def window (F : Axis s) :=
  after F (after F (after F (.start F) tip) earlierOne) earlierTwo

theorem inPlace (F : Axis s) (h : Revision.prepared b) :
    Stage F (provisional b) selfAddress.label (window F) := by
  obtain ⟨l,m,t⟩ := firstBits h
  exact down (down (down Stage.base l) m) t

def mark (F : Axis s) := (window F).mid

theorem permitted (F : Axis s) :
    Ask s F.A F.C (mark F) ∧ Built s F.A ∧ Built s F.C ∧ Built s (mark F) := by
  obtain ⟨b,t⟩ := firstThree
  have k := (inPlace F (t b (.refl b))).ready
  exact ⟨k.ask,(fixedA F).legal,.single (listed_iff.mpr F.c.property),k.middle.legal⟩

theorem firstAnswer (F : Axis s) (h : Revision.prepared b) :
    Window.Reply F (window F) (answers F (provisional b)) (!(Found fourthTest b)) := by
  obtain ⟨v,_,k,l,_⟩ := (inPlace F h).replies (definite b) (u := selfAddress) rfl
  have t : v = !(Found fourthTest b) := (same_answer k).trans (fourthBit h)
  exact t ▸ l

end Interval.Possibility.Approximate

end ReasonProblem.Diagrams.Reflection
