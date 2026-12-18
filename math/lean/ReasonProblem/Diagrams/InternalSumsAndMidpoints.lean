import ReasonProblem.Diagrams.InternalPositionsAndSums

/-! The common denominators give associative addition. The four-term exchange is the
identity used in regrouping two Collections. -/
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

theorem regroup (a b c : Fraction) : Equal (a+b+c) (a+(b+c)) := by
  apply renamed _ (group _ _ _)
  have u := (rightDist (a.num * b.den) (b.num * a.den) c.den).plus
    (Size.Same.refl (c.num * (a.den * b.den)))
  have v := (group a.num b.den c.den).plus ((reverse b.num a.den c.den).plus
    (((Size.Same.refl c.num).times (flip a.den b.den)).trans (group _ _ _).symm))
  exact u.trans ((assoc _ _ _).trans (v.trans
    ((Size.Same.refl _).plus (rightDist _ _ _).symm)))

theorem rotateSum (a b c : Fraction) : Equal (a+(b+c)) (b+(a+c)) :=
  (regroup _ _ _).symm.trans (((commute a b).plus (.refl c)).trans (regroup _ _ _))

theorem four (a b c d : Fraction) : Equal ((a+b)+(c+d)) ((a+c)+(b+d)) :=
  (regroup _ _ _).trans (((Equal.refl a).plus (rotateSum b c d)).trans (regroup _ _ _).symm)

theorem rightZero (a : Fraction) : Equal (a+origin) a :=
  renamed (((timesOne _).plus (zeroTimes _)).trans (plusZero _)) (timesOne _)

theorem leftZero (a : Fraction) : Equal (origin+a) a :=
  (commute _ _).trans (rightZero _)

theorem wholeLe (x y : Size) : whole x ≤ whole y ↔ x ≤ y :=
  (timesOne _).move (timesOne _)

theorem wholeLt (x y : Size) : whole x < whole y ↔ x < y :=
  (timesOne _).moveLt (timesOne _)

theorem bottom (a : Fraction) : origin ≤ a :=
  Size.Le.chain (zeroTimes _).le (Size.first _)

theorem above : origin < a ↔ Size.zero < a.num :=
  ⟨fun t => Size.Le.thenLt (zeroTimes a.den).symm.le
    (Size.Lt.thenLe t (timesOne a.num).le),
   fun t => Size.castLt (zeroTimes _) (timesOne _).symm t⟩

theorem longer (a b : Fraction) : a ≤ a + b :=
  chain (rightZero _).2 (plusLe (self _) (bottom _))

theorem farther (h : origin < b) (a : Fraction) : a < a + b :=
  lastStrict (rightZero _).2 (plusStrict (self _) h)

end Fraction
end

/-! An exact midpoint is obtained by doubling the denominator of the sum. Adding it
to itself gives the sum back. -/
section
open Size
namespace Fraction
variable [Cases] {a b c d x y z : Fraction}

def half (a : Fraction) : Fraction :=
  ⟨a.num,a.den+a.den,Size.Lt.thenLe a.pos (increase _ _)⟩
def mid (a b : Fraction) := half (a+b)

theorem twice (a : Fraction) : Equal (a.half + a.half) a := by
  apply cross
  let d := a.den + a.den
  exact (rightDist _ _ _).trans ((distribute (a.num * d) a.den a.den).symm.trans
    (group a.num d d))

theorem doubled (a b : Fraction) : Equal (mid a b + mid a b) (a+b) := twice _

theorem twiceLe : a+a ≤ b+b ↔ a ≤ b :=
  ⟨fun h => (order b a).resolve_left fun k => conflict (plusLt k (weak k)) h,
   fun h => plusLe h h⟩

theorem twiceLt : a+a < b+b ↔ a < b :=
  ⟨fun h => strict fun k => conflict h (plusLe k k),fun h => plusLt h (weak h)⟩

theorem doubleEqual (k : Equal (a+a) (b+b)) : Equal a b :=
  ⟨twiceLe.mp k.1,twiceLe.mp k.2⟩

theorem middle (h : a < b) : a < mid a b ∧ mid a b < b :=
  ⟨twiceLt.mp (firstStrict (plusStrict (self _) h) (doubled _ _).2),
    twiceLt.mp (lastStrict (doubled _ _).1 (plusLt h (self _)))⟩

theorem balanced (a b : Fraction) : Equal (mid a b) (mid b a) :=
  doubleEqual ((doubled _ _).trans ((commute _ _).trans (doubled _ _).symm))

theorem unchanged (a : Fraction) : Equal (mid a a) a := doubleEqual (doubled _ _)

theorem Equal.midpoint (k : Equal a b) (h : Equal c d) : Equal (mid a c) (mid b d) :=
  doubleEqual ((doubled _ _).trans ((k.plus h).trans (doubled _ _).symm))

theorem grouping (a b c d : Fraction) :
    Equal (mid (mid a b) (mid c d)) (mid (mid a c) (mid b d)) := by
  apply doubleEqual
  apply Equal.trans (doubled _ _)
  apply Equal.trans _ (doubled _ _).symm
  apply doubleEqual
  have t (i j k l : Fraction) := (four (mid i j) (mid k l) _ _).trans
    ((doubled i j).plus (doubled k l))
  exact (t a b c d).trans ((four a b c d).trans (t a c b d).symm)

end Fraction
end

end Henkin.Drawing

end ReasonProblem.Diagrams.Reflection
