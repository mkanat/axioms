import RelationalCrypto.QuadraticTower
import Mathlib.Algebra.QuadraticDiscriminant

/-! All intersections of a parametrized line and a circle reduce to one quadratic.
Root records live in a common next stage, so rankings can compare either branch. -/

namespace RelationalCrypto.QuadraticTower

variable {C : Type} (A : Arithmetic C)

def discriminant (a b c : C) :=
  sub A (A.mul b b) (A.mul (A.mul (A.rat 4) a) c)

/-- A tangency or a miss needs no radical. Using 1 in those cases permits a
single result type and leaves old records unchanged. -/
def rootRadicand (a b c : C) :=
  let d := discriminant A a b c
  if A.pos d then d else A.rat 1

def roots (a b c : C) : List (C × C) :=
  let d := discriminant A a b c
  let k := A.inv (A.add a a)
  let h := A.mul (A.neg b) k
  if A.pos d then [(h,k), (h,A.neg k)]
  else if A.pos (A.neg d) then []
  else [(h,A.rat 0)]

variable {A} (I : Interpretation A)

theorem discriminant_value (a b c : C) :
    I.val (discriminant A a b c) = discrim (I.val a) (I.val b) (I.val c) := by
  simp [discriminant,discrim,sub,I.add,I.mul,I.neg,I.rat]; ring

theorem rootRadicand_positive (a b c : C) : 0 < I.val (rootRadicand A a b c) := by
  unfold rootRadicand
  dsimp only
  split
  next h => exact (I.pos _).mp h
  next => simp [I.rat]

/-- The list contains exactly the real roots, including the empty and tangent
cases. The procedure only looks at signs in the preceding stage. -/
theorem roots_complete (a b c : C) (ha : I.val a ≠ 0) (x : ℝ) :
    I.val a * (x*x) + I.val b*x + I.val c = 0 ↔
      ∃ p ∈ roots A a b c, value (rootRadicand A a b c) I p = x := by
  let d := discriminant A a b c
  have hv : I.val d = discrim (I.val a) (I.val b) (I.val c) := discriminant_value I a b c
  have den : 2 * I.val a = I.val a + I.val a := two_mul _
  by_cases hp : A.pos d = true
  · have hn := ((I.pos _).mp hp).le
    have sqrtEq := Real.mul_self_sqrt hn
    rw [hv] at hn sqrtEq
    rw [quadratic_eq_zero_iff ha sqrtEq.symm]
    simp [roots, rootRadicand, ← show d = discriminant A a b c from rfl, hp, value,
      I.neg,I.inv,I.add,I.mul,hv,den,div_eq_mul_inv,add_mul,sub_eq_add_neg,
      mul_comm (Real.sqrt _)]
    tauto
  · by_cases hm : A.pos (A.neg d) = true
    · have hn := (I.pos _).mp hm
      rw [I.neg, hv] at hn
      simp [roots, ← show d = discriminant A a b c from rfl, hp, hm]
      intro eqn
      linarith [discrim_eq_sq_of_quadratic_eq_zero eqn, sq_nonneg (2*I.val a*x + I.val b)]
    · have hn := fun h => hm ((I.pos _).mpr h)
      have hp' := fun h => hp ((I.pos d).mpr h)
      rw [I.neg] at hn
      have zero : discrim (I.val a) (I.val b) (I.val c) = 0 := by linarith [le_of_not_gt hn, le_of_not_gt hp', hv]
      rw [quadratic_eq_zero_iff_of_discrim_eq_zero ha zero]
      simp [roots, rootRadicand, ← show d = discriminant A a b c from rfl, hp, hm, value,
        I.add,I.neg,I.mul,I.inv,I.rat,den,div_eq_mul_inv]
      exact eq_comm

end RelationalCrypto.QuadraticTower
