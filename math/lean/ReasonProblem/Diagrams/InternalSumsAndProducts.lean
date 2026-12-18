import ReasonProblem.Diagrams.InductionAndQuantificationOnValues

/-! Derive the additive identities by induction on the formulas for the indicated
operations. -/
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

scoped instance : _root_.Add Size where add := plus
scoped instance : Mul Size where mul := times
def one := next zero

theorem split (a : Size) : Same a zero ∨ ∃ b : Size, Same a b.next := by
  obtain ⟨t,h⟩ := a.repr
  rcases decomposition (counts h) with l|⟨v,n,k⟩
  · exact .inl (sameOf ((atName h).mpr l) namedZero)
  exact .inr ⟨_,sameOf ((atName h).mpr k) (nextAt (valid n))⟩

theorem zeroPlus (b : Size) : Same (zero + b) b := by
  refine Condition.induct (p := fun n => Same (zero + n) n) ?_ (plusZero _) ?_ b
  · exact fun ⦃_⦄ _ t => ((Numeric.given _).plus t).same t
  exact fun _ k => (plusNext _ _).trans k.next

theorem nextPlus (a b : Size) : Same (a.next + b) (a + b).next := by
  refine Condition.induct (p := fun n => Same (a.next + n) (a + n).next) ?_ ?_ ?_ b
  · exact fun ⦃_⦄ _ t => ((Numeric.given _).plus t).same ((Numeric.given _).plus t).next
  · exact (plusZero _).trans (plusZero _).next.symm
  exact fun _ k => (plusNext _ _).trans (k.trans (plusNext _ _).symm).next

theorem swap (a b : Size) : Same (a + b) (b + a) := by
  refine Condition.induct (p := fun n => Same (a + n) (n + a)) ?_ ?_ ?_ b
  · exact fun ⦃_⦄ _ t => ((Numeric.given _).plus t).same (t.plus (.given _))
  · exact (plusZero _).trans (zeroPlus _).symm
  exact fun _ k => (plusNext _ _).trans (k.next.trans (nextPlus _ _).symm)

theorem assoc (a b c : Size) : Same ((a + b) + c) (a + (b + c)) := by
  refine Condition.induct (p := fun n => Same ((a + b) + n) (a + (b + n))) ?_ ?_ ?_ c
  · exact fun ⦃_⦄ _ t => ((Numeric.given _).plus t).same
      ((Numeric.given _).plus ((Numeric.given _).plus t))
  · exact (plusZero _).trans ((Same.refl a).plus (plusZero _)).symm
  intro i k
  exact (plusNext _ _).trans (k.next.trans ((plusNext a _).symm.trans
    ((Same.refl a).plus (plusNext b i).symm)))

theorem rotate (a b c : Size) : Same (a + (b + c)) (b + (a + c)) :=
  (assoc _ _ _).symm.trans (((swap a b).plus (.refl c)).trans (assoc _ _ _))

end Size
end

/-! The two laws of multiplication and its distributive law. Each induction is on an
explicitly expressible equation. -/
section
namespace Size
variable [Cases] {a b c d x y z : Size}

theorem zeroTimes (b : Size) : Same (zero * b) zero := by
  refine Condition.induct (p := fun n => Same (zero * n) zero) ?_ (timesZero _) ?_ b
  · exact fun ⦃_⦄ _ t => ((Numeric.given _).times t).same (.given _)
  exact fun _ k => (timesNext _ _).trans ((zeroPlus _).trans k)

theorem nextTimes (a b : Size) : Same (a.next * b) (b + a * b) := by
  refine Condition.induct (p := fun n => Same (a.next * n) (n + a * n)) ?_ ?_ ?_ b
  · exact fun ⦃_⦄ _ t => ((Numeric.given _).times t).same (t.plus ((Numeric.given _).times t))
  · exact (timesZero _).trans ((zeroPlus _).trans (timesZero _)).symm
  intro i k
  have e := ((Same.refl a.next).plus k).trans
    ((nextPlus _ _).trans (rotate a i (a * i)).next)
  have f := ((Same.refl i.next).plus (timesNext a i)).trans (nextPlus _ _)
  exact (timesNext _ _).trans (e.trans f.symm)

theorem flip (a b : Size) : Same (a * b) (b * a) := by
  refine Condition.induct (p := fun n => Same (a * n) (n * a)) ?_ ?_ ?_ b
  · exact fun ⦃_⦄ _ t => ((Numeric.given _).times t).same (t.times (.given _))
  · exact (timesZero _).trans (zeroTimes _).symm
  exact fun _ k => (timesNext _ _).trans (((Same.refl _).plus k).trans (nextTimes _ _).symm)

theorem distribute (a b c : Size) : Same (a * (b + c)) (a * b + a * c) := by
  refine Condition.induct (p := fun n => Same (a * (b + n)) (a * b + a * n)) ?_ ?_ ?_ c
  · exact fun ⦃_⦄ _ t => ((Numeric.given _).times ((Numeric.given _).plus t)).same
      ((Numeric.given _).plus ((Numeric.given _).times t))
  · exact ((Same.refl a).times (plusZero b)).trans
      (((Same.refl _).plus (timesZero _)).trans (plusZero _)).symm
  intro i k
  have l := ((Same.refl a).times (plusNext b i)).trans (timesNext _ _)
  have r := ((Same.refl (a * b)).plus (timesNext a i)).trans (rotate _ _ _)
  exact l.trans (((Same.refl a).plus k).trans r.symm)

theorem group (a b c : Size) : Same (a * b * c) (a * (b * c)) := by
  refine Condition.induct (p := fun n => Same (a * b * n) (a * (b * n))) ?_ ?_ ?_ c
  · exact fun ⦃_⦄ _ t => ((Numeric.given _).times t).same
      ((Numeric.given _).times ((Numeric.given _).times t))
  · exact (timesZero _).trans (((Same.refl a).times (timesZero _)).trans (timesZero _)).symm
  intro i k
  have r := ((Same.refl a).times (timesNext b i)).trans (distribute _ _ _)
  exact (timesNext _ _).trans (((Same.refl _).plus k).trans r.symm)

end Size
end

end Henkin.Drawing

end ReasonProblem.Diagrams.Reflection
