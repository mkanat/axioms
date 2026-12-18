import ReasonProblem.Diagrams.TheOrderOfInternalNumbers

/-! An increase in one summand survives any common addition. Multiplication
preserves a strict increase provided the common factor is positive. -/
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
namespace Size
variable [Cases] {a b c d x y z : Size}

theorem Le.add (h : a ≤ b) (k : c ≤ d) : a + c ≤ b + d :=
  let ⟨u,i⟩ := h
  let ⟨v,j⟩ := k
  ⟨u+v,(samePlus _ _ _ _).trans (i.plus j)⟩

theorem Lt.add (h : a < b) (k : c ≤ d) : a + c < b + d :=
  Le.chain (nextPlus _ _).symm.le (Le.add h k)

theorem Le.addStrict (h : a ≤ b) (k : c < d) : a + c < b + d :=
  Le.chain (plusNext _ _).symm.le (Le.add h k)

theorem timesOne (a : Size) : Same (a * one) a :=
  (timesNext _ _).trans (((Same.refl _).plus (timesZero _)).trans (plusZero _))

theorem oneTimes (a : Size) : Same (one * a) a := (flip _ _).trans (timesOne _)

theorem Le.mul (h : a ≤ b) (c : Size) : c * a ≤ c * b :=
  let ⟨v,g⟩ := h
  ⟨c*v,(distribute _ _ _).symm.trans ((Same.refl c).times g)⟩

theorem Le.right (h : a ≤ b) (c : Size) : a * c ≤ b * c :=
  Le.chain (flip _ _).le (Le.chain (Le.mul h _) (flip _ _).le)

theorem Lt.mul (h : a < b) (k : zero < c) : c * a < c * b := by
  have t : c * a < c + c * a :=
    Le.thenLt (zeroPlus _).symm.le (Lt.add k (refl _))
  exact Lt.thenLe t (Le.chain (timesNext c a).symm.le (Le.mul h _))

theorem Lt.right (h : a < b) (k : zero < c) : a * c < b * c :=
  Le.thenLt (flip _ _).le (Lt.thenLe (Lt.mul h k) (flip _ _).le)

theorem shrink (p : zero < c) (h : a * c ≤ b * c) : a ≤ b :=
  (order b a).resolve_left fun t => Lt.notLe (Lt.right t p) h

theorem shrinkStrict (h : a * c < b * c) : a < b :=
  (order a b).resolve_right fun t => Lt.notLe h (Le.right t _)

theorem positive (p : zero < a) (q : zero < b) : zero < a * b :=
  Le.thenLt (timesZero _).symm.le (Lt.mul q p)

theorem afterZero (a : Size) : zero < a.next := Le.next (first _)

theorem positivePart (a : Size) (p : zero < a) : ∃ b : Size, Same a b.next :=
  (split a).resolve_left fun e => Lt.notLe p e.le

theorem exchange (a b c d : Size) : Same (a * b * (c * d)) (a * c * (b * d)) :=
  let t := (group b c d).symm.trans (((flip b c).times (.refl d)).trans (group c b d))
  (group _ _ _).trans (((Same.refl a).times t).trans (group _ _ _).symm)

end Size
end

/-! Identities used for clearing a positive denominator. All equalities here are
agreement of names. -/
section
namespace Size
variable [Cases] {a b c d x y z : Size}

theorem reverse (a b c : Size) : Same (a * b * c) (a * c * b) :=
  (group _ _ _).trans (((Same.refl _).times (flip _ _)).trans (group _ _ _).symm)

theorem rotateTimes (a b c : Size) : Same (a * (b * c)) (b * (a * c)) :=
  (group _ _ _).symm.trans (((flip _ _).times (.refl _)).trans (group _ _ _))

theorem rightDist (a b c : Size) : Same ((a + b) * c) (a * c + b * c) :=
  (flip _ _).trans ((distribute _ _ _).trans ((flip _ _).plus (flip _ _)))

theorem sameDen (n m d : Size) (q : zero < d) : n * d ≤ m * d ↔ n ≤ m :=
  ⟨shrink q,fun h => Le.right h d⟩

theorem cast (i : Same a b) (k : Same c d) (h : b ≤ c) : a ≤ d :=
  Le.chain i.le (Le.chain h k.le)

theorem castLt (i : Same a b) (k : Same c d) (h : b < c) : a < d :=
  Le.thenLt i.le (Lt.thenLe h k.le)

theorem Same.move (i : Same a b) (k : Same c d) : (a ≤ c ↔ b ≤ d) :=
  ⟨cast i.symm k,cast i k.symm⟩

theorem Same.moveLt (i : Same a b) (k : Same c d) : (a < c ↔ b < d) :=
  ⟨castLt i.symm k,castLt i k.symm⟩

theorem repeatRight (n : Size) (h : zero < a) : n ≤ n * a :=
  Le.chain (timesOne _).symm.le (Le.mul h _)

theorem repeatLeft (n : Size) (h : zero < a) : n ≤ a * n :=
  Le.chain (repeatRight n h) (flip _ _).le

theorem interchange (a b c d : Size) : Same (a * b * (c * d)) (a * d * (b * c)) :=
  ((Same.refl _).times (flip _ _)).trans (exchange _ _ _ _)

end Size
end

end Henkin.Drawing

end ReasonProblem.Diagrams.Reflection
