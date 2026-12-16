import Knowing.PatternBase
import CslibFrontier.Foundations.Data.BitString.ZModTwo
import Mathlib.FieldTheory.Finite.GaloisField
import Mathlib.FieldTheory.Minpoly.Finite
import Mathlib.RingTheory.PowerBasis

/-!
# Binary recurrence rows and finite-field evaluation

A feedback word of k bits defines a k by k binary matrix. For each
element a of a field of order 2^k there is a feedback word such that
the j-th row vector in the sequence represents a^j. No basis search
or arithmetic in the extension field is required of the machine.
-/

noncomputable section
namespace Knowing.Feedback
open Fast Batch Matrix Finset Polynomial
open scoped Classical

abbrev Square (k : ℕ) := Matrix (Fin k) (Fin k) Bool

variable {k : ℕ}

def shift (p : Masks k) : Square k := Matrix.of fun i j =>
  if i.val+1 < k then decide (j.val = i.val+1) else p j

def initial (k : ℕ) : Masks k := fun i => decide (i.val = 0)

def row (p : Masks k) (j : ℕ) := initial k ᵥ* (shift p ^ j)

section
variable {F : Type} [CommRing F] [Algebra (ZMod 2) F]

def liftBit (F : Type) [CommRing F] [Algebra (ZMod 2) F] : Bool →+* F :=
  (algebraMap (ZMod 2) F).comp Cslib.BitString.bitEquiv.symm.toRingHom

def evaluate (a : F) : Masks k →+ F where
  toFun b := ∑ i, liftBit F (b i) * a^i.val
  map_zero' := by simp
  map_add' b c := by simp [add_mul,sum_add_distrib]

theorem evaluate_initial (a : F) (hk : 0 < k) : evaluate a (initial k) = 1 := by
  change ∑ j : Fin k, liftBit F (initial k j) * a^j.val = 1
  rw [sum_eq_single_of_mem ⟨0,hk⟩ (mem_univ _)]
  · simp [initial,← Bool.one_eq_true]
  intro j _ ne
  have off : j.val ≠ 0 := fun h => ne (Fin.ext h)
  simp [initial,off,← Bool.zero_eq_false]

theorem evaluate_shift (a : F) (p : Masks k) (feedback : evaluate a p = a^k) (i : Fin k) :
    evaluate a (shift p i) = a^i.val*a := by
  rw [← pow_succ]
  by_cases next : i.val+1 < k
  · change ∑ j, liftBit F (shift p i j) * a^j.val = a^(i.val+1)
    rw [sum_eq_single_of_mem ⟨i.val+1,next⟩ (mem_univ _)]
    · simp [shift,next,← Bool.one_eq_true]
    intro j _ ne
    have off : j.val ≠ i.val+1 := fun h => ne (Fin.ext h)
    simp [shift,next,off,← Bool.zero_eq_false]
  have eq : shift p i = p := funext fun j => by simp [shift,next]
  rw [eq,show i.val+1=k by omega,feedback]

theorem evaluate_step (a : F) (p : Masks k) (feedback : evaluate a p = a^k) (b : Masks k) :
    evaluate a (b ᵥ* shift p) = evaluate a b * a := by
  change ∑ j, liftBit F (∑ i, b i * shift p i j) * a^j.val =
    (∑ i, liftBit F (b i) * a^i.val) * a
  simp only [map_sum,map_mul,sum_mul]
  rw [sum_comm]
  apply sum_congr rfl
  intro i _
  simpa only [evaluate,AddMonoidHom.coe_mk,ZeroHom.coe_mk,mul_sum,mul_assoc] using
    congrArg (liftBit F (b i) * ·) (evaluate_shift a p feedback i)

theorem evaluate_row (a : F) (p : Masks k) (feedback : evaluate a p = a^k)
    (hk : 0 < k) (j : ℕ) : evaluate a (row p j) = a^j := by
  induction j with
  | zero => simpa [row] using evaluate_initial a hk
  | succ j ih =>
    rw [row,pow_succ,← vecMul_vecMul,evaluate_step a p feedback,← row,ih,pow_succ]

end

section
variable {F : Type} [Field F] [Algebra (ZMod 2) F]

theorem exists_feedback [FiniteDimensional (ZMod 2) F] (a : F)
    (small : Module.finrank (ZMod 2) F ≤ k) :
    ∃ p : Masks k, evaluate a p = a^k := by
  have int := IsIntegral.of_finite (ZMod 2) a
  have deg := (minpoly.natDegree_le (A:=ZMod 2) a).trans small
  have mem : a^k ∈ Submodule.span (ZMod 2) (Set.range fun j : Fin k => a^j.val) := by
    refine Submodule.span_mono ?_ (int.mem_span_pow ⟨X^k,by simp⟩)
    rintro _ ⟨i,rfl⟩
    exact ⟨⟨i.val,i.isLt.trans_le deg⟩,rfl⟩
  obtain ⟨c,eq⟩ := (Submodule.mem_span_range_iff_exists_fun _).mp mem
  refine ⟨fun i => Cslib.BitString.bitEquiv (c i),?_⟩
  change ∑ i, liftBit F (Cslib.BitString.bitEquiv (c i)) * a^i.val = _
  simpa [liftBit,Algebra.smul_def] using eq

end
end Knowing.Feedback
