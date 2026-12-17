import ReasonProblem.Diagrams.ComparingFamilies

/-! A proposed uniform comparison takes a program name and a writing. Construct
a unary test in exactly the same language and a finite proof that no program
name gives that test at every input. This proof uses no mark rules or
induction. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace FiniteProof
open Sign

namespace Comparison

variable {V W : Type}

theorem lifted {σ : V → Expr W} {τ : W → Expr V}
    (h : ∀ i, replace τ (σ i) = atom i) :
    ∀ i, replace (under τ) (under σ i) = atom i := by
  rintro (_|i)
  · rfl
  exact (replace_up τ (σ i)).trans (congrArg up (h i))

theorem restoreTerm {σ : V → Expr W} {τ : W → Expr V}
    (h : ∀ i, replace τ (σ i) = atom i) (x : Expr V) :
    replace τ (replace σ x) = x :=
  (combine σ τ x).trans ((replace_ext h x).trans (replace_atom x))

theorem restore {σ : V → Expr W} {τ : W → Expr V}
    (h : ∀ i, replace τ (σ i) = atom i) (p : Claim V) :
    sub τ (sub σ p) = p := by
  induction p generalizing W with
  | ff => rfl
  | mark t => exact congrArg Claim.mark (restoreTerm h t)
  | eq x y => exact congrArg₂ Claim.eq (restoreTerm h x) (restoreTerm h y)
  | both _ _ a b => exact congrArg₂ Claim.both (a h) (b h)
  | alt _ _ a b => exact congrArg₂ Claim.alt (a h) (b h)
  | imp _ _ a b => exact congrArg₂ Claim.imp (a h) (b h)
  | any _ k => exact congrArg Claim.any (k (lifted h))
  | ex _ k => exact congrArg Claim.ex (k (lifted h))

abbrev Unary (V : Type) := Claim (Option V)
abbrev Binary (V : Type) := Claim (Option (Option V))

def opposite (q : Binary V) : Unary V := no (put q head)

def covers (q : Binary V) (p : Unary V) : Unary V :=
  .any (iffOf q (sub (under shift) p))

theorem specializeAtName (q : Binary V) (p : Unary V) :
    put (iffOf q (sub (under shift) p)) head = iffOf (put q head) p := by
  change iffOf (put q head) (sub (plug head) (sub (under shift) p)) = _
  exact congrArg (iffOf _) (restore (by rintro (_|i) <;> rfl) p)

variable {b : Book} {h : Claim V}

def absurdity {p : Claim V} (e : Proof b false h (iffOf p (no p))) : Proof b false h .ff :=
  let k : Proof b false h (no p) :=
    .assumeThat (.applyTo (.applyTo (e.left.extra p) (.right .given)) (.right .given))
  .applyTo k (.applyTo e.right k)

def missing (q : Binary V) : Proof b false h (.any (no (covers q (opposite q)))) := by
  apply Proof.generalize
  apply Proof.assumeThat
  have d := Proof.hypothesis (b := b) (m := false) (raise h) (covers q (opposite q))
  have k := Proof.specialize head d
  rw [specializeAtName] at k
  exact absurdity k

end Comparison

end FiniteProof

end ReasonProblem.Diagrams.Reflection
