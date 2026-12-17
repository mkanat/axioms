import ReasonProblem.FiniteRecord.Tests
import Mathlib.Basic.Real.Basic
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring
import Mathlib.Algebra.BigOperators.Group.Finset.Basic

/-! Real expressions with effective rational values. An algorithm supplies
two numerators and a positive denominator as natural numbers. -/
namespace ReasonProblem.FiniteRecord
open Classical
variable {X Y : Type} [Primcodable X] [Primcodable Y]

theorem plus {a b : X → ℕ} (h : Computable a) (k : Computable b) :
    Computable (fun x => a x + b x) := Primrec.nat_add.to_comp.comp h k

theorem times {a b : X → ℕ} (h : Computable a) (k : Computable b) :
    Computable (fun x => a x * b x) := Primrec.nat_mul.to_comp.comp h k

def Calc (f : X → ℝ) := ∃ a b d : X → ℕ, Computable a ∧ Computable b ∧ Computable d ∧
  (∀ x, 0 < d x) ∧ ∀ x, f x = ((a x:ℝ) - b x) / d x

namespace Calc
variable {f g : X → ℝ}

theorem change (h : Calc f) (e : ∀ x, f x = g x) : Calc g := (funext e : f = g) ▸ h

theorem comp {u : Y → X} (h : Calc f) (k : Computable u) : Calc fun y => f (u y) := by
  obtain ⟨a,b,d,l,r,t,p,e⟩ := h
  exact ⟨_,_,_,l.comp k,r.comp k,t.comp k,fun y => p _,fun y => e _⟩

theorem nat {a : X → ℕ} (h : Computable a) : Calc fun x => a x :=
  ⟨_,_,_,h,Computable.const 0,Computable.const 1,fun _ => Nat.one_pos,by simp⟩

theorem rat (q : ℚ) : Calc fun _ : X => (q:ℝ) := by
  refine ⟨_,_,_,Computable.const q.num.toNat,Computable.const (-q.num).toNat,
    Computable.const q.den,fun _ => q.den_pos,fun _ => ?_⟩
  rw [Rat.cast_def]
  exact congrArg (· / (q.den:ℝ)) (by exact_mod_cast (Int.toNat_sub_toNat_neg q.num).symm :
    (q.num:ℝ) = (q.num.toNat:ℝ) - (-q.num).toNat)

theorem zero : Calc fun _ : X => (0:ℝ) := by simpa using (rat (X := X) 0)
theorem one : Calc fun _ : X => (1:ℝ) := by simpa using (rat (X := X) 1)

theorem neg (h : Calc f) : Calc fun x => -f x := by
  obtain ⟨a,b,d,l,r,t,p,e⟩ := h
  refine ⟨_,_,_,r,l,t,p,fun x => ?_⟩
  dsimp only
  rw [e,← neg_div,neg_sub]

theorem add (h : Calc f) (k : Calc g) : Calc fun x => f x + g x := by
  obtain ⟨a,b,d,l,r,t,p,e⟩ := h
  obtain ⟨A,B,D,L,R,T,P,E⟩ := k
  refine ⟨_,_,_,plus (times l T) (times L t),plus (times r T) (times R t),
    times t T,fun x => Nat.mul_pos (p x) (P x),fun x => ?_⟩
  have hd : (d x:ℝ) ≠ 0 := by exact_mod_cast (p x).ne'
  have hD : (D x:ℝ) ≠ 0 := by exact_mod_cast (P x).ne'
  dsimp only
  rw [e,E]
  push_cast
  field_simp
  ring

theorem sub (h : Calc f) (k : Calc g) : Calc fun x => f x - g x := h.add k.neg

theorem mul (h : Calc f) (k : Calc g) : Calc fun x => f x * g x := by
  obtain ⟨a,b,d,l,r,t,p,e⟩ := h
  obtain ⟨A,B,D,L,R,T,P,E⟩ := k
  refine ⟨_,_,_,plus (times l L) (times r R),plus (times r L) (times l R),
    times t T,fun x => Nat.mul_pos (p x) (P x),fun x => ?_⟩
  dsimp only
  rw [e,E,div_mul_div_comm]
  push_cast
  ring

theorem div_nat (h : Calc f) {d : X → ℕ} (k : Computable d) (p : ∀ x, 0 < d x) :
    Calc fun x => f x / d x := by
  obtain ⟨a,b,u,l,r,t,P,e⟩ := h
  refine ⟨_,_,_,l,r,times t k,fun x => Nat.mul_pos (P x) (p x),fun x => ?_⟩
  simp only [e,div_div,Nat.cast_mul]

theorem sum {J : Type} (s : Finset J) {u : X → J → ℝ}
    (h : ∀ i, Calc fun x => u x i) : Calc fun x => ∑ i ∈ s, u x i := by
  induction s using Finset.induction_on with
  | empty => simpa using (zero (X := X))
  | insert i s out ih => simpa [out] using (h i).add ih

end Calc
end ReasonProblem.FiniteRecord

namespace ReasonProblem.FiniteRecord.Calc
open Classical
variable {X : Type} [Primcodable X] {f g : X → ℝ}

theorem pos (h : Calc f) : ComputablePred fun x => 0 < f x := by
  obtain ⟨a,b,d,l,r,_,p,e⟩ := h
  apply (relation Primrec.nat_lt r l).of_eq
  intro x
  have v : 0 < (d x:ℝ) := by exact_mod_cast p x
  rw [e,lt_div_iff₀ v,zero_mul,sub_pos,Nat.cast_lt]

theorem lt (h : Calc f) (k : Calc g) : ComputablePred fun x => f x < g x :=
  (k.sub h).pos.of_eq fun _ => sub_pos

theorem le (h : Calc f) (k : Calc g) : ComputablePred fun x => f x ≤ g x :=
  (k.lt h).not.of_eq fun _ => not_lt

theorem eq (h : Calc f) (k : Calc g) : ComputablePred fun x => f x = g x :=
  (both (h.le k) (k.le h)).of_eq fun _ => le_antisymm_iff.symm

theorem branch {P : X → Prop} (p : ComputablePred P) (h : Calc f) (k : Calc g) :
    Calc fun x => if P x then f x else g x := by
  obtain ⟨a,b,d,l,r,t,u,e⟩ := h
  obtain ⟨A,B,D,L,R,T,U,E⟩ := k
  refine ⟨_,_,_,choose p l L,choose p r R,choose p t T,?_,?_⟩
  · intro x
    by_cases y : P x <;> simp [y,u,U]
  intro x
  by_cases y : P x <;> simp [y,e,E]

theorem absolute (h : Calc f) : Calc fun x => |f x| :=
  (branch (zero.le h) h h.neg).change fun x => by
    by_cases p : 0 ≤ f x
    · simp [p,abs_of_nonneg p]
    simp [p,abs_of_neg (lt_of_not_ge p)]

theorem has_rational (h : Calc f) (x : X) : ∃ a : ℚ, f x = (a:ℝ) := by
  obtain ⟨a,b,d,_,_,_,_,e⟩ := h
  exact ⟨((a x:ℚ)-b x)/d x,by simpa using e x⟩

end ReasonProblem.FiniteRecord.Calc
