import ReasonProblem.Diagrams.ReadingAPartialImage

/-! Allow the test for Separation to mention the original set in a dedicated
place. The ordinary scheme can already use this set as an extra parameter. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace SetProof.PartialImages
open Check Completion Coding FiniteProof SetLanguage

variable {V W X : Type} {p : Matrix V} {f : V → W} {g : W → X} {k : V → X}
  {x y a b : W} {h : Formula W}

variable (q : Formula (Option V))

def selects (a b : W) (f : V → W) :=
  Formula.all (equiv (.member none (some b))
    (.and (.member none (some a)) (atOne q none (up f))))

def selection (a : W) (f : V → W) :=
  Formula.ex (selects q (some a) none (up f))

def selectionRule (f : V → W) := Formula.all (selection q none (up f))

def testWithInput (q : Matrix V) : Formula V :=
  .all (selection q none id)

theorem atOneRename (x : W) (e : ∀ i, g (f i) = k i) :
    rename (atOne q x f) g = atOne q (g x) k := by
  apply sequential
  rintro (_|i)
  · rfl
  exact e i

theorem selectsRename (a b : W) (e : ∀ i, g (f i) = k i) :
    rename (selects q a b f) g = selects q (g a) (g b) k := by
  unfold selects
  rw [rename]
  apply congrArg Formula.all
  have l := atOneRename q none (through e)
  exact congrArg (equiv _) (congrArg (Formula.and _) l)

theorem selectionRename (a : W) (e : ∀ i, g (f i) = k i) :
    rename (selection q a f) g = selection q (g a) k :=
  congrArg Formula.ex (selectsRename q (some a) none (through e))

def selectionAt (a : W) (d : Deduction h (selectionRule q f)) :
    Deduction h (selection q a f) := by
  have t := Deduction.specialize a d
  unfold supply at t
  rw [selectionRename q _ (back f a)] at t
  exact t

def testInput (q : Matrix V) :
    Deduction (.all (SetLanguage.separation q)) (testWithInput q) :=
  .general (selectionAt q (f := id) none (atLatest .given))

def ignoringSet (q : Formula (Option V)) : Matrix V := rename q (liftVar some)

theorem unusedSet : testWithInput (ignoringSet q) = SetLanguage.separation q := by
  unfold testWithInput selection selects SetLanguage.separation
  refine congrArg Formula.all (congrArg Formula.ex (congrArg Formula.all ?_))
  apply congrArg (equiv _)
  apply congrArg (Formula.and _)
  apply sequential
  rintro (_|i) <;> rfl

end SetProof.PartialImages

end ReasonProblem.Diagrams.Reflection
