import ReasonProblem.Diagrams.CertificateLetters

/-! Serialize a deduction using only the formulas and variables needed to
reconstruct its inferences. Weakening is handled by changing the names of all
the old free letters in the child. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace SetProof.Check
open Sign Henkin

open Approximation

def write : {V : Type} → {h p : Formula V} → Deduction h p → (V → Sign) → Sign
  | _,_,_,.given,_ => node .given tip tip tip tip
  | _,_,_,@Deduction.pass _ _ p _ a b,f => node .pass (code p f) (write a f) (write b f) tip
  | _,_,_,.absurd a,f => node .absurd tip (write a f) tip tip
  | _,_,_,.both a b,f => node .both tip (write a f) (write b f) tip
  | _,_,_,@Deduction.left _ _ _ q a,f => node .left (code q f) (write a f) tip tip
  | _,_,_,@Deduction.right _ _ p _ a,f => node .right (code p f) (write a f) tip tip
  | _,_,_,.introL a,f => node .introL tip (write a f) tip tip
  | _,_,_,.introR a,f => node .introR tip (write a f) tip tip
  | _,_,_,@Deduction.casesOf _ _ p q _ a b c,f =>
    node .casesOf (fork (code p f) (code q f)) (write a f) (write b f) (write c f)
  | _,_,_,.assumeThat a,f => node .assumeThat tip (write a f) tip tip
  | _,_,_,@Deduction.applyTo _ _ p _ a b,f => node .applyTo (code p f) (write a f) (write b f) tip
  | _,_,_,.more a,f => write a (fun i => f (some i))
  | _,_,_,.general a,f => node .general tip (write a (Ink.push f)) tip tip
  | _,_,_,@Deduction.specialize _ _ x p a,f =>
    node .specialize (fork (f x) (code p (Ink.push f))) (write a f) tip tip
  | _,_,_,.exhibit x a,f => node .exhibit (f x) (write a f) tip tip
  | _,_,_,@Deduction.useOne _ _ p _ a b,f =>
    node .useOne (code p (Ink.push f)) (write a f) (write b (Ink.push f)) tip
  | _,_,_,@Deduction.same _ _ x,f => node .same (f x) tip tip tip
  | _,_,_,.symm a,f => node .symm tip (write a f) tip tip
  | _,_,_,@Deduction.trans _ _ _ y _ a b,f => node .trans (f y) (write a f) (write b f) tip
  | _,_,_,@Deduction.changeLeft _ _ x _ _ a b,f =>
    node .changeLeft (f x) (write a f) (write b f) tip
  | _,_,_,@Deduction.changeRight _ _ x _ _ a b,f =>
    node .changeRight (f x) (write a f) (write b f) tip

end SetProof.Check

end ReasonProblem.Diagrams.Reflection
