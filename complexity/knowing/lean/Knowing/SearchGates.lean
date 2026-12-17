import Knowing.SparsePrediction

/-! # The two real orthogonal gates used in the search example -/

noncomputable section
namespace Knowing.SparseQueries
open Finset
open scoped Classical

open MarkedOracle MarkedOracle.Hybrid

namespace Lower

variable {J : Type} [Fintype J]

def involution (f : (J → ℝ) → J → ℝ)
    (sym : ∀ v w, dot w (f v) = dot (f w) v) (inv : ∀ v, f (f v) = v) : Gate J where
  run := f
  back := f
  dual := sym
  iso v w := by
    have eq (a b : J → ℝ) : dot (f a) (f b) = dot a b := by rw [sym,inv]
    have length (a : J → ℝ) : mass (f a) univ = mass a univ := by
      rw [← dot_mass,eq,dot_mass]
    rw [← sq_eq_sq₀ (nonneg _ _) (nonneg _ _),cosine,cosine,length,length,eq]

theorem length_eq (f : (J → ℝ) → J → ℝ)
    (sym : ∀ v w, dot w (f v) = dot (f w) v)
    (inv : ∀ v, f (f v) = v) (a : J → ℝ) :
    mass (f a) univ = mass a univ := by
  rw [← dot_mass,sym,inv,dot_mass]

variable {R : Type} [Fintype R]
abbrev Lane (R : Type) := R × Bool
abbrev Vec (R : Type) := Lane R → ℝ

def half := Real.sqrt (1/2)
theorem half_sq : half^2 = 1/2 := Real.sq_sqrt (by norm_num)

def hadamard (a : Vec R) (p : Lane R) :=
  half*(a (p.1,false) + if p.2 then -a (p.1,true) else a (p.1,true))

theorem hadamard_sym (a b : Vec R) :
    dot b (hadamard a) = dot (hadamard b) a := by
  rw [dot,dot,Fintype.sum_prod_type,Fintype.sum_prod_type]
  refine sum_congr rfl fun i _ => ?_
  simp [hadamard]
  ring

omit [Fintype R] in
theorem hadamard_inv (a : Vec R) : hadamard (hadamard a) = a := by
  funext ⟨i,b⟩
  cases b <;> simp [hadamard] <;>
    first | linarith only [congrArg (· * a (i,false)) half_sq]
          | linarith only [congrArg (· * a (i,true)) half_sq]

def average (a : Vec R) := (∑ i, a (i,true)) / Fintype.card R

def diffuse (a : Vec R) (p : Lane R) :=
  if p.2 then 2*average a - a p else a p

theorem diffuse_sym (a b : Vec R) : dot b (diffuse a) = dot (diffuse b) a := by
  rw [dot,dot,Fintype.sum_prod_type,Fintype.sum_prod_type]
  simp only [Fintype.sum_bool,diffuse,ite_true,Bool.false_eq_true,ite_false,
    mul_sub,sub_mul,sum_add_distrib,sum_sub_distrib]
  rw [← sum_mul,← mul_sum]
  unfold average
  ring

theorem diffuse_inv [Nonempty R] (a : Vec R) : diffuse (diffuse a) = a := by
  have hp : (0:ℝ) < Fintype.card R := by exact_mod_cast Fintype.card_pos (α:=R)
  have e : average (diffuse a) = average a := by
    simp only [average,diffuse,ite_true,sum_sub_distrib,sum_const,card_univ,nsmul_eq_mul]
    field_simp
    ring
  funext p
  unfold diffuse
  split
  · have h : average (fun p => if p.2 then 2*average a - a p else a p) = average a := e
    rw [h]
    ring
  rfl

end Lower

end Knowing.SparseQueries
