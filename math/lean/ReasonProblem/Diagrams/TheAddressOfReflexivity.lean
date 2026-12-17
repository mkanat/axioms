import ReasonProblem.Diagrams.TheFirstThreeRejections

/-! Compute the initial part of the actual
plan for the equality of the blank name with itself. The tail of its
last batch has no effect on the returned bit. -/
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

universe u v

theorem runBound {X : Type u} {Y : Type v} (a : Plan X) (k : X → Plan Y) (b : Sign) :
    (a.bind k).run b = (k (a.run b)).run b := by
  induction a with
  | leaf => rfl
  | ask p _ ih => exact ih (Found p b)

theorem starts {b : Sign} {c : Line} (t : Found (rejectFalse c) b = true) :
    (process tip c).run b = (afterFalse c,false) := by
  change (if Found (rejectFalse c) b then Plan.leaf (afterFalse c,false)
    else .leaf (yes c .bot,true)).run b = _
  rw [t]
  rfl

def secondBatch := Batch.grow (fork tip tip)
def thirdBatch := Batch.grow secondBatch

theorem opening {b : Sign} (h : prepared b) :
    (seek reflexive (code reflexive id) work.firstState).run b = (thirdBatch,thirdLine) := by
  change ((advance reflexive work.firstState).bind (advance reflexive)).run b = _
  rw [runBound]
  have u : (advance reflexive work.firstState).run b = (secondBatch,secondLine) := by
    change (advance reflexive (fork tip tip,firstLine)).run b = _
    rw [advance,runBound,walk,runBound,starts h.1]
    rfl
  rw [u]
  change (advance reflexive (fork tip (fork (fork tip tip) tip),secondLine)).run b = _
  rw [advance,runBound,walk,runBound,starts h.2.1]
  rfl

def thirdTail :=
  let a := fork tip tip
  fork a (fork a (fork (code reflexive id) (fork (fork a tip) (fork (fork a a) tip))))

theorem invalid (b s : Sign) (c : Line) :
    ((walk reflexive (fork (fork tip tip) s) c).run b).2 = ((walk reflexive s c).run b).2 := by
  rw [walk,runBound,runBound]
  rfl

theorem lastTest (b s : Sign) :
    ((walk reflexive (fork (code reflexive id) s) fourthLine).run b).2 =
      !(Found fourthTest b) := by
  rw [walk,runBound,runBound]
  change ((process (code reflexive id) fourthLine).run b).2 = _
  change ((if Found fourthTest b then Plan.leaf (denied fourthLine reflexive,false)
    else .leaf (yes fourthLine reflexive,true)).run b).2 = _
  cases Found fourthTest b <;> rfl

theorem arrived {b : Sign} (h : prepared b) :
    (question reflexive).run b = !(Found fourthTest b) := by
  rw [question,runBound,opening h,runBound]
  change ((walk reflexive (fork tip thirdTail) thirdLine).run b).2 = _
  rw [walk,runBound,starts h.2.2]
  rw [runBound]
  change ((walk reflexive thirdTail fourthLine).run b).2 = _
  unfold thirdTail
  rw [invalid,invalid,lastTest]

theorem selfTest : Consistent ↔ (question reflexive).Settles true := by
  refine ⟨fun g => ?_,fun s => oneBit.mpr fun t => Bool.false_ne_true (t.unique s)⟩
  obtain ⟨b,k⟩ := firstThree
  refine ⟨b,fun d m => (arrived (k d m)).trans ?_⟩
  rw [absent (fourth g)]
  rfl

def earlierOne := fork tip tip
def earlierTwo := fork earlierOne tip
def selfAddress := code reflexive id

theorem firstBits {b : Sign} (h : prepared b) :
    guess b tip = false ∧ guess b earlierOne = false ∧ guess b earlierTwo = false := by
  have k : (question .bot).run b = false := by
    change ((walk .bot (fork tip tip) firstLine).bind fun v => Plan.leaf v.2).run b = _
    rw [runBound,walk,runBound,starts h.1]
    rfl
  exact ⟨k,k,k⟩

theorem fourthBit {b : Sign} (h : prepared b) :
    guess b selfAddress = !(Found fourthTest b) := arrived h

end SetProof.Completion.Revision

end ReasonProblem.Diagrams.Reflection
