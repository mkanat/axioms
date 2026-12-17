import ReasonProblem.Diagrams.Deductions

/-! Operations on actual proofs. An assumption is discharged by deriving an
implication. Generalization through an assumption requires a finite
substitution certificate. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Raw
open Sign

def Under (c p : Sign) := Proof (arrow c p)

namespace Under
variable {c d p q r : Sign}

theorem given (c : Sign) : Under c c := Proof.identity c
theorem known (h : Proof p) : Under c p := h.under c
theorem mp (f : Under c (arrow p q)) (a : Under c p) : Under c q :=
  ((Proof.distribute c p q).apply f).apply a

theorem pass (h : Under c p) (k : Under p q) : Under c q :=
  mp (known k) h

theorem bothOf (a : Under c p) (b : Under c q) : Under c (both p q) :=
  mp (mp (known (Proof.pair p q)) a) b

theorem left (h : Under c (both p q)) : Under c p := h.pass (Proof.first p q)
theorem right (h : Under c (both p q)) : Under c q := h.pass (Proof.last p q)
theorem add (h : Under c p) (q : Sign) : Under (both c q) p := (given _).left.pass h
theorem hyp (c p : Sign) : Under (both c p) p := (given _).right

theorem discharge (k : Under (both c p) q) : Under c (arrow p q) :=
  mp (mp (known (Proof.distribute p (both c p) q))
    (known (Proof.under k p))) (Proof.pair c p)

theorem constant (k : Under c p) (q : Sign) : Under c (arrow q p) :=
  k.pass (Proof.introConst _ _)

theorem contra (a : Under c p) (b : Under c (no p)) : Under c tip := mp b a

theorem negated (h : Under (both c p) tip) : Under c (no p) := discharge h

theorem repeatImpossible (p : Sign) : Proof (no (both p (no p))) :=
  contra (given _).left (given _).right

theorem generalN (k : Written bare (moved skip keep c d)) (h : Under d p) :
    Under c (allN p) :=
  Proof.apply (bareRules.2.2.1.2.2.2.2.1 c d p k) (Proof.generalN h)

theorem generalP (k : Written bare (moved keep skip c d)) (h : Under d p) :
    Under c (allP p) :=
  Proof.apply (bareRules.2.2.1.2.2.2.2.2 c d p k) (Proof.generalP h)

theorem specializeN (h : Under c (allN p)) {t}
    (k : Written bare (moved (give t) keep p q)) : Under c q :=
  h.pass (bareRules.2.2.1.2.2.1 p t q k)

theorem specializeP (h : Under c (allP p)) {i}
    (k : Written bare (moved keep (give i) p q)) : Under c q :=
  h.pass (bareRules.2.2.1.2.2.2.1 p i q k)

end Under

end Raw

end ReasonProblem.Diagrams.Reflection
