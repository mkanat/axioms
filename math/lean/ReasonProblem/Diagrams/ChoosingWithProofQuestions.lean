import ReasonProblem.Diagrams.AFiniteSupplyOfRevisions

/-! Compile one extension of a finite condition. On a genuine
formula ask for the proof of the rejection of the positive extension,
and remember which side was taken. Invalid addresses have no effect. -/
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

abbrev work := Specific.ask .bot

def decideAt (c p : Line) : Plan (Line × Bool) :=
  .ask (rejection (.and c p)) fun b =>
    if b then .leaf (denied c p,false) else .leaf (yes c p,true)

def process (s : Sign) (c : Line) : Plan (Line × Bool) :=
  match Patterns.isEqual (code (uncode id s) id) s with
  | .isTrue _ => decideAt c (uncode id s)
  | .isFalse _ => .leaf (c,false)

def chooses (p : Line) (b : Bool) := if b then p else no p

def Extend (s : Sign) (c : Line) (v : Line × Bool) :=
  work.Process s c v.1 ∧ ∀ p, Task.Code s p → Nonempty (Deduction v.1 (chooses p v.2))

theorem atCode {s : Sign} {p : Line} (c : Line) (e : Task.Code s p) :
    (decideAt c p).Valid (Extend s c) := by
  constructor
  · intro t
    refine ⟨.inr ⟨p,e,.inr ⟨(refuses _).mpr t,rfl⟩⟩,fun q v => ?_⟩
    cases Task.same e v
    obtain ⟨d⟩ := Task.negative c p
    exact ⟨d.right⟩
  intro t
  refine ⟨.inr ⟨p,e,.inl ⟨fun k => t ((refuses _).mp k),rfl⟩⟩,fun q v => ?_⟩
  cases Task.same e v
  obtain ⟨d⟩ := Task.positive c p
  exact ⟨d.right⟩

theorem processed (s : Sign) (c : Line) : (process s c).Valid (Extend s c) := by
  unfold process
  cases Patterns.isEqual (code (uncode id s) id) s with
  | isTrue h => exact atCode c h
  | isFalse h =>
    have k : ¬∃ p, Task.Code s p := by
      rintro ⟨p,t⟩
      unfold Task.Code at t
      rw [← t,recovers _ id id (fun _ => rfl)] at h
      exact h rfl
    exact ⟨.inl ⟨k,rfl⟩,fun p u => (k ⟨p,u⟩).elim⟩

end SetProof.Completion.Revision

end ReasonProblem.Diagrams.Reflection
