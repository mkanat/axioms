import Knowing.CommonTuple
import Knowing.Prune

/-! # Two identical tuples or one linear dependence can exclude a column -/

noncomputable section
namespace Knowing.RowSearch
open Finset
open scoped Classical

variable {I V K : Type}

def target (x : I → Bool) : Option I → Bool
  | none => 0
  | some i => x i

def rhs (g : (I → Bool) → Bool) (y : Option I) (x : I → Bool) := g x + target x y

theorem somewhere (g : (I → Bool) → Bool) {x z : I → Bool} (ne : x ≠ z) :
    ∃ y, rhs g y x ≠ rhs g y z := by
  by_contra! eq
  have e : g x = g z := by simpa [rhs,target] using eq none
  apply ne
  funext i
  simpa [rhs,target,e] using eq (some i)

theorem two_rows [Fintype I] [Fintype K] (a : (I → Bool) → K)
    (g : (I → Bool) → Bool) (size : Fintype.card K < 2^Fintype.card I) :
    ∃ y x z, a x = a z ∧ rhs g y x ≠ rhs g y z := by
  by_contra! ok
  have inj : Function.Injective a := by
    intro x z eq
    by_contra bad
    obtain ⟨y,d⟩ := somewhere g bad
    exact d (ok y x z eq)
  have le := Fintype.card_le_of_injective a inj
  rw [Fintype.card_fun,Fintype.card_bool] at le
  exact size.not_ge le

variable [Fintype I] [Fintype V]

def combination (M : I → V → Bool) (h : I → Bool) (v : V) := ∑ i, h i * M i v

/-- The dependence may use rows any number of times modulo two. -/
theorem dependence (M : I → V → Bool) (room : Fintype.card V < Fintype.card I) :
    ∃ h, (∀ v, combination M h v = 0) ∧ ∃ i, h i ≠ 0 := by
  have ninj : ¬Function.Injective (combination M) := by
    intro inj
    have le := Fintype.card_le_of_injective _ inj
    simp only [Fintype.card_fun,Fintype.card_bool] at le
    exact (Nat.pow_lt_pow_right (by decide : 1 < 2) room).not_ge le
  unfold Function.Injective at ninj
  push Not at ninj
  obtain ⟨a,b,eq,ne⟩ := ninj
  refine ⟨fun i => a i - b i,fun v => ?_,?_⟩
  · simp only [combination,sub_mul,sum_sub_distrib]
    exact sub_eq_zero.mpr (congrFun eq v)
  · by_contra! h
    exact ne (funext fun i => sub_eq_zero.mp (h i))

def basis (i : I) : I → Bool := fun j => if i=j then 1 else 0

theorem witness (M : I → V → Bool) (g : (I → Bool) → Bool)
    (room : Fintype.card V < Fintype.card I) :
    ∃ y h, (∀ v, combination M h v = 0) ∧
      (∑ i, h i * rhs g y (basis i)) ≠ 0 := by
  obtain ⟨h,zero,j,pos⟩ := dependence M room
  by_cases nz : (∑ i, h i * g (basis i)) = 0
  · refine ⟨some j,h,zero,?_⟩
    simp [rhs,target,basis,mul_add,sum_add_distrib,nz,pos]
  · refine ⟨none,h,zero,?_⟩
    simpa [rhs,target] using nz

theorem invalid (M : I → V → Bool) (b h : I → Bool)
    (cancel : ∀ v, combination M h v = 0) (odd : (∑ i, h i * b i) ≠ 0) :
    ¬∃ s : V → Bool, ∀ i, (∑ v, M i v * s v) = b i := by
  rintro ⟨s,ok⟩
  apply odd
  calc
    _ = ∑ i, ∑ v, h i * M i v * s v := by
      apply sum_congr rfl
      intro i _
      rw [← ok i,mul_sum]
      simp only [mul_assoc]
    _ = ∑ v, combination M h v * s v := by rw [sum_comm]; simp only [combination,sum_mul]
    _ = 0 := by simp [cancel]

end Knowing.RowSearch
