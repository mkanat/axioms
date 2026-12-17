import Knowing.JoinedLines

/-! # An explicit short proof from opposite parity requirements on identical cells -/

noncomputable section
namespace Knowing.RowSearch
open Finset
open scoped Classical

variable {X V : Type} {S : X → Finset V} {b : X → Bool} {x y : X} {U : Finset X}

def extend (W : Finset V) (p : V → Bool) (v : V) (c : Bool) : Clause V :=
  ⟨insert v W,Function.update p v c⟩

theorem pivot (W : Finset V) (p : V → Bool) (v : V) (z : V → Bool)
    (left : (extend W p v false).holds z) (right : (extend W p v true).holds z) :
    (Clause.mk W p).holds z := by
  have good : (extend W p v (z v)).holds z := by cases z v <;> assumption
  obtain ⟨i,m,diff⟩ := good
  by_cases e : i = v
  · simp [extend,e] at diff
  have mem := (mem_insert.mp m).resolve_left e
  exact ⟨i,mem,by simpa [extend,e] using diff⟩

theorem wrong_pattern {p : V → Bool} (member : x ∈ U) (bad : (∑ v ∈ S x, p v) ≠ b x) :
    derived S b U 1 ⟨S x,p⟩ := by
  apply stated member
  intro z sat
  by_contra h
  apply bad
  exact (sum_congr rfl fun i m => show p i = z i from
    (not_ne_iff.mp fun e => h ⟨i,m,e⟩).symm).trans (sat _ (mem_singleton_self _))

theorem branch_proof (mx : x ∈ U) (my : y ∈ U) (same : S x = S y)
    (diff : b x ≠ b y) (R W : Finset V) (all : R ∪ W = S x) (apart : Disjoint R W)
    (p : V → Bool) :
    derived S b U (2^(R.card+1)-1) ⟨W,p⟩ := by
  induction R using Finset.induction_on generalizing W p with
  | empty =>
    rw [empty_union] at all
    subst W
    by_cases eq : (∑ v ∈ S x, p v) = b x
    · rw [same]
      apply wrong_pattern my
      rw [← same,eq]
      exact diff
    exact wrong_pattern mx eq
  | @insert v R fresh ih =>
    have sub : R ∪ insert v W = S x := by rw [union_insert,← insert_union,all]
    have dis : Disjoint R (insert v W) := by
      rw [disjoint_insert_right]
      exact ⟨fresh,disjoint_of_subset_left (subset_insert ..) apart⟩
    have draw (c : Bool) : derived S b U (2^(R.card+1)-1) (extend W p v c) :=
      ih _ sub dis _
    have n := join (draw false) (draw true) (pivot W p v)
    have count : 2^((insert v R).card+1)-1 = 2^(R.card+1)-1 + (2^(R.card+1)-1) + 1 := by
      rw [card_insert_of_notMem fresh,pow_succ]
      have pos : 0 < 2^(R.card+1) := by positivity
      omega
    rw [count]
    exact n

theorem opposite (same : S x = S y) (diff : b x ≠ b y) (pos : 0 < (S x).card) :
    refutes S b (2^((S x).card+1)-1) := by
  let D := ({x,y} : Finset X)
  obtain ⟨f,valid,i,last⟩ := branch_proof (show x ∈ D from by simp [D])
    (show y ∈ D from by simp [D]) same diff (S x) ∅ (by simp) (by simp) (fun _ => false)
  refine ⟨D,?_,f,valid,i,by rw [last]⟩
  have bound : D.card ≤ 2 := (card_insert_le x {y}).trans (by simp)
  have enough := Nat.pow_le_pow_right (by decide : 0 < 2)
    (show 2 ≤ (S x).card+1 by omega)
  omega

end Knowing.RowSearch
