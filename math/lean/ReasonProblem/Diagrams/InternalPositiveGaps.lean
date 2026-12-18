import ReasonProblem.Diagrams.InternalSumsAndMidpoints

/-! Supply a positive difference for every strict comparison. Arbitrarily small
internal gaps are included. -/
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

theorem expand (p : Fraction) {m : Size} (e : Size.zero < m) :
    Equal p ⟨p.num*m,p.den*m,positive p.pos e⟩ :=
  cross ((group _ _ _).symm.trans (reverse _ _ _))

theorem common {i j k : Size} (q : Size.zero < k) :
    Equal (Fraction.mk i k q + Fraction.mk j k q) ⟨i+j,k,q⟩ :=
  cross ((((rightDist i j k).symm).times (Size.Same.refl _)).trans (group _ _ _))

theorem gap (h : a < b) : ∃ e, origin < e ∧ Equal (a+e) b := by
  obtain ⟨n,t⟩ := h
  let q := positive a.pos b.pos
  let r := Fraction.mk n.next (a.den*b.den) q
  have e : Size.Same (a.num * b.den + n.next) (b.num * a.den) :=
    (plusNext _ _).trans ((nextPlus _ _).symm.trans t)
  have k : Equal (Fraction.mk (a.num * b.den) _ q + r)
      (Fraction.mk (b.num * a.den) (b.den * a.den) (positive b.pos a.pos)) :=
    (common _).trans (renamed e (flip _ _))
  exact ⟨r,above.mpr (afterZero n),((expand a b.pos).plus (.refl r)).trans
    (k.trans (expand b a.pos).symm)⟩

theorem margin (h : a < b) : ∃ e, origin < e ∧ a + e < b := by
  obtain ⟨e,p,k⟩ := gap (middle h).1
  exact ⟨e,p,lastStrict k.1 (middle h).2⟩

theorem joint {e f : Fraction} (p : origin < e) (q : origin < f) :
    ∃ d, origin < d ∧ d ≤ e ∧ d ≤ f := by
  rcases order e f with l|l
  · exact ⟨e,p,self _,weak l⟩
  exact ⟨f,q,l,self _⟩

end Fraction
end

/-! For any positive increment some internal number of increments exceeds a given
position. This supplies the stopping argument for repeated midpoint formation. -/
section
open Size
namespace Fraction
variable [Cases] {a b c d x y z : Fraction}

def copies (a : Fraction) (k : Size) : Fraction := ⟨a.num*k,a.den,a.pos⟩

theorem noCopies (a : Fraction) : Equal (a.copies Size.zero) origin :=
  cross (((timesZero _).times (Size.Same.refl _)).trans
    ((zeroTimes _).trans (zeroTimes _).symm))

theorem moreCopies (a : Fraction) (k : Size) :
    Equal (a.copies k.next) (a.copies k + a) :=
  (renamed (a := a.copies k.next) (b := ⟨a.num*k+a.num,a.den,a.pos⟩)
    ((timesNext _ _).trans (Size.swap _ _)) (.refl _)).trans (common _).symm

theorem beyond (h : origin < a) (b : Fraction) : ∃ n, b < a.copies n := by
  let n := (b.num * a.den).next
  have k : b.num * a.den < n := Size.refl _
  exact ⟨n,Size.Lt.thenLe k (Size.Le.chain (repeatLeft _ (above.mp h))
    (repeatRight _ b.pos))⟩

def Near (e p q : Fraction) := p < q+e ∧ q < p+e

theorem Near.smaller (t : Near a x y) (k : a ≤ b) : Near b x y :=
  ⟨firstStrict t.1 (plusLe (self _) k),firstStrict t.2 (plusLe (self _) k)⟩

theorem halfPositive (h : origin < a) : origin < half a := above.mpr ((above (a := a)).mp h)

theorem rising (h : a+d ≤ b) : a + d.half ≤ mid a b :=
  twiceLe.mp (chain (four _ _ _ _).1
    (chain (plusLe (self _) (twice _).1)
      (chain (regroup _ _ _).1 (chain (plusLe (self _) h) (doubled _ _).2))))

theorem falling (h : b+d ≤ a) : mid a b + d.half ≤ a :=
  twiceLe.mp (chain (four _ _ _ _).1
    (chain (plusLe (doubled _ _).1 (twice _).1)
      (chain (regroup _ _ _).1 (plusLe (self _) h))))

end Fraction
end

end Henkin.Drawing

end ReasonProblem.Diagrams.Reflection
