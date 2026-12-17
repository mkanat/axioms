import ReasonProblem.Diagrams.PositiveColumnTests

/-! Look in a given batch for the names of the record and
its entries, together with witnesses to all nine positive tests. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Target.Evidence
open Sign Carrier SelfNames

variable {U : Universe} [Fragment U] {K : Carrier U}

namespace Search
variable {f : Sign → Obj U} {R : Search K}

variable (R) {C : Context U} {d x y z k l r : C.X → Obj U}

def tests (d x y z k l r : Obj U) :=
  R.V.Seen d k (K.literal R.records) ∧
    (R.V.Seen d z k ∧ R.V.Seen d (K.literal R.zero) z) ∧
    (R.V.Seen d l k ∧ R.V.Seen d l (K.literal R.leftsName) ∧ R.V.Seen d x l) ∧
    (R.V.Seen d r k ∧ R.V.Seen d r (K.literal R.rightsName) ∧ R.V.Seen d y r)

theorem testsFormula (p : Term C d) (a : Term C x) (b : Term C y) (c : Term C z)
    (s : Term C k) (u : Term C l) (v : Term C r) :
    Says C (fun w => R.tests (d w) (x w) (y w) (z w) (k w) (l w) (r w)) := by
  have first := (R.V.seenFormula p c s).and (R.V.seenFormula p (.param (K.literal R.zero)) c)
  have second := (R.V.seenFormula p u s).and
    ((R.V.seenFormula p u (.param (K.literal R.leftsName))).and (R.V.seenFormula p a u))
  have third := (R.V.seenFormula p v s).and
    ((R.V.seenFormula p v (.param (K.literal R.rightsName))).and (R.V.seenFormula p b v))
  exact (R.V.seenFormula p s (.param _)).and (first.and (second.and third))

def Step (d x y z : Obj U) :=
  z ∈ᵛ d ∧ ∃ k l r, k ∈ᵛ d ∧ l ∈ᵛ d ∧ r ∈ᵛ d ∧ R.tests d x y z k l r

theorem stepFormula (g : Term C d) (a : Term C x) (b : Term C y) (c : Term C z) :
    Says C (fun w => R.Step (d w) (x w) (y w) (z w)) := by
  unfold Step
  apply Says.and (c.mem g)
  apply Says.existsOne
  apply Says.existsOne
  apply Says.existsOne
  have k := (Term.here C).old.old
  have l := (Term.here C.more).old
  have r := Term.here C.more.more
  have t := g.old.old.old
  exact (k.mem t).and ((l.mem t).and ((r.mem t).and
    (R.testsFormula t a.old.old.old b.old.old.old c.old.old.old k l r)))

end Search

end Target.Evidence

end ReasonProblem.Diagrams.Reflection
