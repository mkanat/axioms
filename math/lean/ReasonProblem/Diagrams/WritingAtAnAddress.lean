import ReasonProblem.Diagrams.AskingForTheSecondBit

/-! Compute the unique writing at a Collection numeral label. Unpack
both earlier addresses by bounded search. The original label bounds the
depth of the calculation. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Interval.Possibility
open Sign Space Line Formation CollectionRatioSyntax

namespace Calculated
open Quantity CollectionOrderSyntax

open Arity Selection

def unpack (t : Count → Sign) (n : Count) :=
  if isFirst n then tip else fork (t (firstPart n)) (t (secondPart n))

def decode (d : Count) := Attach.iterate (fun _ => tip) unpack d

def writing (n : Count) := decode n n

theorem forkAt (x y d : Count) :
    decode (next d) (key x y) = fork (decode d x) (decode d y) := by
  change unpack (decode d) (key x y) = _
  have h : ¬isFirst (key x y) = true := fun e => Sign.apart _ _ ((first_test _).mp e)
  rw [unpack,ite_eq_right h,firstPart_key,secondPart_key]

theorem enough (u : Sign) : ∀ d, u.label ≤ₙ d → decode d u.label = u := by
  induction u with
  | tip =>
    intro d _
    rcases Arithmetic.split d with rfl|⟨i,rfl⟩ <;> rfl
  | fork x y l r =>
    intro d h
    rcases Arithmetic.split d with rfl|⟨i,rfl⟩
    · exact (Sign.apart _ _ (zero_iff h)).elim
    have a := lt_next.mp ((key_left y.label x.label).then_le h)
    have b := lt_next.mp ((key_right y.label x.label).then_le h)
    exact (forkAt _ _ _).trans (congrArg₂ fork (l i a) (r i b))

theorem atLabel (u : Sign) : writing u.label = u := enough u _ (le_self _)

theorem atWriting (n : Count) : (writing n).label = n := by
  obtain ⟨u,rfl⟩ := Sign.present n
  exact congrArg label (atLabel u)

end Calculated

end Interval.Possibility

end ReasonProblem.Diagrams.Reflection
