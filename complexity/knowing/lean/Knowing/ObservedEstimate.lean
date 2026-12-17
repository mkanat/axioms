import Knowing.StreamingPhases

/-! # The numerical estimate is a function of the classical transcript -/

noncomputable section
namespace Knowing.SparseQueries
open Finset
open scoped Classical

open MarkedOracle MarkedOracle.Hybrid

variable {J R C : Type} [Fintype J] [Fintype R] [Fintype C]
    [DecidableEq R] [DecidableEq C]

namespace Circuit

variable (q : Circuit J) (L : Locations J R C) (H : ℝ) (n : ℕ)

def finalTable (x : Word R C) (_ : ℕ) := learned x (seen (q.schedule L H n x) (2*n)) ∘ L

def predicted (x : Word R C) :=
  (1 - estimate n (q.finalTable L H n x) (q.current L H n x)
      (q.forward (q.scan L H n x)) (q.adjoint n (q.scan L H n x)) q.target)/2

def reflected (n : ℕ) (x : Word R C) :=
  (1 - dot q.target (q.forward (phases L x) n))/2

omit [Fintype R] in
theorem visible_output (hn : 0 < n) (hH : 0 ≤ H) (x y : Word R C)
    (agree : Same (seen (q.schedule L H n x) (2*n)) x y) :
    q.predicted L H n x = q.predicted L H n y := by
  obtain ⟨e,pre⟩ := (q.process L H n hn).visible hH (x:=x) (y:=y) agree
  have tab : q.finalTable L H n x = q.finalTable L H n y := by
    funext s
    unfold finalTable
    rw [learned_same agree]
    unfold schedule
    rw [e]
  have early (s : ℕ) (lt : s < n) :
      q.current L H n x s = q.current L H n y s := (pre s (by omega)).2
  have fw (s : ℕ) (le : s ≤ n) :
      q.forward (q.scan L H n x) s = q.forward (q.scan L H n y) s := by
    induction s with
    | zero => rfl
    | succ s ih =>
      rw [(q.direct L H n x).approx s le,(q.direct L H n y).approx s le,early s le,ih (by omega)]
  have rev (s : ℕ) (lt : s < n) :
      q.adjoint n (q.scan L H n x) s = q.adjoint n (q.scan L H n y) s := by
    have same := (pre (mirror n s) (by unfold mirror; omega)).1
    simp only [route,inputs,joined_mirror n s lt] at same
    exact same
  unfold predicted estimate
  rw [tab,fw n le_rfl]
  refine congrArg (fun z => (1 - (dot q.target (q.forward (q.scan L H n y) n) + z))/2) ?_
  exact sum_congr rfl fun s h => by
    rw [early s (mem_range.mp h),fw s (mem_range.mp h).le,rev s (mem_range.mp h)]

variable {T k : ℕ} {ε : ℝ}

def scale (T k : ℕ) (ε : ℝ) : ℝ := 3*T*k/ε

theorem accurate (ht : 1 ≤ T) (hk : 1 ≤ k) (he : 0 < ε) (x : Word R C)
    (light : (∑ i, book (q.schedule L (scale T k ε) (2*T) x) (2*(2*T)) i (x i)) ≤ (k:ℝ)) :
    |q.reflected L (2*T) x - q.predicted L (scale T k ε) (2*T) x| < ε := by
  let f := q.scan L (scale T k ε) (2*T) x
  let v := q.forward f
  let h := q.adjoint (2*T) f
  have hp : 0 < scale T k ε := by unfold scale; positivity
  have ref : dot (q.back (2*T) f (2*T)) (q.forward (phases L x) (2*T)) =
      1-2*q.reflected L (2*T) x := by
    rw [end_back,reflected]
    ring
  change (∑ i, book (weightsFor L (scale T k ε) (joined (2*T) v h)) (2*(2*T)) i (x i)) ≤ _ at light
  rw [joined_book] at light
  have small := (le_div_iff₀' hp).mpr light
  rw [show (k:ℝ) / scale T k ε = ε / (3*T) by unfold scale; field_simp] at small
  have a := acceptance ht he (q.direct L (scale T k ε) (2*T) x)
    (q.inverse L (scale T k ε) (2*T) x) (both_missing (L:=L) hp.le x v h) ref small
  rw [end_back] at a
  exact a

end Circuit

end Knowing.SparseQueries
