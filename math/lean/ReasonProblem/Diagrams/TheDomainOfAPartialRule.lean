import ReasonProblem.Diagrams.TheObstructionWithCompletions

/-! Compare two presentations of the Replacement scheme. Keep the original
input and output slots of the matrix distinct from all its parameter slots. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace SetProof.PartialImages
open Check Completion Coding FiniteProof SetLanguage

abbrev Matrix (V : Type) := Formula (Option (Option V))
variable {V W : Type}

def up (f : V → W) := fun i => some (f i)

def definedAt (p : Matrix V) (x : W) (f : V → W) :=
  Formula.ex (atTwo p (some x) none (up f))

def atMostOne (p : Matrix V) (x : W) (f : V → W) :=
  Formula.all (.all (.imp (atTwo p (some (some x)) (some none) (up (up f)))
    (.imp (atTwo p (some (some x)) none (up (up f))) (.equal (some none) none))))

def single (p : Matrix V) (a : W) (f : V → W) :=
  Formula.all (.imp (.member none (some a)) (atMostOne p none (up f)))

def domain (p : Matrix V) (a b : W) (f : V → W) :=
  Formula.all (equiv (.member none (some b))
    (.and (.member none (some a)) (definedAt p none (up f))))

def cut (p : Matrix V) (a : W) (f : V → W) :=
  Formula.ex (domain p (some a) none (up f))

def contains (p : Matrix V) (a y : W) (f : V → W) :=
  Formula.ex (.and (.member none (some a)) (atTwo p none (some y) (up f)))

def rangeOf (p : Matrix V) (a : W) (f : V → W) :=
  Formula.ex (image p (some a) none (up f))

def partialImage (p : Matrix V) : Formula V :=
  .all (.imp (single p none some) (rangeOf p none some))

def filtered (p : Matrix V) : Formula V := .all (cut p none some)

theorem totalForm (p : Matrix V) (a : W) (f : V → W) :
    functional p a f = .all (.imp (.member none (some a))
      (.and (definedAt p none (up f)) (atMostOne p none (up f)))) := rfl

theorem imageForm (p : Matrix V) (a b : W) (f : V → W) :
    image p a b f =
      .all (equiv (.member none (some b)) (contains p (some a) none (up f))) := rfl

end SetProof.PartialImages

end ReasonProblem.Diagrams.Reflection
