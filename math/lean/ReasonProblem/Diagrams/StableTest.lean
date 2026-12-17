import ReasonProblem.Diagrams.ProofBook

/-! Interpret the classical calculus using propositions that are closed under
removal of a double negation. No excluded middle is needed to give this
reading. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Raw
open Sign

def Firm (p : Prop) := ¬¬p → p

theorem Firm.no : Firm False := fun h => h id

theorem Firm.and {p q : Prop} (a : Firm p) (b : Firm q) : Firm (p ∧ q) :=
  fun h => ⟨a (fun e => h fun k => e k.1),b (fun e => h fun k => e k.2)⟩

theorem Firm.imp {p q : Prop} (b : Firm q) : Firm (p → q) :=
  fun h u => b fun e => h fun k => e (k u)

theorem Firm.forallOver {X : Type} {p : X → Prop} (a : ∀ x, Firm (p x)) :
    Firm (∀ x, p x) := fun h x => a x fun e => h fun k => e (k x)

theorem Firm.agreement {p q : Prop} (a : Firm p) (b : Firm q) : Firm (p ↔ q) :=
  fun h => ⟨Firm.imp b fun e => h fun k => e k.mp,
    Firm.imp a fun e => h fun k => e k.mpr⟩

theorem parts {a b x y : Sign} (e : fork a b = fork x y) : a = x ∧ b = y := by
  cases e
  exact ⟨rfl,rfl⟩

def isTip : Sign → Prop
  | .tip => True
  | .fork _ _ => False

theorem apart (a b : Sign) : tip ≠ fork a b :=
  fun e => Eq.mp (congrArg isTip e) trivial

theorem Firm.equal (x y : Sign) : Firm (x = y) := by
  induction x generalizing y with
  | tip =>
    cases y with
    | tip => exact fun _ => rfl
    | fork _ _ => exact fun h => (h (apart _ _)).elim
  | fork a b l r =>
    cases y with
    | tip => exact fun h => (h (apart _ _).symm).elim
    | fork x y =>
      intro h
      exact congrArg₂ fork (l _ fun e => h fun k => e (parts k).1)
        (r _ fun e => h fun k => e (parts k).2)

def answers : Range Sign := fun U => ∀ x, Firm (U x)
abbrev Row := {U : Sign → Prop // answers U}
abbrev Names := Sign → Sign
abbrev Rows := Sign → Row

def add {X : Type} (f : Sign → X) (x : X) : Sign → X
  | .tip => x
  | .fork _ i => f i

def noneAt : Row := ⟨fun _ => False,fun _ => Firm.no⟩

end Raw

end ReasonProblem.Diagrams.Reflection
