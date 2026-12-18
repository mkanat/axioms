import ReasonProblem.Diagrams.ApproachInBothDirections

/-! The position of the subject relative to the sum test determines each weak
direction. Equal alternatives impose no further condition. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Henkin.Drawing
open Sign
set_option linter.concreteInstances false

section
open Size
namespace Fraction
variable [Cases] {a b c d x y z : Fraction}

variable {p q : Fraction}

def Pref (p x y : Fraction) :=
  (x < y → p+p ≤ x+y) ∧ (y < x → x+y ≤ p+p)

def Wins (p x y : Fraction) :=
  (x < y ∧ p+p < x+y) ∨ (y < x ∧ x+y < p+p)

theorem Wins.pref (h : Wins p x y) : Pref p x y := by
  rcases h with ⟨l,t⟩|⟨l,t⟩
  · exact ⟨fun _ => weak t,fun e => (conflict e (weak l)).elim⟩
  exact ⟨fun e => (conflict e (weak l)).elim,fun _ => weak t⟩

theorem Wins.excludes (h : Wins p x y) (k : Pref p y x) : False := by
  rcases h with ⟨l,t⟩|⟨l,t⟩
  · exact conflict t (chain (commute _ _).1 (k.2 l))
  exact conflict t (chain (k.1 l) (commute _ _).1)

theorem wins (h : ¬Pref p y x) : Wins p x y := by
  rcases order x y with l|l
  · refine .inl ⟨l,strict ?_⟩
    exact fun v => h ⟨fun k => (conflict k (weak l)).elim,fun _ => chain (commute _ _).1 v⟩
  have k : y < x := strict fun t => h
    ⟨fun e => (conflict e t).elim,fun e => (conflict e l).elim⟩
  exact .inr ⟨k,strict fun v => h ⟨fun _ => chain v (commute _ _).1,
    fun e => (conflict e l).elim⟩⟩

theorem two (p x y : Fraction) : Pref p x y ∨ Pref p y x :=
  (Cases.em _).imp id fun h => (wins h).pref

theorem transitive (h : Pref p x y) (k : Pref p y z) : Pref p x z := by
  constructor
  · intro e
    rcases order x y with u|u
    · rcases order z y with v|v
      · exact (conflict e (removeLeft (chain (k.2 v) (chain (h.1 u) (commute _ _).1)))).elim
      exact chain (h.1 u) (plusLe (self _) v)
    exact chain (k.1 (lastStrict u e)) (plusLe u (self _))
  intro e
  rcases order y x with u|u
  · rcases order y z with v|v
    · exact (conflict e (removeLeft (chain (commute _ _).1 (chain (h.2 u) (k.1 v))))).elim
    exact chain (plusLe (self _) v) (h.2 u)
  exact chain (plusLe u (self _)) (k.2 (firstStrict e u))

end Fraction
end

/-! Regrouping four summands expresses the sum test for a joint subject. A strict
and a weak preference in the same direction give a strict preference for the joint
subject. -/
section
open Size
namespace Fraction
variable [Cases] {a b c d x y z : Fraction}

variable {p q : Fraction}

theorem moveLt (l : Equal a b) (h : a < c) (r : Equal c d) : b < d :=
  lastStrict l.2 (firstStrict h r.1)

theorem changePref (h : Pref p x y) (l : Equal p q) (m : Equal x a) (n : Equal y b) :
    Pref q a b :=
  ⟨fun k => chain (l.plus l).2 (chain (h.1 (moveLt m.symm k n.symm)) (m.plus n).1),
   fun k => chain (m.plus n).2 (chain (h.2 (moveLt n.symm k m.symm)) (l.plus l).1)⟩

theorem combinePref (l : Pref p x y) (r : Pref q x y) : Pref (mid p q) x y :=
  ⟨fun k => chain (doubled p q).1
    (twiceLe.mp (chain (four _ _ _ _).1 (plusLe (l.1 k) (r.1 k)))),
   fun k => chain (twiceLe.mp (chain (plusLe (l.2 k) (r.2 k)) (four _ _ _ _).1))
    (doubled _ _).2⟩

theorem Wins.both (h : Wins p x y) (r : Pref q x y) : Wins (mid p q) x y := by
  rcases h with ⟨l,t⟩|⟨l,t⟩
  · exact .inl ⟨l,lastStrict (doubled _ _).1
      (twiceLt.mp (lastStrict (four _ _ _ _).1 (plusLt t (r.1 l))))⟩
  exact .inr ⟨l,firstStrict (twiceLt.mp
    (firstStrict (plusLt t (r.2 l)) (four _ _ _ _).1)) (doubled _ _).2⟩

theorem center (x y : Fraction) : Pref (mid x y) x y :=
  ⟨fun _ => (doubled _ _).1,fun _ => (doubled _ _).2⟩

theorem closer (h : ¬Equal x y) : Wins x (mid x y) y := by
  rcases compare x y with l|l|l
  · exact .inl ⟨(middle l).2,plusLt (middle l).1 (weak l)⟩
  · have t := balanced x y
    exact .inr ⟨firstStrict (middle l).1 t.2,plusLt (lastStrict t.1 (middle l).2) (weak l)⟩
  exact (h l).elim

end Fraction
end

end Henkin.Drawing

end ReasonProblem.Diagrams.Reflection
