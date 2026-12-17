import ReasonProblem.Diagrams.AQuestionAboutOneName

/-! For a fixed finite file compute exactly the yes bits
below the requested bound. The iteration uses finite Collection numeral
labels solely for the comparison system. -/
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

open Selection

def bits (b : Sign) (n : Count) := Selection.select n (fun i => guess b (Calculated.writing i))

theorem listedBits (b : Sign) (n i : Count) :
    member i (bits b n) = true ↔ i <ₙ n ∧ provisional b (Calculated.writing i) :=
  Selection.selected n (fun j => guess b (Calculated.writing j)) i

theorem follows (b : Sign) (n : Count) :
    Calculated.Follows (provisional b) n (bits b n) :=
  fun i k => (listedBits b n i).trans ⟨And.right,fun t => ⟨k,t⟩⟩

end Interval.Possibility.Approximate

end ReasonProblem.Diagrams.Reflection
