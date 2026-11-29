import Mathlib.Analysis.Real.Sqrt
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

/-! Finite records for successive square-root constructions (§4.3). At each stage
a coefficient is a pair of earlier records. Operations on records use only rational
arithmetic at the leaves. The real interpretation verifies their answers. -/

namespace RelationalCrypto.QuadraticTower

structure Arithmetic (C : Type) where
  rat : ℚ → C
  add : C → C → C
  neg : C → C
  mul : C → C → C
  inv : C → C
  pos : C → Bool

structure Interpretation {C : Type} (A : Arithmetic C) where
  val : C → ℝ
  rat (q : ℚ) : val (A.rat q) = q
  add (x y : C) : val (A.add x y) = val x + val y
  neg (x : C) : val (A.neg x) = -val x
  mul (x y : C) : val (A.mul x y) = val x * val y
  inv (x : C) : val (A.inv x) = (val x)⁻¹
  pos (x : C) : A.pos x = true ↔ 0 < val x

def rationals : Arithmetic ℚ :=
  ⟨id, (· + ·), Neg.neg, (· * ·), Inv.inv, fun q => decide (0 < q)⟩

def rationalValues : Interpretation rationals where
  val q := q
  rat _ := rfl
  add := Rat.cast_add
  neg := Rat.cast_neg
  mul := Rat.cast_mul
  inv := Rat.cast_inv
  pos _ := by simp [rationals]

variable {C : Type} (A : Arithmetic C) (r : C)

def sub (x y : C) := A.add x (A.neg y)
def nonzero (x : C) := A.pos x || A.pos (A.neg x)

private def norm (p : C × C) :=
  sub A (A.mul p.1 p.1) (A.mul r (A.mul p.2 p.2))

/-- Sign of a + b√r for r > 0. For opposite signs compare a² and rb². -/
def positive (p : C × C) : Bool :=
  if A.pos (A.neg p.2) then A.pos p.1 && A.pos (norm A r p)
  else if A.pos (A.neg p.1) then A.pos (A.neg (norm A r p))
  else A.pos p.1 || A.pos p.2

/-- When the norm vanishes, either the value vanishes or its conjugate does.
In the latter case the value is 2a. This also covers a redundant radical. -/
def reciprocal (p : C × C) : C × C :=
  let n := norm A r p
  if nonzero A n then (A.mul p.1 (A.inv n), A.mul (A.neg p.2) (A.inv n))
  else if positive A r p || positive A r (A.neg p.1, A.neg p.2) then
    (A.inv (A.add p.1 p.1), A.rat 0)
  else (A.rat 0, A.rat 0)

def adjoin : Arithmetic (C × C) where
  rat q := (A.rat q, A.rat 0)
  add x y := (A.add x.1 y.1, A.add x.2 y.2)
  neg x := (A.neg x.1, A.neg x.2)
  mul x y := (A.add (A.mul x.1 y.1) (A.mul r (A.mul x.2 y.2)),
              A.add (A.mul x.1 y.2) (A.mul x.2 y.1))
  inv := reciprocal A r
  pos := positive A r

variable {A} (I : Interpretation A)
noncomputable def value (p : C × C) := I.val p.1 + I.val p.2 * Real.sqrt (I.val r)

private theorem norm_value (p : C × C) :
    I.val (norm A r p) = (I.val p.1)^2 - I.val r * (I.val p.2)^2 := by
  simp [norm, sub, I.add, I.mul, I.neg]; ring

theorem positive_correct (hr : 0 < I.val r) (p : C × C) :
    positive A r p = true ↔ 0 < value r I p := by
  let a := I.val p.1
  let b := I.val p.2
  let z := Real.sqrt (I.val r)
  have hz : 0 < z := Real.sqrt_pos.mpr hr
  have sq : (b*z)^2 = I.val r * b^2 := by
    rw [mul_pow, Real.sq_sqrt hr.le, mul_comm]
  unfold positive value
  simp only [I.pos, I.neg]
  change (if 0 < -b then _ else if 0 < -a then _ else _) = true ↔ 0 < a + b*z
  split_ifs with hb ha
  · simp only [Bool.and_eq_true, I.pos, norm_value]
    change 0 < a ∧ 0 < a^2 - I.val r*b^2 ↔ _
    have hb' : b*z < 0 := mul_neg_of_neg_of_pos (by linarith) hz
    constructor
    · rintro ⟨apos, h⟩
      have h' : (-(b*z))^2 < a^2 := by rw [neg_sq,sq]; linarith
      linarith [(sq_lt_sq₀ (neg_nonneg.mpr hb'.le) apos.le).mp h']
    · intro h
      have apos : 0 < a := by linarith
      have h' := (sq_lt_sq₀ (neg_nonneg.mpr hb'.le) apos.le).mpr (by linarith : -(b*z) < a)
      rw [neg_sq,sq] at h'
      exact ⟨apos, by linarith⟩
  · simp only [I.pos, I.neg, norm_value]
    change 0 < -(a^2 - I.val r*b^2) ↔ _
    have h' := sq_lt_sq₀ (by linarith : 0 ≤ -a)
      (mul_nonneg (by linarith : 0 ≤ b) hz.le)
    rw [neg_sq,sq] at h'
    constructor
    · intro h; linarith [h'.mp (by linarith)]
    · intro h; linarith [h'.mpr (by linarith)]
  · simp only [Bool.or_eq_true, I.pos]
    change 0 < a ∨ 0 < b ↔ _
    have hb' : 0 ≤ b := by linarith
    constructor
    · rintro (h | h)
      · exact add_pos_of_pos_of_nonneg h (mul_nonneg hb' hz.le)
      · exact add_pos_of_nonneg_of_pos (by linarith) (mul_pos h hz)
    · contrapose!
      rintro ⟨h,k⟩
      simp [show a = 0 by linarith, le_antisymm k hb']

private theorem reciprocal_correct (hr : 0 < I.val r) (p : C × C) :
    value r I (reciprocal A r p) = (value r I p)⁻¹ := by
  let z := Real.sqrt (I.val r)
  let x := value r I p
  let y := I.val p.1 - I.val p.2*z
  have factor : I.val (norm A r p) = x*y := by
    dsimp [x,y,value,z]
    rw [norm_value]
    nlinarith only [show (I.val p.2 * Real.sqrt (I.val r))^2 =
        (I.val p.2)^2 * I.val r by rw [mul_pow, Real.sq_sqrt hr.le]]
  have test (s : C) : nonzero A s = true ↔ I.val s ≠ 0 := by
    simp only [nonzero, Bool.or_eq_true, I.pos, I.neg, neg_pos]
    exact ⟨fun h => h.elim ne_of_gt ne_of_lt, fun h => (lt_or_gt_of_ne h).symm⟩
  unfold reciprocal
  dsimp only
  split
  next h =>
    have hn := (test _).mp h
    rw [factor] at hn
    have hx := left_ne_zero_of_mul hn
    have hy := right_ne_zero_of_mul hn
    change _ = x⁻¹
    simp only [value, I.mul, I.inv, I.neg, factor]
    change I.val p.1 * (x*y)⁻¹ + -I.val p.2 * (x*y)⁻¹ * z = x⁻¹
    field_simp [hx,hy]
    dsimp [y]; ring
  next h =>
    have hz : x*y = 0 := by
      rw [← factor]
      exact not_ne_iff.mp (fun hn => h ((test _).mpr hn))
    have negp : value r I (A.neg p.1, A.neg p.2) = -x := by
      dsimp [value,x]; rw [I.neg,I.neg]; ring
    split
    next hpos =>
      rw [Bool.or_eq_true, positive_correct r I hr, positive_correct r I hr, negp] at hpos
      have hx : x ≠ 0 := (show 0 < x ∨ 0 < -x from hpos).elim ne_of_gt (fun h => ne_of_lt (neg_pos.mp h))
      have hy := (mul_eq_zero.mp hz).resolve_left hx
      have hx' : I.val p.1 + I.val p.1 = x := by dsimp [x,y,value,z] at *; linarith
      simp [value, I.inv, I.add, I.rat, hx', x]
    next hh =>
      have hx : x = 0 := by
        rw [Bool.or_eq_true, positive_correct r I hr, positive_correct r I hr, negp] at hh
        change ¬ (0 < x ∨ 0 < -x) at hh
        push Not at hh
        linarith
      change _ = x⁻¹
      simp [value, I.rat, hx]

/-- The same algorithm works after any finite succession of positive radical
extensions, since its output once again has a verified arithmetic interpretation. -/
noncomputable def adjoinValues (hr : 0 < I.val r) : Interpretation (adjoin A r) where
  val := value r I
  rat q := by simp [adjoin,value,I.rat]
  add x y := by simp [adjoin,value,I.add]; ring
  neg x := by simp [adjoin,value,I.neg]; ring
  mul x y := by
    simp [adjoin,value,I.add,I.mul]
    nlinarith only [congrArg (fun u : ℝ => I.val x.2 * I.val y.2 * u) (Real.sq_sqrt hr.le)]
  inv := reciprocal_correct r I hr
  pos := positive_correct r I hr

theorem old_value (x : C) : value r I (x,A.rat 0) = I.val x := by simp [value,I.rat]

end RelationalCrypto.QuadraticTower
