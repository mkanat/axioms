import ReasonProblem.Diagrams.ReadingTheEventualAnswers

/-! Before reaching the first equality the procedure
tests falsity three times. Each of these tests is refutable regardless
of the starting condition. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace SetProof.Completion.Revision
open Sign Check Coding Space Approximation
open Henkin (Block)
open FiniteProof hiding no

def rejectFalse (c : Line) := rejection (.and c .bot)

theorem alwaysReject (c : Line) : Confirms (rejectFalse c) :=
  (refuses _).mp ⟨_,.one (.inl (.tested .empty)),⟨.right (.right .given)⟩⟩

def afterFalse (c : Line) := denied c .bot
def firstLine := begins .bot
def secondLine := afterFalse firstLine
def thirdLine := afterFalse secondLine
def fourthLine := afterFalse thirdLine

def prepared (b : Sign) :=
  Found (rejectFalse firstLine) b = true ∧
  Found (rejectFalse secondLine) b = true ∧
  Found (rejectFalse thirdLine) b = true

theorem firstThree : ∃ b, ∀ d, Grows b d → prepared d := by
  obtain ⟨i,t⟩ := alwaysReject firstLine
  obtain ⟨j,u⟩ := alwaysReject secondLine
  obtain ⟨k,v⟩ := alwaysReject thirdLine
  refine ⟨fork i (fork j (fork k tip)),fun d h => ?_⟩
  exact ⟨found.mpr ⟨_,h _ (.here _ _),t⟩,
    found.mpr ⟨_,h _ (.more _ (.here _ _)),u⟩,
    found.mpr ⟨_,h _ (.more _ (.more _ (.here _ _))),v⟩⟩

def fourthTest := rejection (.and fourthLine reflexive)

theorem fourthIff : Confirms fourthTest ↔ Confirms .bot := by
  refine ⟨fun t => ?_,fun k => allProofs k _⟩
  obtain ⟨q,l,⟨u⟩⟩ := (refuses _).mpr t
  let a := Formula.and (liftClosed (V := Sign) q) firstLine
  have d : Deduction a (no .bot) := .assumeThat (.right .given)
  have w : Deduction a fourthLine := .both (.both (.both (.right .given) d) d) d
  exact (verifiesZFC .bot).mpr (discharge zfcBasis
    ⟨q,l,⟨.pass (.both (.left .given) (.both w .same)) u⟩⟩)

theorem fourth (g : Consistent) : ¬Confirms fourthTest :=
  fun t => safe.mp g (fourthIff.mp t)

end SetProof.Completion.Revision

end ReasonProblem.Diagrams.Reflection
