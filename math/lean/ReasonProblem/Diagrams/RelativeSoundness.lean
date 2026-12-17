import ReasonProblem.Diagrams.RelativeTruth

/-! A deduction preserves relative truth. For a covered pair of alternatives or
a covered witness, stability of the requested conclusion suffices. There is no
rule for removing double negation on arbitrary propositions. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace SetProof.Completion
open Sign Check Coding
open FiniteProof hiding no

open Henkin

variable {R : Prop} {V : Type} {h p : Formula V} {B : Candidate} {F : Statement → Prop}
  {g : Statement}

theorem sound (e : Deduction.Equality B) (d : Deduction h p) (a : V → B.D) :
    Truth R B h a → Truth R B p a := by
  induction d with
  | given => exact id
  | pass _ _ f g => exact fun h => g _ (f _ h)
  | absurd _ k => exact fun h => (stable _ _ _ _).result (k _ h)
  | both _ _ l r => exact fun h => ⟨l _ h,r _ h⟩
  | left _ k => exact fun h => (k _ h).1
  | right _ k => exact fun h => (k _ h).2
  | introL _ k => exact fun h => Cover.give (.inl (k _ h))
  | introR _ k => exact fun h => Cover.give (.inr (k _ h))
  | casesOf _ _ _ k l r =>
    intro h
    apply stable
    apply Cover.map (k _ h)
    rintro (u|u)
    · exact l _ ⟨h,u⟩
    exact r _ ⟨h,u⟩
  | assumeThat _ k => exact fun h t => k _ ⟨h,t⟩
  | applyTo _ _ l r => exact fun h => l _ h (r _ h)
  | more _ k =>
    let b := fun i => a (some i)
    have m : ∀ u, Truth R B (older u) a ↔ Truth R B u b :=
      fun u => truthRename _ u _ _ _ (fun _ => rfl)
    exact fun h => (m _).mpr (k _ ((m _).mp h))
  | general _ k => exact fun h x => k _ ((truthRename _ _ some _ _ (fun _ => rfl)).mpr h)
  | specialize i _ k =>
    exact fun h => (truthRename _ _ _ _ _ (by rintro (_|j) <;> rfl)).mpr (k _ h (a i))
  | exhibit i _ k =>
    exact fun h => Cover.give ⟨a i,(truthRename _ _ _ _ _ (by rintro (_|j) <;> rfl)).mp (k _ h)⟩
  | useOne _ _ m k =>
    intro h
    apply stable
    apply Cover.map (m _ h)
    rintro ⟨x,t⟩
    exact (truthRename _ _ some (place a x) a (fun _ => rfl)).mp
      (k _ ⟨(truthRename _ _ some (place a x) a (fun _ => rfl)).mpr h,t⟩)
  | same => exact fun _ => Cover.give (e.refl _)
  | symm _ k => exact fun h => Cover.map (k _ h) e.symm
  | trans _ _ l r =>
    exact fun h => Cover.map (Cover.pair (l _ h) (r _ h)) (fun t => e.trans t.1 t.2)
  | changeLeft _ _ l r =>
    exact fun h => Cover.map (Cover.pair (l _ h) (r _ h))
      (fun t => (e.subst _ _ t.1 _).1.mp t.2)
  | changeRight _ _ l r =>
    exact fun h => Cover.map (Cover.pair (l _ h) (r _ h))
      (fun t => (e.subst _ _ t.1 _).2.mp t.2)

theorem allPremises (h : ∀ q, F q → Reads R B q) (k : Part F g) : Reads R B g := by
  induction k with
  | one t => exact h _ t
  | together _ _ l r => exact ⟨l,r⟩

theorem preserves (e : Deduction.Equality B) (h : ∀ q, F q → Reads R B q)
    (k : proofFrom F g) : Reads R B g :=
  let ⟨_,l,⟨d⟩⟩ := k
  sound e d Empty.elim (allPremises h l)

theorem casesHold (R : Prop) (B : Candidate) {p : Formula V}
    (k : Closure (@Middle) p) (a : V → B.D) : Truth R B p a := by
  induction k with
  | start l =>
    obtain ⟨t,rfl⟩ := l
    exact Cover.alternative R (Truth R B t a)
  | bind _ f => exact fun x => f (place a x)

end SetProof.Completion

end ReasonProblem.Diagrams.Reflection
