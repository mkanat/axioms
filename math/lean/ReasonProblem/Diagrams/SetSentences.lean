import ReasonProblem.Diagrams.OrdinalNames

/-! The target uses just membership and equality. The definitions below are
first-order syntax, with a separate new slot for every binder. No definition
uses a universe of sets. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace FiniteProof
open Sign

namespace SetLanguage
variable {V : Type}

def deny (p : Formula V) : Formula V := .imp p .bot
def equiv (p q : Formula V) : Formula V := .and (.imp p q) (.imp q p)
def subset (a b : V) : Formula V :=
  .all (.imp (.member none (some a)) (.member none (some b)))

def emptyAt (e : V) : Formula V := .all (deny (.member none (some e)))

def nonempty (a : V) : Formula V := .ex (.member none (some a))

def after (s x : V) : Formula V :=
  .all (equiv (.member none (some s)) (.or (.member none (some x)) (.equal none (some x))))

def inductiveSet (w : V) : Formula V :=
  .and (.ex (.and (.member none (some w)) (emptyAt none)))
    (.all (.imp (.member none (some w))
      (.ex (.and (.member none (some (some w))) (after none (some none))))))

def infinity : Formula Empty := .ex (inductiveSet none)
def emptySet : Formula Empty := .ex (emptyAt none)

def extensionality : Formula Empty :=
  .all (.all (.imp
    (.all (equiv (.member none (some (some none))) (.member none (some none))))
    (.equal (some none) none)))

def foundation : Formula Empty :=
  .all (.imp (nonempty none)
    (.ex (.and (.member none (some none))
      (.all (.imp (.member none (some none)) (deny (.member none (some (some none)))))))))

def paired (p x y : V) : Formula V :=
  .all (equiv (.member none (some p)) (.or (.equal none (some x)) (.equal none (some y))))

def pairing : Formula Empty := .all (.all (.ex (paired none (some (some none)) (some none))))

def united (u a : V) : Formula V :=
  .all (equiv (.member none (some u))
    (.ex (.and (.member none (some (some a))) (.member (some none) none))))

def union : Formula Empty := .all (.ex (united none (some none)))

def powerOf (p a : V) : Formula V :=
  .all (equiv (.member none (some p)) (subset none (some a)))

def powerSet : Formula Empty := .all (.ex (powerOf none (some none)))

end SetLanguage

def translate : {V : Type} → Formula V → Claim V
  | _,.equal i j => .eq (.var i) (.var j)
  | _,.member i j => member (.var i) (.var j)
  | _,.bot => .ff
  | _,.and p q => .both (translate p) (translate q)
  | _,.or p q => .alt (translate p) (translate q)
  | _,.imp p q => .imp (translate p) (translate q)
  | _,.all p => .any (.imp (domain head) (translate p))
  | _,.ex p => .ex (.both (domain head) (translate p))

def Proves (induct : Bool) (p : Formula Empty) := TheoremOf order induct (translate p)

end FiniteProof

end ReasonProblem.Diagrams.Reflection
