import ReasonProblem.Diagrams.AskingForAProof

/-! Read an arbitrary writing with free signs. An unsuccessful parse can return
any default formula, since a final comparison checks the entire writing again.
This decision uses only finite comparisons. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace SetProof.Completion
open Sign Check Coding
open FiniteProof hiding no

open Approximation

def inside {V : Type} (f : Sign → V) : Sign → Option V
  | fork tip u => some (f u)
  | _ => none

def uncode : {V : Type} → (Sign → V) → Sign → Formula V
  | _,f,fork Ink.name (fork i j) => .equal (f i) (f j)
  | _,f,fork Ink.literal (fork i j) => .member (f i) (f j)
  | _,f,fork Ink.pair (fork a b) => .and (uncode f a) (uncode f b)
  | _,f,fork Ink.same (fork a b) => .or (uncode f a) (uncode f b)
  | _,f,fork Ink.asks (fork a b) => .imp (uncode f a) (uncode f b)
  | _,f,fork Ink.both t => .all (uncode (inside f) t)
  | _,f,fork Ink.arrow t => .ex (uncode (inside f) t)
  | _,_,_ => .bot

theorem recovers {V : Type} (p : Formula V) (a : V → Sign) (f : Sign → V)
    (e : ∀ i, f (a i) = i) : uncode f (code p a) = p := by
  induction p with
  | bot => rfl
  | equal i j => exact congrArg₂ Formula.equal (e i) (e j)
  | member i j => exact congrArg₂ Formula.member (e i) (e j)
  | and _ _ l r => exact congrArg₂ Formula.and (l _ _ e) (r _ _ e)
  | or _ _ l r => exact congrArg₂ Formula.or (l _ _ e) (r _ _ e)
  | imp _ _ l r => exact congrArg₂ Formula.imp (l _ _ e) (r _ _ e)
  | all _ k | ex _ k =>
    first | apply congrArg Formula.all | apply congrArg Formula.ex
    apply k (Ink.push a) (inside f)
    rintro (_|i)
    · rfl
    exact congrArg some (e i)

theorem formulaCases (s : Sign) : (∃ p, Task.Code s p) ∨ ¬∃ p, Task.Code s p := by
  cases Patterns.isEqual (code (uncode id s) id) s with
  | isTrue h => exact .inl ⟨_,h⟩
  | isFalse h =>
    apply Or.inr
    rintro ⟨p,t⟩
    unfold Task.Code at t
    rw [← t,recovers _ id id (fun _ => rfl)] at h
    exact h rfl

end SetProof.Completion

end ReasonProblem.Diagrams.Reflection
