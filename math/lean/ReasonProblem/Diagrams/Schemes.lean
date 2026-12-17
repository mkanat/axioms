import ReasonProblem.Diagrams.DeepChoice
import ReasonProblem.Diagrams.Translation

/-! The two schemes with any free parameters. Substitution into the matrix
gives separate places to the bound input, output and the given parameters. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace FiniteProof
open Sign

namespace SetLanguage
open Coding
variable {V W : Type}

def atOne (p : Formula (Option V)) (x : W) (f : V → W) :=
  rename p (place f x)

def atTwo (p : Formula (Option (Option V))) (x y : W) (f : V → W) :=
  rename p (place (place f x) y)

def separation (p : Formula (Option V)) : Formula V :=
  .all (.ex (.all (equiv (.member none (some none))
    (.and (.member none (some (some none)))
      (atOne p none (fun i => some (some (some i))))))))

def functional (p : Formula (Option (Option V))) (a : W) (f : V → W) : Formula W :=
  .all (.imp (.member none (some a))
    (.and (.ex (atTwo p (some none) none (fun i => some (some (f i)))))
      (.all (.all (.imp
        (atTwo p (some (some none)) (some none) (fun i => some (some (some (f i)))))
        (.imp (atTwo p (some (some none)) none (fun i => some (some (some (f i)))))
          (.equal (some none) none)))))))

def image (p : Formula (Option (Option V))) (a b : W) (f : V → W) : Formula W :=
  .all (equiv (.member none (some b))
    (.ex (.and (.member none (some (some a)))
      (atTwo p none (some none) (fun i => some (some (f i)))))))

def replacement (p : Formula (Option (Option V))) : Formula V :=
  .all (.imp (functional p none some)
    (.ex (image p (some none) none (fun i => some (some i)))))

def nonemptyPart : Formula Empty := separation (nonempty none)

def constantImage : Formula Empty :=
  .all (replacement (.equal none (some (some none))))

end SetLanguage

end FiniteProof

end ReasonProblem.Diagrams.Reflection
