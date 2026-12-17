import ReasonProblem.Diagrams.UseRule

/-! An actual certificate in the smaller calculus. No two copies of a reference
can form a Collection. The identity step comes from the first regrouping rule
for a formed description. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Raw
open Sign

open Space

abbrev Two := Option (Option Empty)
def stockVar : Pattern Two := .var (some none)
def refVar : Pattern Two := .var none
def layout : Two → Sign := Ink.push (Ink.push Empty.elim)
def yesRef := (form stockVar refVar).write layout
def sameRef := (same stockVar refVar refVar).write layout

theorem firstRule (i : Sign) :
    Under (closedCode grammar i) (code
      (forTwo fun s x => form s x ⟹ᵇ .mark (same s x x)) Empty.elim i) := by
  have c := Under.given (closedCode grammar i)
  exact c.right.right.right.left.left

theorem reference (i : Sign) :
    Under (closedCode grammar i) (arrow (bit i yesRef) (bit i sameRef)) := by
  have a := Under.instantiate (i := i) Empty.elim (after tip) (firstRule i)
  exact Under.instantiate (i := i) (place Empty.elim (after tip)) tip a

theorem refIdentity : Under (accepted grammar yesRef) (accepted grammar sameRef) := by
  have m : MapTerm keep yesRef yesRef :=
    Check.term (form stockVar refVar) (Check.fixedN layout)
  have h : Change keep skip (accepted grammar yesRef) (accepted grammar yesRef) :=
    Check.sameTested grammar skip m
  apply Under.generalP h
  apply Under.discharge
  let f := accepted grammar yesRef
  let k := closedCode grammar tip
  have w : Under (both f k) k := Under.hyp _ _
  exact (w.pass (reference tip)).mp (((Under.given f).add k).openTest tip m w)

def forbidRepeat : Sentence Empty Empty :=
  .allN (.allN (Space.neg (forms stockVar refVar refVar)))

theorem no_repeat_proof : Certificate forbidRepeat := by
  change Proof (allN (allN (no ((forms stockVar refVar refVar).write layout (Empty.elim : Empty → Sign)))))
  apply Proof.generalN
  apply Proof.generalN
  change Proof (no (both ((names stockVar refVar).write layout (Empty.elim : Empty → Sign))
    (both ((names stockVar refVar).write layout (Empty.elim : Empty → Sign))
      (no ((identifies stockVar refVar refVar).write layout (Empty.elim : Empty → Sign))))))
  unfold names identifies
  rw [permittedCode,permittedCode]
  let p := accepted grammar yesRef
  let q := accepted grammar sameRef
  have d := Under.given (both p (both p (no q)))
  exact (d.left.pass refIdentity).contra d.right.right

end Raw

end ReasonProblem.Diagrams.Reflection
