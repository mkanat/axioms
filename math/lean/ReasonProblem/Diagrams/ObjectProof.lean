import ReasonProblem.Diagrams.ProofMeaning

/-! A proof is a finite tree of the displayed deductions. The flag explicitly
records permission to induct on the construction of a writing. The two rules
for a mark use just the last-step formula computed from the grammar. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace FiniteProof
open Sign

section
variable {V : Type}

def toTwo (p : Claim (Option V)) (t : Expr (Option (Option V))) :=
  sub (place (fun i => shift (some i)) t) p

def stepPremise (h : Claim V) (p : Claim (Option V)) :=
  Claim.both (raise (raise h)) (.both (toTwo p (up head)) (toTwo p head))

end

inductive Proof (b : Book) (induct : Bool) : {V : Type} → Claim V → Claim V → Type 1 where
  | given : Proof b induct p p
  | pass : Proof b induct h p → Proof b induct p q → Proof b induct h q
  | contradiction : Proof b induct h .ff → Proof b induct h p
  | both : Proof b induct h p → Proof b induct h q → Proof b induct h (.both p q)
  | left : Proof b induct h (.both p q) → Proof b induct h p
  | right : Proof b induct h (.both p q) → Proof b induct h q
  | first : Proof b induct h p → Proof b induct h (.alt p q)
  | second : Proof b induct h q → Proof b induct h (.alt p q)
  | split : Proof b induct h (.alt p q) → Proof b induct (.both h p) r →
      Proof b induct (.both h q) r → Proof b induct h r
  | assumeThat : Proof b induct (.both h p) q → Proof b induct h (.imp p q)
  | applyTo : Proof b induct h (.imp p q) → Proof b induct h p → Proof b induct h q
  | generalize : Proof b induct (raise h) p → Proof b induct h (.any p)
  | specialize (t : Expr V) {p : Claim (Option V)} : Proof b induct h (.any p) →
      Proof b induct h (put p t)
  | exhibit (t : Expr V) {p : Claim (Option V)} : Proof b induct h (put p t) →
      Proof b induct h (.ex p)
  | useWitness : Proof b induct h (.ex p) → Proof b induct (.both (raise h) p) (raise q) →
      Proof b induct h q
  | substitute {X : Type} (σ : V → Expr X) {p q : Claim V} :
      Proof b induct p q → Proof b induct (sub σ p) (sub σ q)
  | same : Proof b induct h (.eq t t)
  | reverse : Proof b induct h (.eq t u) → Proof b induct h (.eq u t)
  | trans : Proof b induct h (.eq t u) → Proof b induct h (.eq u v) → Proof b induct h (.eq t v)
  | rewriteAt (p : Claim (Option V)) {t u : Expr V} : Proof b induct h (.eq t u) →
      Proof b induct h (put p t) → Proof b induct h (put p u)
  | pair : Proof b induct h (.eq a c) → Proof b induct h (.eq d e) →
      Proof b induct h (.eq (.pair a d) (.pair c e))
  | unpair : Proof b induct h (.eq (.pair a d) (.pair c e)) →
      Proof b induct h (.both (.eq a c) (.eq d e))
  | apart : Proof b induct h (.eq blank (.pair a d)) → Proof b induct h .ff
  | literal (x y : Sign) :
      Proof b induct h (.eq (.lit (fork x y)) (.pair (.lit x) (.lit y)))
  | inspect (t : Expr V) : Proof b induct h (.mark t) → Proof b induct h (last b t)
  | finish (t : Expr V) : Proof b induct h (last b t) → Proof b induct h (.mark t)
  | build (p : Claim (Option V)) : induct = true → Proof b induct h (put p blank) →
      Proof b induct (stepPremise h p) (toTwo p (.pair (up head) head)) →
      Proof b induct h (.any p)

def TheoremOf (b : Book) (induct : Bool) (p : Claim Empty) := Proof b induct yes p

end FiniteProof

end ReasonProblem.Diagrams.Reflection
