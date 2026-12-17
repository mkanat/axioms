import ReasonProblem.Diagrams.TermModel

/-! Equality in the term model comes from the equality rules of the calculus.
It is compatible with bracketing and with all predicate applications. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Henkin
open Sign

open FiniteProof
variable {x y z u v : Word} {i : Sign}

theorem EqualSubstitution (p : Sentence (Option Sign) Sign) (x y : Word) :
    Accept (.imp (.eq x y) (.imp (putN p x) (putN p y))) := by
  apply Accept.theoremOf
  intro n v
  have t (u : Word) :=
    substituteFormula (supplyN n u) (v := v) (w := v) (f := id) (z := Raw.keep)
      (fun _ => Raw.Check.sameP _) p
  exact ProofOf.rewriteEq (t _) (t _)

namespace Eqv

theorem self (x : Word) : Eqv x x := Accept.theoremOf (fun _ _ => ProofOf.equalities.1 _)

theorem rewrite (h : Eqv x y) (p : Sentence (Option Sign) Sign) (g : Accept (putN p x)) :
    Accept (putN p y) :=
  ((EqualSubstitution p x y).mp h).mp g

theorem symm (h : Eqv x y) : Eqv y x := by
  have t := EqualSubstitution (.eq head (up x)) x y
  change Accept (.imp (.eq x y) (.imp (.eq x (replace (plug x) (up x)))
    (.eq y (replace (plug y) (up x))))) at t
  rw [up_put,up_put] at t
  exact (t.mp h).mp (self _)

theorem trans (h : Eqv x y) (k : Eqv y z) : Eqv x z := by
  have t := EqualSubstitution (.eq (up x) head) y z
  change Accept (.imp (.eq y z) (.imp (.eq (replace (plug y) (up x)) y)
    (.eq (replace (plug z) (up x)) z))) at t
  rw [up_put,up_put] at t
  exact (t.mp k).mp h

theorem respects (h : Eqv x y) (i : Sign) : Has i x ↔ Has i y :=
  ⟨h.rewrite (.bit i head),h.symm.rewrite (.bit i head)⟩

theorem pairLeft (h : Eqv x y) (u : Word) : Eqv (.pair x u) (.pair y u) := by
  have t := EqualSubstitution (.eq (up (.pair x u)) (.pair head (up u))) x y
  change Accept (.imp (.eq x y)
    (.imp (.eq (replace (plug x) (up (.pair x u))) (.pair x (replace (plug x) (up u))))
      (.eq (replace (plug y) (up (.pair x u))) (.pair y (replace (plug y) (up u)))))) at t
  rw [up_put,up_put,up_put,up_put] at t
  exact (t.mp h).mp (self _)

theorem pairRight (h : Eqv x y) (u : Word) : Eqv (.pair u x) (.pair u y) := by
  have t := EqualSubstitution (.eq (up (.pair u x)) (.pair (up u) head)) x y
  change Accept (.imp (.eq x y)
    (.imp (.eq (replace (plug x) (up (.pair u x))) (.pair (replace (plug x) (up u)) x))
      (.eq (replace (plug y) (up (.pair u x))) (.pair (replace (plug y) (up u)) y)))) at t
  rw [up_put,up_put,up_put,up_put] at t
  exact (t.mp h).mp (self _)

theorem pair (h : Eqv x y) (k : Eqv u v) : Eqv (.pair x u) (.pair y v) :=
  (h.pairLeft u).trans (k.pairRight y)

theorem parts (h : Eqv (.pair x y) (.pair u v)) : Eqv x u ∧ Eqv y v :=
  Accept.conjunction.mp ((Accept.theoremOf (p := .imp (.eq (.pair x y) (.pair u v))
    (.and (.eq x u) (.eq y v))) (fun _ _ => ProofOf.equalities.2.2.2.2 _ _ _ _)).mp h)

theorem separate (x y : Word) : ¬Eqv (.pair x y) (.lit tip) :=
  fun h => Accept.contra h (Accept.theoremOf (fun _ _ => ProofOf.equalities.2.2.2.1 _ _))

theorem literal (x y : Sign) : Eqv (.lit (fork x y)) (.pair (.lit x) (.lit y)) :=
  Accept.theoremOf (fun _ _ => ProofOf.equalities.2.2.1 x y)

theorem expanded (s : Sign) : Eqv (.lit s) (alphabet.read s) := by
  induction s with
  | tip => exact self _
  | fork x y l r => exact (literal x y).trans (l.pair r)

end Eqv

end Henkin

end ReasonProblem.Diagrams.Reflection
