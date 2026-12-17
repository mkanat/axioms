import ReasonProblem.Continuum.Rational
import ReasonProblem.Continuum.Scan

/-! Termination is proved over all requests. Each trial reads one
answer. The bounds used to prove termination are absent from the scan. -/
namespace ReasonProblem.Continuum
open Current Continuum.Order Scan

def width (n : ℕ) := 1 / ((n:ℚ) + 1)

theorem positive (n : ℕ) : 0 < width n := by unfold width; positivity

theorem narrower {i j : ℕ} (h : i ≤ j) : width j ≤ width i :=
  one_div_le_one_div_of_le (by positivity) (by exact_mod_cast Nat.add_le_add_right h 1)

theorem size (d : Bool) (n k : Count) :
    val (here d n k) =
      if d then (standard k : ℚ) * width (standard n) else -(standard k : ℚ) * width (standard n) := by
  have z : standard zero = 0 := rfl
  cases d <;> simp [val,spelled,Numbers.value,Numbers.net,Request.den,
    standard_next,here,z,width,div_eq_mul_inv]

theorem gap (d : Bool) (n k : Count) :
    val (right d n k) = val (left d n k) + width (standard n) := by
  cases d <;> simp [left,right,size,standard_next] <;> ring

def Accurate (x : Number) (read : Count → Bool) :=
  ∀ p : Request, read p.address = true ↔ x.yes p

def Ends (read : Count → Bool) (n : Count) (k : ℕ) :=
  stop read (start read n) n (standard.symm k) = true

variable {x : Number} {read : Count → Bool}

theorem enough (h : Accurate x read) (n : Count) : ∃ k, Ends read n k := by
  unfold Ends
  cases start read n with
  | false =>
    obtain ⟨p,u⟩ := x.ok.accepts
    obtain ⟨k,hk⟩ := exists_nat_gt (-val p / width (standard n))
    refine ⟨k,?_⟩
    have r : val (here false n (next (standard.symm k))) ≤ val p := by
      rw [size,standard_next,Equiv.apply_symm_apply]
      simp only [Bool.false_eq_true,↓reduceIte,Nat.cast_succ]
      have a := (div_lt_iff₀ (positive (standard n))).mp hk
      linarith [positive (standard n)]
    rw [stop,(h _).mpr (weaken r u)]
    rfl
  | true =>
    obtain ⟨p,u⟩ := x.ok.rejects
    obtain ⟨k,hk⟩ := exists_nat_gt (val p / width (standard n))
    refine ⟨k,?_⟩
    have r : val p ≤ val (here true n (next (standard.symm k))) := by
      rw [size,standard_next,Equiv.apply_symm_apply]
      simp only [↓reduceIte,Nat.cast_succ]
      have a := (div_lt_iff₀ (positive (standard n))).mp hk
      linarith [positive (standard n)]
    rw [stop,Bool.eq_false_iff.mpr (mt (h _).mp (mt (weaken r) u))]
    rfl

theorem found (h : Accurate x read) (n : Count) :
    ∃ k, Ends read n k ∧ (∀ j < k, ¬Ends read n j) ∧
      below x (val (left (start read n) n (standard.symm k))) ∧
      ¬below x (val (left (start read n) n (standard.symm k)) + width (standard n)) := by
  classical
  have ex := enough h n
  let k := Nat.find ex
  have prev : read (here (start read n) n (standard.symm k)).address = start read n := by
    cases e : k with
    | zero =>
      rw [show standard.symm 0 = zero from rfl]
      cases d : start read n with
      | true => exact d
      | false => exact d
    | succ j =>
      have t : ¬Ends read n j := Nat.find_min ex (show j < k by omega)
      rw [show standard.symm (j+1) = next (standard.symm j) from rfl]
      unfold Ends stop at t
      simpa using t
  obtain ⟨a,b⟩ := crossed prev (Nat.find_spec ex)
  refine ⟨k,Nat.find_spec ex,fun _ e => Nat.find_min ex e,
    (spellings _ _).mpr ((h _).mp a),?_⟩
  rw [← gap,spellings,← h,b]
  decide

end ReasonProblem.Continuum
