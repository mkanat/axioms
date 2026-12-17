import ReasonProblem.Diagrams.OnlyTheEmptySet

/-! Every proof of the first singleton from the available premises cites
Pairing, Power Set, or Infinity. Empty Set and Extensionality suffice as
background for the converse. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace SetProof.Check
open Sign Henkin

open FiniteProof SetLanguage
variable {F : Statement → Prop} {h : Statement}

def grows (F : Statement → Prop) := F SetLanguage.pairing ∨ F powerSet ∨ F SetLanguage.infinity

theorem testTiny (g : F h) (a : assumptions h) : grows F ∨ tiny.Tests h := by
  rcases a with a|a
  · cases a with
    | tested k =>
      cases k with
      | ext => exact .inr (fun _ _ _ => trivial)
      | empty => exact .inr ⟨(),fun _ t => t⟩
      | pair => exact .inl (.inl g)
      | union => exact .inr (fun _ => ⟨(),fun _ => ⟨fun t => False.elim t,fun ⟨_,t,_⟩ => t⟩⟩)
      | power => exact .inl (.inr (.inl g))
      | infinity => exact .inl (.inr (.inr g))
      | separate k => exact .inr (tinySep k Empty.elim)
    | foundation => exact .inr (fun _ ⟨_,t⟩ => False.elim t)
    | choice => exact .inr (fun _ _ => ⟨(),(fun _ t => False.elim t),fun _ t => False.elim t⟩)
    | replace k => exact .inr (tinyRep k Empty.elim)
  exact .inr (tinyMiddle a Empty.elim)

theorem examine {B : Candidate} {G : Prop}
    (s : ∀ {q}, F q → G ∨ B.Tests q) (k : Part F h) : G ∨ B.Tests h := by
  induction k with
  | one a => exact s a
  | together _ _ l r =>
    rcases l with g|a
    · exact .inl g
    rcases r with g|b
    · exact .inl g
    exact .inr ⟨a,b⟩

theorem needs {B : Candidate} {G : Prop} {p : Statement}
    (e : Deduction.Equality B) (n : ¬B.Tests p)
    (s : ∀ {q}, F q → G ∨ B.Tests q) (k : proofFrom F p) : G := by
  obtain ⟨h,l,⟨d⟩⟩ := k
  exact (examine s l).elim id (fun a => (n (d.sound B Empty.elim e a)).elim)

theorem oneOfThree (a : ∀ {q}, F q → assumptions q) (k : proofFrom F firstTwo) : grows F :=
  needs tinyEq noSingleton (fun g => testTiny g (a g)) k

def emptyPair : Deduction (.and emptySet SetLanguage.pairing) firstTwo := by
  apply Deduction.useOne (.left .given)
  apply Deduction.exhibit none
  apply Deduction.both (.right .given)
  exact .specialize none (.pass (.right (.left .given)) (.more allSingles))

def emptyPower : Deduction (.and emptySet (.and SetLanguage.extensionality powerSet)) firstTwo := by
  apply Deduction.useOne (.left .given)
  apply Deduction.exhibit none
  apply Deduction.both (.right .given)
  have d := Deduction.more fromPower
  exact .applyTo (.specialize none (.pass (.right (.left .given)) d)) (.right .given)

theorem exactlyThree (a : ∀ {q}, F q → assumptions q) (z : F emptySet) (e : F SetLanguage.extensionality) :
    proofFrom F firstTwo ↔ grows F := by
  refine ⟨oneOfThree a,?_⟩
  rintro (p|w|i)
  · exact ⟨_,.together (.one z) (.one p),⟨emptyPair⟩⟩
  · exact ⟨_,.together (.one z) (.together (.one e) (.one w)),⟨emptyPower⟩⟩
  exact ⟨_,.one i,⟨fromInfinity⟩⟩

end SetProof.Check

end ReasonProblem.Diagrams.Reflection
