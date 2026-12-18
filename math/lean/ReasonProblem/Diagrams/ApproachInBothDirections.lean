import ReasonProblem.Diagrams.FormulasForInternalPositions

/-! Suppose an expressible family of positions is closed under moving halfway to the
target. If it starts below and never gets close, it gains at least half the
requested tolerance at every step. -/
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

def Test (p : Fraction → Prop) :=
  ∀ ⦃C : Scope⦄ {x : C.X → Fraction}, Measured C x → Definable C (fun u => p (x u))

theorem midLow (h : a ≤ b) : mid a b ≤ b :=
  twiceLe.mp (chain (doubled _ _).1 (plusLe h (self _)))

theorem midHigh (h : b ≤ a) : b ≤ mid a b :=
  twiceLe.mp (chain (plusLe h (self _)) (doubled _ _).2)

variable {p : Fraction → Prop} {e : Fraction}

theorem climb (q : Test p) (advance : ∀ v, p v → p (mid v y))
    (h : p x) (s : x ≤ y) (k : origin < e)
    (away : ∀ t, p t → ¬Near e t y) : False := by
  let P := fun i => ∃ v, p v ∧ v ≤ y ∧ e.half.copies i ≤ v
  have d : Condition P := by
    intro C i n
    unfold P
    apply MeasureTest.some
    intro D f v m
    exact (q m).and ((m.le (.given y)).and
      (((Measured.given e.half).copies (n.shift f)).le m))
  have l (v : Fraction) (w : p v) (t : v ≤ y) : v+e ≤ y :=
    (order y _).resolve_left fun j => away v w ⟨lastStrict t (farther k _),j⟩
  obtain ⟨i,g⟩ := beyond (halfPositive k) y
  have u : ∀ i, P i := by
    refine d.induct ⟨x,h,s,chain (noCopies _).1 (bottom x)⟩ ?_
    rintro n ⟨v,w,t,j⟩
    exact ⟨_,advance v w,midLow t,chain (moreCopies _ _).1
      (chain (plusLe j (self _)) (rising (l _ w t)))⟩
  obtain ⟨_,_,t,v⟩ := u i
  exact conflict g (chain v t)

end Fraction
end

/-! Account for the distance already covered when approaching from above. The two
bounds together give a witness for every positive tolerance. -/
section
open Size
namespace Fraction
variable [Cases] {a b c d x y z : Fraction}

variable {p : Fraction → Prop} {e : Fraction}

theorem descend (q : Test p) (advance : ∀ v, p v → p (mid v y))
    (h : p x) (s : y ≤ x) (k : origin < e)
    (away : ∀ t, p t → ¬Near e t y) : False := by
  let P := fun i => ∃ v, p v ∧ y ≤ v ∧ e.half.copies i + v ≤ x
  have d : Condition P := by
    intro C i n
    unfold P
    apply MeasureTest.some
    intro D f v m
    have t := (Measured.given e.half).copies (n.shift f)
    exact (q m).and (((Measured.given y).le m).and ((t.plus m).le (.given x)))
  have l (v : Fraction) (w : p v) (t : y ≤ v) : y+e ≤ v :=
    (order v _).resolve_left fun j => away v w ⟨j,lastStrict t (farther k _)⟩
  obtain ⟨i,g⟩ := beyond (halfPositive k) x
  have u : ∀ i, P i := by
    refine d.induct ⟨x,h,s,chain (plusLe (noCopies _).1 (self _)) (leftZero _).1⟩ ?_
    rintro n ⟨v,w,t,j⟩
    have b := chain (commute _ _).1 (falling (l _ w t))
    exact ⟨_,advance v w,midHigh t,chain (plusLe (moreCopies _ _).1 (self _))
      (chain (regroup _ _ _).1 (chain (plusLe (self _) b) j))⟩
  obtain ⟨_,_,_,v⟩ := u i
  exact conflict g (chain (longer _ _) v)

theorem approach (q : Test p) (advance : ∀ v, p v → p (mid v y))
    (h : p x) (k : origin < e) : ∃ t, p t ∧ Near e t y := by
  apply (Cases.em _).resolve_right
  intro f
  have w : ∀ t, p t → ¬Near e t y := fun t l m => f ⟨t,l,m⟩
  exact (order x y).elim (fun l => climb q advance h (weak l) k w)
    (fun l => descend q advance h l k w)

end Fraction
end

end Henkin.Drawing

end ReasonProblem.Diagrams.Reflection
