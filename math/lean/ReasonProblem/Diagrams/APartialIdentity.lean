import ReasonProblem.Diagrams.TheInputSetInSeparation

/-! For a test on potential outputs, relate an input to an equal output passing
the test. This gives a single-valued rule even when the test never succeeds. -/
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

def partialIdentity : Matrix V :=
  .and (.equal (some none) none) (rename q (liftVar some))

theorem identityRule (x y : W) (f : V → W) :
    atTwo (partialIdentity q) x y f = .and (.equal x y) (atOne q y f) := by
  apply congrArg (Formula.and _)
  apply sequential
  rintro (_|i) <;> rfl

def identitySingle (a : W) (f : V → W) : Deduction h (single (partialIdentity q) a f) := by
  unfold single atMostOne
  rw [identityRule,identityRule]
  exact .general (.assumeThat (.general (.general (.assumeThat (.assumeThat
    (.trans (.symm (.left (.right (.left .given)))) (.left (.right .given))))))))

def passes (d : Deduction h (contains (partialIdentity q) a y f)) :
    Deduction h (.and (.member y a) (atOne q y f)) := by
  unfold contains at d
  rw [identityRule] at d
  apply Deduction.useOne d
  unfold older
  rw [rename,atOneRename q _ (push f)]
  exact .both (.changeLeft (.left (.right (.right .given))) (.left (.right .given)))
    (.right (.right (.right .given)))

def kept (d : Deduction h (.and (.member y a) (atOne q y f))) :
    Deduction h (contains (partialIdentity q) a y f) := by
  apply output y d.left
  rw [identityRule]
  exact .both .same d.right

def selectedImage (d : Deduction h (image (partialIdentity q) a b f)) :
    Deduction h (selects q a b f) := by
  rw [imageForm] at d
  have t := atLatest d
  exact .general (.both
    (.assumeThat (passes q (.applyTo (t.left.extra _) (.right .given))))
    (.assumeThat (.applyTo (t.right.extra _) (kept q (.right .given)))))

end SetProof.PartialImages

end ReasonProblem.Diagrams.Reflection
