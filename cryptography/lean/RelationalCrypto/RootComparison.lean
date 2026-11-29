import RelationalCrypto.Eudoxus
import Mathlib.Analysis.Real.Sqrt
import Mathlib.Tactic.NormNum

/-! A finite comparison rule for an incommensurable magnitude. Its inputs are counts of
marks. The reals occur only in the theorem interpreting its answers. -/

namespace RelationalCrypto.Eudoxus

/-- Is the nonnegative trial ratio p/q strictly below the positive square root of a/b? -/
def belowRoot (a b p q : ℕ) : Bool := decide (b * p^2 < a * q^2)

theorem belowRoot_correct (a b p q : ℕ) (hb : 0 < b) (hq : 0 < q) :
    belowRoot a b p q = true ↔ (p : ℝ) / q < Real.sqrt (a / (b : ℝ)) := by
  have hb' : (0 : ℝ) < b := Nat.cast_pos.mpr hb
  have hq' : (0 : ℝ) < q := Nat.cast_pos.mpr hq
  rw [Real.lt_sqrt (div_nonneg (Nat.cast_nonneg p) hq'.le), div_pow,
      div_lt_div_iff₀ (pow_pos hq' 2) hb']
  simp only [belowRoot, decide_eq_true_eq, mul_comm (p^2 : ℝ) (b : ℝ)]
  norm_cast

/-- Compare the two products of counts by making copies of the strings. A strict
prefix is recognized by testing the forward and reverse prefix relations. -/
def belowRootMarks {P : Type*} [DecidableEq P] (a b p q : List P) : Bool :=
  let left := copies b (copies p p)
  let right := copies a (copies q q)
  left.isPrefixOf right && !right.isPrefixOf left

theorem belowRootMarks_correct {P : Type*} [DecidableEq P] (u : P) (a b p q : ℕ) :
    belowRootMarks (List.replicate a u) (List.replicate b u)
                   (List.replicate p u) (List.replicate q u) = belowRoot a b p q := by
  apply Bool.eq_iff_iff.mpr
  simp only [belowRootMarks, copied_marks, List.length_replicate, Bool.and_eq_true,
             Bool.not_eq_true', Bool.eq_false_iff, ne_eq, List.isPrefixOf_iff_prefix,
             List.prefix_replicate_iff, and_true, belowRoot, decide_eq_true_eq, pow_two]
  omega

/-- On the ratio plane's diagonal the squared separation from the origin is 3t².
The comparison rule for (a,b) = (1,3) describes its positive unit-circle intersection. -/
theorem diagonal_root :
    3 * Real.sqrt (1/3 : ℝ)^2 = 1 ∧
    ∀ p q : ℕ, 0 < q → (belowRoot 1 3 p q = true ↔ (p : ℝ)/q < Real.sqrt (1/3 : ℝ)) := by
  constructor
  · rw [Real.sq_sqrt (by norm_num)]
    norm_num
  · intro p q hq
    simpa using belowRoot_correct 1 3 p q (by decide) hq

end RelationalCrypto.Eudoxus
