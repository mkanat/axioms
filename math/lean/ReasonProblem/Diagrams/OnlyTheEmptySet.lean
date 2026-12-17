import ReasonProblem.Diagrams.CheckingBothSides

/-! All closed instances of the two schemes and classical logic hold in the
one-object interpretation. This proof uses no general excluded middle. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace SetProof.Check
open Sign Henkin

open FiniteProof
variable {V : Type} {p : Formula V}

def tiny : Candidate := ⟨Unit, fun _ _ => True, fun _ _ => False⟩

theorem tinyEq : Deduction.Equality tiny :=
  ⟨fun _ => trivial, fun _ => trivial, fun _ _ => trivial, fun _ _ _ _ => ⟨Iff.rfl,Iff.rfl⟩⟩

theorem decideTiny (p : Formula V) (a : V → tiny.D) :
    Holds tiny.eq tiny.mem p a ∨ ¬Holds tiny.eq tiny.mem p a := by
  induction p with
  | equal => exact .inl trivial
  | member => exact .inr id
  | bot => exact .inr id
  | and _ _ l r =>
    rcases l a with t|t
    · rcases r a with u|u
      · exact .inl ⟨t,u⟩
      exact .inr (fun g => u g.2)
    exact .inr (fun g => t g.1)
  | or _ _ l r =>
    rcases l a with t|t
    · exact .inl (.inl t)
    rcases r a with u|u
    · exact .inl (.inr u)
    exact .inr (fun g => Or.elim g t u)
  | imp _ _ l r =>
    rcases l a with t|t
    · rcases r a with u|u
      · exact .inl (fun _ => u)
      exact .inr (fun g => u (g t))
    exact .inl (fun g => (t g).elim)
  | all _ k =>
    rcases k (place a ()) with t|t
    · apply Or.inl
      intro x
      cases x
      exact t
    exact .inr (fun h => t (h ()))
  | ex _ k =>
    rcases k (place a ()) with t|t
    · exact .inl ⟨(),t⟩
    apply Or.inr
    rintro ⟨⟨⟩,g⟩
    exact t g

theorem tinyMiddle (k : Closure (@Middle) p) (a : V → tiny.D) : Holds tiny.eq tiny.mem p a := by
  induction k with
  | start h =>
    obtain ⟨q,rfl⟩ := h
    exact decideTiny q a
  | bind _ f => exact fun x => f (place a x)

theorem tinySep (k : Closure (@Sep) p) (a : V → tiny.D) : Holds tiny.eq tiny.mem p a := by
  induction k with
  | start h =>
    obtain ⟨q,rfl⟩ := h
    exact fun _ => ⟨(),fun _ => ⟨fun e => False.elim e, fun u => u.1⟩⟩
  | bind _ f => exact fun x => f (place a x)

theorem tinyRep (k : Closure (@Rep) p) (a : V → tiny.D) : Holds tiny.eq tiny.mem p a := by
  induction k with
  | start h =>
    obtain ⟨q,rfl⟩ := h
    exact fun _ _ => ⟨(),fun _ => ⟨fun e => False.elim e,fun ⟨_,u,_⟩ => u⟩⟩
  | bind _ f => exact fun x => f (place a x)

theorem noSingleton : ¬tiny.Tests firstTwo := fun ⟨e,_,_,g⟩ => (g e).2 trivial

end SetProof.Check

end ReasonProblem.Diagrams.Reflection
