import ReasonProblem.Diagrams.WitnessesForAnAtomicClaim

/-! An explicitly written program. The configuration is one
finite writing. A step can build writings, take either part of a bracket,
compare two writings, and consult a fixed optional source of answers. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Target.Evidence
open Sign Carrier SelfNames

variable {U : Universe} [Fragment U] {K : Carrier U}

namespace Machine

def part (b : Bool) : Sign → Sign
  | tip => tip
  | fork x y => if b then x else y

def equalParts : Sign → Bool
  | tip => false
  | fork x y => @decide (x = y) (Patterns.isEqual x y)

inductive Test where
  | same
  | ask

def Test.read (q : Sign → Bool) : Test → Sign → Bool
  | .same => equalParts
  | .ask => q

inductive Text where
  | current
  | constant (u : Sign)
  | build (x y : Text)
  | take (b : Bool) (x : Text)
  | branch (t : Test) (arg yes no : Text)

def Text.eval (q : Sign → Bool) (x : Sign) : Text → Sign
  | .current => x
  | .constant s => s
  | .build l r => fork (l.eval q x) (r.eval q x)
  | .take b t => part b (t.eval q x)
  | .branch t a l r => if t.read q (a.eval q x) then l.eval q x else r.eval q x

structure Program where
  initial : Text
  step : Text

def Trace (p : Sign → Sign) (x : Sign) : Sign → Prop
  | tip => p x = tip
  | fork y w => p x = fork tip y ∧ Trace p y w

def Program.accepts (p : Program) (q : Sign → Bool) (i j : Sign) :=
  ∃ w, Trace (fun s => p.step.eval q s) (p.initial.eval q (fork i j)) w

def silent (_ : Sign) := false

end Machine

end Target.Evidence

end ReasonProblem.Diagrams.Reflection
