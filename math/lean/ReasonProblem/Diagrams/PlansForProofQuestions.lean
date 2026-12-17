import ReasonProblem.Diagrams.LookingInAFiniteFile

/-! A finite tree of yes or no questions about proofs.
At run time evaluate just one branch. The specification treats an
affirmative answer as proof existence and a negative one as nonexistence.
It does not require a decision procedure. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace SetProof.Completion.Revision
open Sign Check Coding Space Approximation
open Henkin (Block)
open FiniteProof hiding no

universe u v

inductive Plan (X : Type u) where
  | leaf (x : X)
  | ask (p : Statement) (next : Bool → Plan X)

namespace Plan
variable {X : Type u} {Y : Type v}

def run (b : Sign) : Plan X → X
  | .leaf x => x
  | .ask p next => (next (Found p b)).run b

def bind (k : X → Plan Y) : Plan X → Plan Y
  | .leaf x => k x
  | .ask p next => .ask p (fun a => (next a).bind k)

def Valid : Plan X → (X → Prop) → Prop
  | .leaf x,Q => Q x
  | .ask p next,Q =>
    (Confirms p → (next true).Valid Q) ∧ (¬Confirms p → (next false).Valid Q)

variable {a : Plan X} {P Q : X → Prop} {R : Y → Prop}

theorem Valid.map (h : a.Valid P) (t : ∀ x, P x → Q x) : a.Valid Q := by
  induction a with
  | leaf x => exact t x h
  | ask p _ ih => exact ⟨fun e => ih true (h.1 e),fun e => ih false (h.2 e)⟩

theorem Valid.thenDo {k : X → Plan Y} (h : a.Valid P) (t : ∀ x, P x → (k x).Valid R) :
    (a.bind k).Valid R := by
  induction a with
  | leaf x => exact t x h
  | ask p _ ih => exact ⟨fun e => ih true (h.1 e),fun e => ih false (h.2 e)⟩

def Settles (a : Plan X) (x : X) := ∃ b, ∀ d, Grows b d → a.run d = x

theorem Settles.unique {x y : X} (h : a.Settles x) (k : a.Settles y) : x = y := by
  obtain ⟨b,u⟩ := h
  obtain ⟨d,v⟩ := k
  obtain ⟨l,r⟩ := Grows.both b d
  exact (u _ l).symm.trans (v _ r)

end Plan

end SetProof.Completion.Revision

end ReasonProblem.Diagrams.Reflection
