import ReasonProblem.Diagrams.WitnessLetter

/-! A condition is frequent if it can coexist with each finite conjunction of
the set axioms in some universe with a presentation in the same term model.
This allows different universes, presentations and assignments for different
lists. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Approximation
open Henkin SetProof Target Coding Sign

def Sample (p : Formula Empty) (c : Line) :=
  ∃ (U : Universe) (_ : Presentation U) (ρ : Sign → Obj U),
    TrueIn U p ∧ Holds Equal Mem c ρ

def Often (c : Line) := ∀ p, Part Tested p → Sample p c
def Follows (c p : Line) :=
  ∀ ⦃U : Universe⦄ ⦃ρ : Sign → Obj U⦄, Holds Equal Mem c ρ → Holds Equal Mem p ρ

def no (p : Line) := Formula.imp p .bot
def start : Line := .imp .bot .bot

variable {p q c d : Line}

theorem Follows.self (p : Line) : Follows p p := fun _ _ h => h

theorem Follows.pass (h : Follows c p) (k : Follows p q) : Follows c q :=
  fun _ _ t => k (h t)

theorem Follows.pair (h : Follows c p) (k : Follows c q) : Follows c (.and p q) :=
  fun _ _ t => ⟨h t,k t⟩

theorem Follows.left (h : Follows c (.and p q)) : Follows c p :=
  fun _ _ t => (h t).1

theorem Follows.right (h : Follows c (.and p q)) : Follows c q :=
  fun _ _ t => (h t).2

theorem Often.pass (h : Often c) (k : Follows c p) : Often p := by
  intro a f
  obtain ⟨U,P,ρ,t,m⟩ := h a f
  exact ⟨U,P,ρ,t,k m⟩

theorem Often.negative (em : Space.ClassicalCases) (h : Often c)
    (k : ¬Often (.and c p)) : Often (.and c (no p)) := by
  intro a f
  apply (em _).resolve_right
  intro r
  apply k
  intro b g
  obtain ⟨U,P,ρ,⟨u,v⟩,t⟩ := h _ (.together f g)
  exact ⟨U,P,ρ,v,t,(em _).resolve_right fun n => r ⟨U,P,ρ,u,t,n⟩⟩

theorem Often.witness {p : Body} (h : Often c) (k : Follows c (.ex p)) :
    Often (.and c (plug p (fresh c p))) := by
  intro a f
  obtain ⟨U,P,ρ,t,g⟩ := h a f
  obtain ⟨x,e⟩ := k g
  exact ⟨U,P,_,t,(oldCondition c p ρ x).mpr g,(newInstance c p ρ x).mpr e⟩

theorem Often.counter (em : Space.ClassicalCases) {p : Body} (h : Often c)
    (k : Follows c (no (.all p))) : Often (.and c (no (plug p (fresh c p)))) := by
  intro a f
  obtain ⟨U,P,ρ,t,g⟩ := h a f
  have d : ∃ x, ¬Holds Equal Mem p (place ρ x) :=
    (em _).resolve_right fun n => k g (fun x => (em _).resolve_right fun e => n ⟨x,e⟩)
  obtain ⟨x,e⟩ := d
  exact ⟨U,P,_,t,(oldCondition c p ρ x).mpr g,fun y => e ((newInstance c p ρ x).mp y)⟩

end Approximation

end ReasonProblem.Diagrams.Reflection
