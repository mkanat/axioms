import ReasonProblem.Diagrams.MarkTests

/-! The six tests are combined by a case on the tag and decomposition of the
remaining entries. Separation produces one subset of the interpreted signs. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Target

namespace Carrier
variable {U : Universe} [Fragment U] {K : Carrier U}

def Split (K : Carrier U) (x : Obj U) (p : Obj U → Obj U → Prop) :=
  ∃ a b, a ∈ᵛ K.signs ∧ b ∈ᵛ K.signs ∧ x ≈ᵛ K.bracket a b ∧ p a b

variable {x y : Obj U} {p : Obj U → Obj U → Prop} {C : Context U} {a : C.X → Obj U}

theorem splitAt (l : x ∈ᵛ K.signs) (r : y ∈ᵛ K.signs) (f : Relation p) :
    K.Split (K.bracket x y) p ↔ p x y := by
  refine ⟨?_,fun h => ⟨x,y,l,r,.refl _,h⟩⟩
  rintro ⟨a,b,i,j,e,h⟩
  obtain ⟨u,v⟩ := parts l r i j e
  exact (Relation.respects f u v).mpr h

theorem splitFormula (K : Carrier U) {q : C.X → Obj U → Obj U → Prop} (h : Term C a)
    (f : Says C.more.more (fun w => q w.1.1 w.1.2 w.2)) :
    Says C (fun w => K.Split (a w) (q w)) := by
  unfold Split
  apply Says.existsOne
  apply Says.existsOne
  have l := (Term.here C).old
  have r := Term.here C.more
  exact (l.mem (.param _)).and ((r.mem (.param _)).and
    ((h.old.old.eq (K.bracketTerm l r)).and f))

def Checks (K : Carrier U) (w : Obj U) :=
  K.Two w Ink.goal K.Output ∨
  K.Two w Raw.InkTags.nlookup (fun s t => K.Split t (K.LookupN s)) ∨
  K.Two w Raw.InkTags.plookup (fun s t => K.Split t (K.LookupP s)) ∨
  K.Two w Raw.InkTags.mapped (fun s t => K.Split t (K.Mapped s)) ∨
  K.Two w Raw.InkTags.moved (fun s t => K.Split t (fun z u => K.Split u (K.Moved s z))) ∨
  K.One w Raw.InkTags.proved K.Valid

theorem checksFormula (K : Carrier U) : Property K.Checks := by
  intro C w k
  unfold Checks
  have a := (Term.here C).old
  have b := Term.here C.more
  have c := (Term.here C.more.more).old
  have d := Term.here C.more.more.more
  apply Says.or
  · apply K.twoFormula Ink.goal k
    exact K.outputFormula a b
  apply Says.or
  · apply K.twoFormula Raw.InkTags.nlookup k
    apply K.splitFormula b
    exact K.lookupNFormula a.old.old c d
  apply Says.or
  · apply K.twoFormula Raw.InkTags.plookup k
    apply K.splitFormula b
    exact K.lookupPFormula a.old.old c d
  apply Says.or
  · apply K.twoFormula Raw.InkTags.mapped k
    apply K.splitFormula b
    exact K.mappedFormula a.old.old c d
  apply Says.or
  · apply K.twoFormula Raw.InkTags.moved k
    apply K.splitFormula b
    apply K.splitFormula d
    exact K.movedFormula a.old.old.old.old c.old.old (Term.here _).old (.here _)
  apply K.oneFormula Raw.InkTags.proved k
  exact K.validFormula (.here _)

def checked (K : Carrier U) := cut K.signs K.Checks (Property.form K.checksFormula)

theorem checkedAt (i : x ∈ᵛ K.signs) : x ∈ᵛ K.checked ↔ K.Checks x :=
  cutAt.trans ⟨And.right,fun h => ⟨i,h⟩⟩

theorem checkedBound (K : Carrier U) : K.checked ∈ᵛ power K.signs :=
  powerAt.mpr fun _ h => (cutAt.mp h).1

def records (K : Carrier U) (x : K.Token) := x.val ∈ᵛ K.checked

end Carrier

end Target

end ReasonProblem.Diagrams.Reflection
