import ReasonProblem.Diagrams.InternalProductInequalities

/-! Use positive internal denominators. Cross multiplication defines order without
external rational or real numbers. -/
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
structure Fraction [Cases] where
  num : Size
  den : Size
  pos : Size.zero < den

namespace Fraction
variable [Cases] {a b c d : Fraction}

def whole (n : Size) : Fraction := ⟨n,Size.one,afterZero _⟩
def origin := whole Size.zero

def lower (a b : Fraction) := a.num * b.den ≤ b.num * a.den
def before (a b : Fraction) := a.num * b.den < b.num * a.den
scoped instance : LE Fraction where le := lower
scoped instance : LT Fraction where lt := before
def Equal (a b : Fraction) := a ≤ b ∧ b ≤ a

def add (a b : Fraction) : Fraction :=
  ⟨a.num * b.den + b.num * a.den,a.den * b.den,positive a.pos b.pos⟩
scoped instance : _root_.Add Fraction where add := add

theorem self (a : Fraction) : a ≤ a := Size.refl _

theorem chain (h : a ≤ b) (k : b ≤ c) : a ≤ c := by
  apply shrink b.pos
  have l : a.num * c.den * b.den ≤ b.num * c.den * a.den :=
    cast (reverse _ _ _) (reverse _ _ _) (Size.Le.right h _)
  have r : b.num * c.den * a.den ≤ c.num * a.den * b.den :=
    cast (.refl _) (reverse _ _ _) (Size.Le.right k _)
  exact Size.Le.chain l r

theorem order (a b : Fraction) : a < b ∨ b ≤ a := Size.order _ _
theorem weak (h : a < b) : a ≤ b := Size.Lt.le h
theorem conflict (h : a < b) (k : b ≤ a) : False := Size.Lt.notLe h k
theorem strict (k : ¬b ≤ a) : a < b := (order _ _).resolve_right k
theorem firstStrict (h : a < b) (k : b ≤ c) : a < c :=
  strict fun e => conflict h (chain k e)
theorem lastStrict (h : a ≤ b) (k : b < c) : a < c :=
  strict fun e => conflict k (chain e h)

theorem compare (a b : Fraction) : a < b ∨ b < a ∨ Equal a b :=
  (order a b).imp id fun k => (order b a).imp id fun e => ⟨e,k⟩

theorem Equal.refl (a : Fraction) : Equal a a := ⟨self _,self _⟩
theorem Equal.symm (e : Equal a b) : Equal b a := ⟨e.2,e.1⟩
theorem Equal.trans (e : Equal a b) (f : Equal b c) : Equal a c :=
  ⟨chain e.1 f.1,chain f.2 e.2⟩

theorem cross (e : Size.Same (a.num * b.den) (b.num * a.den)) : Equal a b :=
  ⟨e.le,e.symm.le⟩

theorem Equal.cross (e : Equal a b) : Size.Same (a.num * b.den) (b.num * a.den) :=
  Size.Le.same e.1 e.2

end Fraction
end

/-! Prove compatibility of order with addition and change of names, then derive the
identities needed for the midpoint law. -/
section
open Size
namespace Fraction
variable [Cases] {a b c d x y z : Fraction}

theorem renamed (n : Size.Same a.num b.num) (d : Size.Same a.den b.den) :
    Equal a b := cross (n.times d.symm)

theorem combine (a b c d : Fraction) :
    Size.Same ((a + b).num * (c + d).den)
      ((a.num * c.den) * (b.den * d.den) + (b.num * d.den) * (a.den * c.den)) :=
  (rightDist _ _ _).trans ((exchange _ _ _ _).plus (interchange _ _ _ _))

theorem plusLe (h : a ≤ b) (k : c ≤ d) : a + c ≤ b + d :=
  Size.cast (combine a c b d)
    ((((Size.Same.refl _).times (flip c.den d.den)).plus
      ((Size.Same.refl _).times (flip a.den b.den))).trans (combine b d a c).symm)
    (Size.Le.add (Size.Le.right h _) (Size.Le.right k _))

theorem plusLt (h : a < b) (k : c ≤ d) : a + c < b + d :=
  Size.castLt (combine a c b d)
    ((((Size.Same.refl _).times (flip c.den d.den)).plus
      ((Size.Same.refl _).times (flip a.den b.den))).trans (combine b d a c).symm)
    (Size.Lt.add (Size.Lt.right h (positive c.pos d.pos)) (Size.Le.right k _))

theorem Equal.plus (h : Equal a b) (k : Equal c d) : Equal (a + c) (b + d) :=
  ⟨plusLe h.1 k.1,plusLe h.2 k.2⟩

theorem commute (a b : Fraction) : Equal (a+b) (b+a) :=
  renamed (Size.swap _ _) (flip _ _)

theorem plusStrict (h : a ≤ b) (k : c < d) : a + c < b + d :=
  lastStrict (commute _ _).1 (firstStrict (plusLt k h) (commute _ _).1)

theorem remove (h : a + c ≤ b + c) : a ≤ b :=
  (order b a).resolve_left fun k => conflict (plusLt k (self c)) h

theorem removeStrict (h : a + c < b + c) : a < b :=
  strict fun t => conflict h (plusLe t (self _))

theorem removeLeft (h : c + a ≤ c + b) : a ≤ b :=
  (order b a).resolve_left fun k => conflict (plusStrict (self c) k) h

theorem removeLeftStrict (h : c + a < c + b) : a < b :=
  strict fun t => conflict h (plusLe (self _) t)

end Fraction
end

end Henkin.Drawing

end ReasonProblem.Diagrams.Reflection
