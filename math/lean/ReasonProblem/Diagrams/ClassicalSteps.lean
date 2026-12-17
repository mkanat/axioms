import ReasonProblem.Diagrams.OrdinalInterpretation

/-! Reusable steps on explicit derivations in the stronger book. Its classical
rule is a clause of the object calculus, separate from any classical reasoning
about models. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Henkin
open Sign

open Raw

def ProofOf (p : Sign) := Written calculus (proved p)
def Given (c p : Sign) := ProofOf (arrow c p)

namespace ProofOf
variable {c p q : Sign}

theorem logical : Closed signs logic (Written calculus) :=
  (written_closed calculus).2.1
theorem binders : Closed signs quantifiers (Written calculus) :=
  (written_closed calculus).2.2.1
theorem equalities : Closed signs equations (Written calculus) :=
  (written_closed calculus).2.2.2.1
theorem strong : Closed signs principles (Written calculus) :=
  (written_closed calculus).2.2.2.2

theorem mp (h : ProofOf (arrow p q)) (x : ProofOf p) : ProofOf q :=
  logical.2.2.2.2.2.2 p q h x

theorem under (x : ProofOf p) (c : Sign) : Given c p :=
  mp (Proof.introConst p c).upper x

theorem dne (p : Sign) : ProofOf (arrow (no (no p)) p) := logical.2.2.2.2.2.1 p

theorem forallN (h : ProofOf p) : ProofOf (allN p) := binders.1 _ h
theorem forallP (h : ProofOf p) : ProofOf (allP p) := binders.2.1 _ h

theorem atN {t} (h : ProofOf (allN p)) (g : Change (give t) keep p q) : ProofOf q :=
  mp (binders.2.2.1 _ _ _ (expand g)) h

theorem atP {i} (h : ProofOf (allP p)) (g : Change keep (give i) p q) : ProofOf q :=
  mp (binders.2.2.2.1 _ _ _ (expand g)) h

theorem rewriteEq {t u r} (m : Change (give t) keep p q) (k : Change (give u) keep p r) :
    ProofOf (arrow (eqn t u) (arrow q r)) :=
  equalities.2.1 _ _ _ _ _ (expand m) (expand k)

end ProofOf

namespace Given
variable {c d p q r : Sign}

theorem self (c : Sign) : Given c c := (Proof.identity _).upper
theorem known (h : ProofOf p) : Given c p := h.under c

theorem mp (h : Given c (arrow p q)) (k : Given c p) : Given c q :=
  ProofOf.mp (ProofOf.mp (Proof.distribute _ _ _).upper h) k

theorem pass (h : Given c p) (k : Given p q) : Given c q := mp (known k) h
theorem left (h : Given c (both p q)) : Given c p := h.pass (Proof.first _ _).upper
theorem right (h : Given c (both p q)) : Given c q := h.pass (Proof.last _ _).upper
theorem pair (h : Given c p) (k : Given c q) : Given c (both p q) :=
  mp (mp (known (Proof.pair _ _).upper) h) k

theorem add (h : Given c p) (q : Sign) : Given (both c q) p := (self _).left.pass h
theorem discharge (k : Given (both c p) q) : Given c (arrow p q) :=
  mp (mp (known (Proof.distribute p (both c p) q).upper)
    (known (ProofOf.under k p))) (Proof.pair c p).upper
theorem dne (h : Given c (no (no p))) : Given c p := h.pass (ProofOf.dne p)
theorem absurd (h : Given c tip) (p : Sign) : Given c p :=
  (h.pass (Proof.introConst _ (no p)).upper).dne

theorem generalN (k : Change skip keep c d) (h : Given d p) : Given c (allN p) :=
  ProofOf.mp (ProofOf.binders.2.2.2.2.1 c d p (expand k)) (ProofOf.forallN h)
theorem generalP (k : Change keep skip c d) (h : Given d p) : Given c (allP p) :=
  ProofOf.mp (ProofOf.binders.2.2.2.2.2 c d p (expand k)) (ProofOf.forallP h)

end Given

end Henkin

end ReasonProblem.Diagrams.Reflection
