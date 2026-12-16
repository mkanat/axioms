import ReasonProblem.Interpret.Ratio
import ReasonProblem.Approximation.Irrational

/-! The unique real in every reported interval. -/
namespace ReasonProblem.Interpret
noncomputable section
open Current CollectionRatioSyntax MeasureNotation Measure Name

def low (x : Name) (n : Count) := number (x.lo n)
def high (x : Name) (n : Count) := number (x.hi n)

theorem overlap (x : Name) (i j : Count) : low x i ≤ high x j :=
  (le_ratio _ _).mp (x.overlap i j)

theorem width (x : Name) (i : Count) :
    high x i ≤ low x i + number (Ratio.eps i) :=
  ((le_ratio _ _).mp (x.narrow i)).trans_eq (sum _ _)

def real (x : Name) := sSup (Set.range (low x))

theorem lower (x : Name) (i : Count) : low x i ≤ real x :=
  le_csSup ⟨high x zero,by rintro _ ⟨j,rfl⟩; exact overlap x j zero⟩ ⟨i,rfl⟩

theorem upper (x : Name) (j : Count) : real x ≤ high x j :=
  csSup_le ⟨_,zero,rfl⟩ (by rintro _ ⟨i,rfl⟩; exact overlap x i j)

theorem real_nonnegative (x : Name) : 0 ≤ real x := (nonneg _).trans (lower x zero)

theorem inside (x : Name) (r : ℝ) :
    real x = r ↔ ∀ n, low x n ≤ r ∧ r ≤ high x n := by
  constructor
  · rintro rfl
    exact fun n => ⟨lower x n,upper x n⟩
  intro h
  apply le_antisymm
  · exact csSup_le ⟨_,zero,rfl⟩ (by rintro _ ⟨i,rfl⟩; exact (h i).1)
  exact closed fun n => (h n).2.trans ((width _ _).trans (add_le_add_left (lower x n) _))

theorem constant (a : Ratio) : real (exactRatio a) = number a :=
  (inside _ _).mpr fun _ => ⟨le_rfl,le_rfl⟩

theorem real_zero : real zeroName = 0 := (constant _).trans none
theorem real_one : real unitName = 1 := (constant _).trans one

theorem le_name (x y : Name) : x ≤ₘ y ↔ real x ≤ real y := by
  constructor
  · intro e
    apply csSup_le (s := Set.range (low x)) ⟨_,zero,rfl⟩
    rintro _ ⟨i,rfl⟩
    exact closed fun n => ((le_ratio _ _).mp (e i n)).trans
      ((width _ _).trans (add_le_add_left (lower y n) _))
  intro h i j
  exact (le_ratio _ _).mpr ((lower _ _).trans (h.trans (upper _ _)))

theorem lt_name (x y : Name) : x <ₘ y ↔ real x < real y :=
  ⟨fun h => lt_of_not_ge fun e => h.not_le ((le_name _ _).mpr e),
   fun e => by_contra fun h => e.not_ge ((le_name _ _).mp (Name.no_apart h))⟩

theorem eq_name (x y : Name) : x ≃ₘ y ↔ real x = real y :=
  (and_congr (le_name _ _) (le_name _ _)).trans le_antisymm_iff.symm

theorem real_add (x y : Name) : real (x +ₘ y) = real x + real y := by
  apply (inside _ _).mpr
  intro n
  unfold low high
  rw [lo_add,hi_add,sum,sum]
  exact ⟨add_le_add (lower _ _) (lower _ _),add_le_add (upper _ _) (upper _ _)⟩

theorem real_mul (x y : Name) : real (x *ₘ y) = real x * real y := by
  apply (inside _ _).mpr
  intro n
  unfold low high
  rw [lo_mul,hi_mul,product,product]
  exact ⟨mul_le_mul (lower _ _) (lower _ _) (nonneg _) (real_nonnegative _),
    mul_le_mul (upper _ _) (upper _ _) (real_nonnegative _) (nonneg _)⟩

theorem real_difference (x y : Name) : real (x -ₘ y) = max (real x - real y) 0 := by
  rcases le_total (real y) (real x) with e|e
  · have h := (eq_name _ _).mp (restore_eq ((le_name _ _).mpr e))
    rw [real_add] at h
    rw [max_eq_left (sub_nonneg.mpr e)]
    linarith
  have h := (le_name _ _).mp ((diff_iff _ _ _).mpr
    (((le_name _ _).mpr e).chain (Name.zero_right _).2))
  rw [real_zero] at h
  rw [max_eq_right (sub_nonpos.mpr e)]
  exact h.antisymm (real_nonnegative _)

theorem real_root (x : Name) :
    0 ≤ real x.root ∧ real x.root * real x.root = real x :=
  ⟨real_nonnegative _,(real_mul _ _).symm.trans ((eq_name _ _).mp (root_square _))⟩

theorem real_inverse {x : Name} (h : Positive x) : real h.reciprocal = (real x)⁻¹ := by
  have e := (eq_name _ _).mp h.identity
  rw [real_mul,real_one] at e
  exact eq_inv_of_mul_eq_one_right e

end
end ReasonProblem.Interpret
