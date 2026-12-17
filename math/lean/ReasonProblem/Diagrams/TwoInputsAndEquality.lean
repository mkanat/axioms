import ReasonProblem.Diagrams.ChoosingFromAPair

/-! A decision on equality of the two inputs suffices for the linked-value
property, with the two supplied witnesses. Only an equality case split is
needed in this direction. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace SetProof.Splits
open Check Completion Coding FiniteProof SetLanguage

variable {V : Type} {h : Formula V} {x y u v : V}

def equalityCases : Statement := .all (.all (splitOn (.equal (some none) none)))

theorem closedCase : Closure (@Middle) equalityCases :=
  .bind (.bind (.start ⟨_,rfl⟩))

def usingEquality (e : Deduction h (splitOn (.equal u v)))
    (l : Deduction h (.member x u)) (r : Deduction h (.member y v)) : Deduction h (linked u v) := by
  apply Deduction.casesOf e
  · apply Deduction.exhibit x
    apply Deduction.exhibit x
    apply Deduction.both (l.extra _)
    exact .both (.changeRight (.right .given) (l.extra _)) (.assumeThat .same)
  apply Deduction.exhibit x
  apply Deduction.exhibit y
  apply Deduction.both (l.extra _)
  apply Deduction.both (r.extra _)
  exact .assumeThat (.absurd (.applyTo (.right (.left .given)) (.right .given)))

def specializeTwo (t : Deduction h (liftClosed forTwo)) (a : Deduction h (.member x u))
    (b : Deduction h (.member y v)) : Deduction h (linked u v) :=
  .applyTo (.applyTo (.specialize y (.specialize x (.specialize v (.specialize u t)))) a) b

def specializeEquality (u v : V) (d : Deduction h (liftClosed equalityCases)) :
    Deduction h (splitOn (.equal u v)) :=
  .specialize v (.specialize u d)

def fromEquality : Deduction equalityCases forTwo := by
  apply Deduction.general
  apply Deduction.general
  apply Deduction.general
  apply Deduction.general
  apply Deduction.assumeThat
  apply Deduction.assumeThat
  exact usingEquality (specializeEquality _ _ (.left (.left .given)))
    (.right (.left .given)) (.right .given)

end SetProof.Splits

end ReasonProblem.Diagrams.Reflection
