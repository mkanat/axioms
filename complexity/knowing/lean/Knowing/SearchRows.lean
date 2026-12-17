import Knowing.SearchGates

/-! # Amplitude evolution on the hit and ordinary rows -/

noncomputable section
namespace Knowing.SparseQueries
open Finset
open scoped Classical

open MarkedOracle MarkedOracle.Hybrid
namespace Lower

variable {R C : Type} [Fintype R] [Nonempty R] [DecidableEq C]

/-- The word maps each row to the position of its one mark.
Some none means a mark in the distinguished column. -/
def table (y : R → Option C) : Word R (Option C) := fun i => some (y i)

def address (R C : Type) : Locations (Lane R) R (Option C) :=
  fun p => if p.2 then some (p.1,none) else none

def signs (y : R → Option C) := signAt (table y) ∘ address R C

def density (y : R → Option C) : ℝ := ((hits y).card:ℝ)/Fintype.card R

def scalar (R : Type) [Fintype R] := Real.sqrt (1/(Fintype.card R:ℝ))

theorem scalar_sq (R : Type) [Fintype R] :
    scalar R ^ 2 = 1/(Fintype.card R:ℝ) := Real.sq_sqrt (by positivity)

def lanes (y : R → Option C) (z : ℝ × ℝ) : Vec R :=
  fun p => if p.2 then scalar R * (if y p.1 = none then z.1 else z.2) else 0

theorem query_mean (y : R → Option C) (z : ℝ × ℝ) :
    average (phase (signs y) (lanes y z)) = scalar R * mean (density y) z := by
  have card : (0:ℝ) < Fintype.card R := by exact_mod_cast Fintype.card_pos (α:=R)
  have val (i : R) :
      phase (signs y) (lanes y z) (i,true) =
        scalar R * z.2 - (if y i = none then scalar R*(z.1+z.2) else 0) := by
    cases h : y i <;> simp [phase,lanes,signs,signAt,table,address,h]
    ring
  unfold average mean density hits
  simp_rw [val]
  rw [sum_sub_distrib,← sum_filter,sum_const,sum_const,card_univ,nsmul_eq_mul,nsmul_eq_mul]
  field_simp

theorem rotate (y : R → Option C) (z : ℝ × ℝ) :
    diffuse (phase (signs y) (lanes y z)) = lanes y (iteration (density y) z) := by
  funext ⟨i,b⟩
  simp only [diffuse,query_mean]
  cases b <;> cases h : y i <;>
    simp [phase,lanes,signs,signAt,table,address,h,iteration,mean] <;> ring

def init (R : Type) [Fintype R] : Vec R := fun p => if p.2 then scalar R else 0

omit [Nonempty R] [DecidableEq C] in
theorem init_lanes (y : R → Option C) : init R = lanes y (1,1) := by
  funext p
  simp [init,lanes]

theorem init_mass (R : Type) [Fintype R] [Nonempty R] : mass (init R) univ = 1 := by
  have card : (0:ℝ) < Fintype.card R := by exact_mod_cast Fintype.card_pos (α:=R)
  rw [mass,Fintype.sum_prod_type]
  simp [init,scalar_sq,card.ne']

end Lower

end Knowing.SparseQueries
