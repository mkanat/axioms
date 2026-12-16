import ReasonProblem.Questions.Arithmetic
import ReasonProblem.Questions.Verify
import ReasonProblem.Questions.Transfer

/-! Scope and side-condition tests on raw marks. The same line of
double negation elimination must succeed in just one of the two readers. -/
namespace ReasonProblem.Questions
open Current Arithmetic Written Script Selection
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Ink
open ReasonSpace Term Reading

/-- Under a number parameter and a question parameter ask P(x+u). -/
def shift : Form (Option (Option Empty)) (Option Empty) :=
  .test none (.add (.var none) (.var (some none)))

def shiftProof (m : Mode) : Argument m (.every (.all shift.comprehension)) :=
  .bindQuestion (.close (.start (.comprehension shift trivial)))

def forbidden : Form (Option Empty) Empty :=
  .every (.test none (.var none))

def remove : Argument .translated (.give (Form.empty : Form Empty Empty).deny.deny .empty) :=
  .start (.classical _ rfl)

def selfProof : Argument .direct (Form.yes : Form Empty Empty) := .start (.refl .base)

def required : Argument .direct
    (.give (Form.empty : Form Empty Empty) (.give .yes .empty)) := .start .retain

theorem tests (m : Mode) :
    check m closed closed (record closed closed (shiftProof m)) = some ⟨_,shiftProof m⟩ ∧
    firstLine m closed closed
      (label true true false true false (put closed.more closed forbidden)) = none ∧
    take closed closed (put closed closed.more (.test none .base)) = none ∧
    check .direct closed closed (record closed closed remove) = none ∧
    check .translated closed closed (record closed closed remove) = some ⟨_,remove⟩ ∧
    check .direct closed closed (joint (joint (point false) (record closed closed required))
      (record closed closed selfProof)) = none ∧
    verify .direct (put closed closed .empty) (record closed closed selfProof) = false ∧
    test m [] [] = false :=
  ⟨roundtrip _ _ _,rfl,rfl,rfl,roundtrip _ _ _,rfl,rfl,rfl⟩

theorem embedded {k : Kind} {p : Claim Closed Empty k} (d : TheoremOf p) (m : Mode) :
    ∃ w, test m (statement (includeClaim Empty p)) w = true :=
  ⟨_,accepts (fromBook Empty m d)⟩

theorem fromClassical {k : Kind} {p : Claim Closed Empty k} (d : ClassicalProof.PA p) :
    (∃ w, test .translated (statement (includeClaim Empty p)) w = true) ∧
      ∃ w, test .direct (statement (includeClaim Empty p).negative) w = true :=
  ⟨⟨_,accepts (fromPA Empty d)⟩,⟨_,accepts (fromPA Empty d).consequence⟩⟩

end Ink
end ReasonProblem.Questions
