import ReasonProblem.Diagrams.MembershipByFormation

/-! A direct proof tree for the language of membership and equality. There are
only logical rules and equality substitution. No rule asserts a set axiom or
turns truth in Lean into a proof. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace SetProof
open Coding FiniteProof Target

variable {V : Type}

def older (p : Formula V) := rename p some
def supply (p : Formula (Option V)) (x : V) := rename p (place id x)

inductive Deduction : {V : Type} → Formula V → Formula V → Type 1 where
  | given : Deduction p p
  | pass : Deduction h p → Deduction p q → Deduction h q
  | absurd : Deduction h .bot → Deduction h p
  | both : Deduction h p → Deduction h q → Deduction h (.and p q)
  | left : Deduction h (.and p q) → Deduction h p
  | right : Deduction h (.and p q) → Deduction h q
  | introL : Deduction h p → Deduction h (.or p q)
  | introR : Deduction h q → Deduction h (.or p q)
  | casesOf : Deduction h (.or p q) → Deduction (.and h p) t →
      Deduction (.and h q) t → Deduction h t
  | assumeThat : Deduction (.and h p) q → Deduction h (.imp p q)
  | applyTo : Deduction h (.imp p q) → Deduction h p → Deduction h q
  | more : Deduction h p → Deduction (older h) (older p)
  | general : Deduction (older h) p → Deduction h (.all p)
  | specialize (x : X) {p : Formula (Option X)} : Deduction h (.all p) → Deduction h (supply p x)
  | exhibit (x : X) {p : Formula (Option X)} : Deduction h (supply p x) → Deduction h (.ex p)
  | useOne : Deduction h (.ex p) → Deduction (.and (older h) p) (older q) → Deduction h q
  | same : Deduction h (.equal x x)
  | symm : Deduction h (.equal x y) → Deduction h (.equal y x)
  | trans : Deduction h (.equal x y) → Deduction h (.equal y z) → Deduction h (.equal x z)
  | changeLeft : Deduction h (.equal x y) → Deduction h (.member x z) → Deduction h (.member y z)
  | changeRight : Deduction h (.equal x y) → Deduction h (.member z x) → Deduction h (.member z y)

namespace Deduction
variable {p q h : Formula V}

def extra (d : Deduction h p) (q : Formula V) : Deduction (.and h q) p :=
  .pass (.left .given) d

def via (d : Deduction h p) (k : Deduction h (.imp p q)) : Deduction h q := k.applyTo d

variable (B : Henkin.Candidate)
  (a : V → B.D)

theorem olderAt (p : Formula V) (x : B.D) :
    Holds B.eq B.mem (older p) (place a x) ↔ Holds B.eq B.mem p a :=
  renamed _ _ p _ _ _ (fun _ => rfl)

theorem supplyAt (p : Formula (Option V)) (x : V) :
    Holds B.eq B.mem (supply p x) a ↔ Holds B.eq B.mem p (place a (a x)) :=
  renamed _ _ p _ _ _ (by rintro (_|i) <;> rfl)

structure Equality (B : Henkin.Candidate) : Prop where
  refl : ∀ x, B.eq x x
  symm : ∀ {x y}, B.eq x y → B.eq y x
  trans : ∀ {x y z}, B.eq x y → B.eq y z → B.eq x z
  subst : B.Substitution

theorem sound (e : Equality B) (d : Deduction h p) :
    Holds B.eq B.mem h a → Holds B.eq B.mem p a := by
  induction d with
  | given => exact id
  | pass _ _ f g => exact fun h => g _ (f _ h)
  | absurd _ k => exact fun h => (k _ h).elim
  | both _ _ l r => exact fun h => ⟨l _ h,r _ h⟩
  | left _ k => exact fun h => (k _ h).1
  | right _ k => exact fun h => (k _ h).2
  | introL _ k => exact fun h => .inl (k _ h)
  | introR _ k => exact fun h => .inr (k _ h)
  | casesOf _ _ _ k l r =>
    intro h
    rcases k _ h with t|t
    · exact l _ ⟨h,t⟩
    exact r _ ⟨h,t⟩
  | assumeThat _ k => exact fun h v => k _ ⟨h,v⟩
  | applyTo _ _ k t => exact fun h => k _ h (t _ h)
  | more _ k =>
    let b := fun i => a (some i)
    have m : ∀ u, Holds B.eq B.mem (older u) a ↔ Holds B.eq B.mem u b :=
      fun u => renamed _ _ u _ _ _ (fun _ => rfl)
    exact fun h => (m _).mpr (k _ ((m _).mp h))
  | general _ k => exact fun h x => k _ ((olderAt B a _ x).mpr h)
  | specialize i _ k => exact fun h => (supplyAt B a _ i).mpr (k _ h (a i))
  | exhibit i _ k => exact fun h => ⟨a i,(supplyAt B a _ i).mp (k _ h)⟩
  | useOne _ _ m k =>
    intro h
    obtain ⟨x,t⟩ := m _ h
    exact (olderAt B a _ x).mp (k _ ⟨(olderAt B a _ x).mpr h,t⟩)
  | same => exact fun _ => e.refl _
  | symm _ k => exact fun h => e.symm (k _ h)
  | trans _ _ l r => exact fun h => e.trans (l _ h) (r _ h)
  | changeLeft _ _ k l => exact fun h => (e.subst _ _ (k _ h) _).1.mp (l _ h)
  | changeRight _ _ k l => exact fun h => (e.subst _ _ (k _ h) _).2.mp (l _ h)

end Deduction

end SetProof

end ReasonProblem.Diagrams.Reflection
