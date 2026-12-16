import ReasonProblem.Prediction.Program
import ReasonProblem.FiniteRule
import ReasonProblem.Interpret.Ratio

/-! Compare the completed program with the older rational
specification. Conventional numbers first enter at this comparison.
Scaling both coordinates by one positive factor preserves both
branches of the sign test. -/
namespace ReasonProblem.Forecast
open Current Prediction Rewriting ReasonSpace ReasonSpace.Paper
open StabilitySearch (I World)
open LineTests (Form)
open FiniteRule (nonpos coeff)
open CollectionOrderSyntax CollectionRatioSyntax
noncomputable section

def q (n : Count) : ℚ := standard n
def value (r : Ratio) := q r.num / q r.den

theorem more (x : Count) : q (next x) = q x + 1 := by simp [q,standard_next]
theorem start : q zero = 0 := Nat.cast_zero
theorem plus (x y : Count) : q (x +ₙ y) = q x + q y := by simp [q,standard_plus]
theorem times (x y : Count) : q (x *ₙ y) = q x * q y := by simp [q,standard_times]
theorem positive (x : Ratio) : 0 < q x.den := by
  rw [Ratio.den,more]
  unfold q
  positivity

theorem test_le (x y : Count) : Quantity.below x y = true ↔ q x ≤ q y := by
  rw [Quantity.below_iff,Interpret.le_numbers,q,q]
  norm_cast

theorem mean (x y : Ratio) : value (Formation.mean x y) = (value x + value y) / 2 := by
  have a := positive x
  have b := positive y
  unfold Formation.mean value
  rw [Ratio.n_mul,Ratio.d_mul,Ratio.n_add,Ratio.d_add]
  simp only [Formation.halfUnit,Ratio.n_eps,Ratio.d_eps,plus,times,more,start]
  field_simp
  ring

def copied (w : Word) := put (place (0:I) 1 2) w

theorem row (w : Word) :
    coeff (copied w) = (value (info w).b,-value (info w).c) := by
  induction w with
  | point i =>
    have e : value Ratio.none = 0 := by simp [value,Ratio.none,Ratio.whole,start]
    have f : value Ratio.one = 1 := by
      simp [value,Ratio.one,Ratio.whole,Ratio.den,more,start]
    rcases i with _|(_|_)
    · change (0,-1) = (value Ratio.none,-value Ratio.one)
      rw [e,f]
    · change (0,0) = (value Ratio.none,-value Ratio.none)
      rw [e,neg_zero]
    change (1,0) = (value Ratio.one,-value Ratio.none)
    rw [e,f,neg_zero]
  | joint x y a b =>
    change coeff (.joint (copied x) (copied y)) =
      (value (Formation.mean (info x).b (info y).b),
        -value (Formation.mean (info x).c (info y).c))
    rw [coeff,a,b,mean,mean]
    exact Prod.ext rfl (by dsimp only; ring)

def readVector (v : Prediction.Vector) : Form := (q v.1,-q v.2)
def magnitude (w : Word) := q (info w).b.den

theorem scale (p x y : Word) :
    readVector (scaled (info p) (info x) (info y)) =
      (magnitude p * magnitude x * magnitude y) • coeff (copied p) := by
  have h := positive (info p).b
  rw [row]
  ext <;> simp only [readVector,scaled,times,magnitude,value,common,
    Prod.smul_fst,Prod.smul_snd,smul_eq_mul] <;> field_simp

theorem adds (u v : Prediction.Vector) :
    readVector (Prediction.sum u v) = readVector u + readVector v := by
  exact Prod.ext (plus _ _) (by dsimp [readVector,Prediction.sum]; rw [plus]; ring)

theorem test (u v : Prediction.Vector) :
    Prediction.test u v = nonpos (readVector u - readVector v) := by
  apply Quantity.same_answer
  unfold Prediction.test nonpos
  simp only [readVector,Prod.fst_sub,Prod.snd_sub,test_le,sub_nonneg,neg_le_neg_iff]
  by_cases h : q u.2 ≤ q v.2
  · simp only [h,ite_true,Bool.and_eq_true,test_le,lhs,rhs,square,Selection.twice,plus,times,
      decide_eq_true_eq,sub_nonpos]
    apply and_congr Iff.rfl
    constructor <;> intro <;> linarith
  simp only [h,ite_false,Bool.or_eq_true,test_le,lhs,rhs,square,Selection.twice,plus,times,
    decide_eq_true_eq,sub_nonpos]
  apply or_congr Iff.rfl
  constructor <;> intro <;> linarith

theorem unchanged {t : ℚ} (h : 0 < t) (p : Form) : nonpos (t • p) = nonpos p := by
  have a : t*p.1 ≤ 0 ↔ p.1 ≤ 0 := by
    simpa using (mul_le_mul_iff_right₀ (b := p.1) (c := (0:ℚ)) h)
  have b : 0 < t^2 := pow_pos h _
  have e : 2 * (t^2 * p.1^2) = t^2 * (2 * p.1^2) := by ring
  apply Quantity.same_answer
  unfold nonpos
  simp only [Prod.smul_fst,Prod.smul_snd,smul_eq_mul,mul_nonneg_iff_of_pos_left h]
  split <;> simp only [decide_eq_true_eq,a,mul_pow,e,mul_le_mul_iff_right₀ b]

theorem agree (p x y : Word) : forecast (info p) (info x) (info y) =
    FiniteRule.predict (copied p) (copied x) (copied y) := by
  let t := magnitude p * magnitude x * magnitude y
  have h : 0 < t := mul_pos (mul_pos (positive _) (positive _)) (positive _)
  have e₁ : magnitude x * magnitude p * magnitude y = t := by unfold t; ring
  have e₂ : magnitude y * magnitude p * magnitude x = t := by unfold t; ring
  have f (p x y : Form) : x + y - (p + p) = -(LineTests.plus p x y) := by
    unfold LineTests.plus
    abel
  have g (p x y : Form) : p + p - (x + y) = LineTests.plus p x y :=
    add_sub_add_comm _ _ _ _
  have j (p x y : Form) : y - x = LineTests.minus p x y := by
    unfold LineTests.minus
    abel
  have k (p x y : Form) : x - y = -(LineTests.minus p x y) := by
    unfold LineTests.minus
    abel
  simp only [forecast,Prediction.compare,test,adds,scale,e₁,e₂]
  rw [show magnitude p * magnitude x * magnitude y = t from rfl]
  simp only [← smul_add,← smul_sub,unchanged h]
  rw [f,g,j (coeff (copied p)),k (coeff (copied p))]
  rfl

end
end ReasonProblem.Forecast
