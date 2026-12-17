import Knowing.ThirdValues

/-! # Interpret the integer certificate over the complex numbers -/

noncomputable section
namespace Knowing.AffineAdvice.Three
open Finset Batch
open Matrix
open scoped Classical ComplexOrder

def number (z : G) : ℂ := ⟨z.1,z.2⟩

@[simp] theorem number_bar (z : G) : number (bar z) = star (number z) := by
  apply Complex.ext <;> simp [number,bar]

@[simp] theorem number_times (z w : G) : number (times z w) = number z * number w := by
  apply Complex.ext <;> simp [number,times]

@[simp] theorem number_add (z w : G) : number (add z w) = number z + number w := by
  apply Complex.ext <;> simp [number,add]

@[simp] theorem number_real (a : ℤ) : number (a,0) = ↑a := by
  apply Complex.ext <;> simp [number]

@[simp] theorem number_pm (a : Bool) : (pm a:ℂ) = ↑(sign a) := by
  cases a <;> simp [pm,sign]

@[simp] theorem number_eight (f : Wire → G) : number (eight f) = ∑ b, number (f b) := by
  simp [eight,Wire,Fin.sum_univ_succ]
  abel

def vec (l : Row) (u : Wire) (b : Wire) := number (amp l u b)
def diagEntry (x : X) (y : Y) (b : Wire) := number (main x y b)
def edge (x : X) (y : Y) (b : Wire) := number (side x y b)

theorem mass (l : Row) (u : Wire) :
    ∑ b, vec l u b * star (vec l u b) = (weight l:ℂ) := by
  simpa [vec] using congrArg number (norm l u)

theorem diag_star (x : X) (y : Y) (b : Wire) :
    star (diagEntry x y b) = diagEntry x y b := by simp [diagEntry,main]

theorem diag_flip (x : X) (y : Y) (b : Wire) :
    diagEntry x y (shift x b) = -diagEntry x y b := by
  have e := congrArg number (paired x y b).1
  simpa [main,diagEntry] using e

theorem diag_sq (x : X) (y : Y) (b : Wire) :
    diagEntry x y b * diagEntry x y b = 1 := by
  simpa [diagEntry] using congrArg number (paired x y b).2.1

theorem edge_flip (x : X) (y : Y) (b : Wire) :
    edge x y (shift x b) = star (edge x y b) := by
  simpa [edge] using congrArg number (paired x y b).2.2.1

theorem edge_sq (x : X) (y : Y) (b : Wire) :
    edge x y b * star (edge x y b) = 8 := by
  simpa [edge] using congrArg number (paired x y b).2.2.2

theorem scored (l : Row) (u : Wire) (x : X) (y : Y) :
    ∑ b, vec l u b * (diagEntry x y b * star (vec l u b) +
      edge x y b * star (vec l u (shift x b))) =
      (weight l:ℂ) * ↑(sign (target l u x y)) := by
  simpa [part,vec,diagEntry,edge] using congrArg number (table l u x y)

end Knowing.AffineAdvice.Three
