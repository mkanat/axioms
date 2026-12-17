import ReasonProblem.Diagrams.SuccessorCarrier

/-! Two disjoint injections tag the left and right rows. Both tags are
nonempty, leaving the empty label available as a marker for a bracket. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Target

namespace Carrier
variable {U : Universe} [Fragment U] {K : Carrier U}

def leftTag (K : Carrier U) (x : Obj U) := K.high (K.low x)
def rightTag (K : Carrier U) (x : Obj U) := K.high (K.high x)

theorem leftInj {x y : Obj U} (a : x ∈ᵛ K.labels) (b : y ∈ᵛ K.labels)
    (h : K.leftTag x ≈ᵛ K.leftTag y) : x ≈ᵛ y :=
  lowInj a b (highInj (K.lowHere x) (K.lowHere y) h)

theorem rightInj {x y : Obj U} (a : x ∈ᵛ K.labels) (b : y ∈ᵛ K.labels)
    (h : K.rightTag x ≈ᵛ K.rightTag y) : x ≈ᵛ y :=
  highInj a b (highInj (K.highHere x) (K.highHere y) h)

theorem distinct (K : Carrier U) (x y : Obj U) : ¬K.leftTag x ≈ᵛ K.rightTag y :=
  fun e => K.disjoint x y (highInj (K.lowHere _) (K.highHere _) e)

theorem nonzero (K : Carrier U) (x : Obj U) : ¬K.high x ≈ᵛ empty :=
  fun e => nothing ((K.nonempty x).right e)

def column (K : Carrier U) (x y t : Obj U) := t ≈ᵛ empty ∨
  (∃ z, z ∈ᵛ x ∧ t ≈ᵛ K.leftTag z) ∨ ∃ z, z ∈ᵛ y ∧ t ≈ᵛ K.rightTag z

variable {C : Context U} {x y t : C.X → Obj U}

theorem columnTest (K : Carrier U) (a : Term C x) (b : Term C y) (c : Term C t) :
    Says C (fun w => K.column (x w) (y w) (t w)) := by
  unfold column
  apply Says.or (c.eq (.param _))
  apply Says.or
  · apply Says.existsOne
    exact ((Term.here _).mem a.old).and
      (c.old.eq (K.highTerm (K.lowTerm (Term.here _))))
  apply Says.existsOne
  exact ((Term.here _).mem b.old).and
    (c.old.eq (K.highTerm (K.highTerm (Term.here _))))

theorem columnFormula (K : Carrier U) (x y : Obj U) : FormulaFor (K.column x y) :=
  K.columnTest (.param _) (.param _) (.here _)

def bracket (K : Carrier U) (x y : Obj U) :=
  cut K.labels (K.column x y) (K.columnFormula x y)

theorem bracketTerm (K : Carrier U) (a : Term C x) (b : Term C y) :
    Term C (fun w => K.bracket (x w) (y w)) :=
  Term.cut (p := fun w => K.column (x w) (y w)) (.param _)
    (K.columnTest a.old b.old (.here _))

theorem bracketIn (K : Carrier U) (x y : Obj U) : K.bracket x y ∈ᵛ K.bounds :=
  powerAt.mpr fun _ h => (cutAt.mp h).1

theorem emptyLabel (K : Carrier U) : empty ∈ᵛ K.labels :=
  powerAt.mpr (fun _ h => (nothing h).elim)

theorem blankIn (K : Carrier U) : empty ∈ᵛ K.bounds :=
  powerAt.mpr (fun _ h => (nothing h).elim)

theorem marker (K : Carrier U) (x y : Obj U) : empty ∈ᵛ K.bracket x y :=
  cutAt.mpr ⟨K.emptyLabel,.inl (.refl _)⟩

theorem apart (K : Carrier U) (x y : Obj U) : ¬K.bracket x y ≈ᵛ empty :=
  fun h => nothing ((K.marker x y).right h)

end Carrier

end Target

end ReasonProblem.Diagrams.Reflection
