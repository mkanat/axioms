import Knowing.MoveMarks

/-! # Counting failures of an arbitrary adaptive classical prediction -/

noncomputable section
namespace Knowing.SparseQueries
open Finset
open scoped Classical

namespace Lower

variable {R C : Type} [Fintype R] [DecidableEq R] [Fintype C] [DecidableEq C]
    {m k : ℕ}

/-- Weight each old failure m^k times and an old-to-new match once. -/
def multiplicity (m k : ℕ) (x : R → C) (y : R → Option C) : ℕ :=
  if (hits y).card = k then
    if moved x (hits y) = y then 1 else 0
  else if old x = y then m^k else 0

theorem single_column (y : R → Option C) (room : m ≤ Fintype.card C) :
    (∑ x, multiplicity m k x y) ≤ Fintype.card C^k := by
  by_cases count : (hits y).card = k
  · let s := univ.filter fun x => moved x (hits y) = y
    have size := ways y s (fun _ h => (mem_filter.mp h).2)
    rw [count] at size
    simp only [multiplicity,count,ite_true,← sum_filter,sum_const,smul_eq_mul,mul_one]
    exact size
  let s := univ.filter fun x => old x = y
  have one : s.card ≤ 1 := by
    apply card_le_one.mpr
    intro x hx z hz
    have e := (mem_filter.mp hx).2.trans (mem_filter.mp hz).2.symm
    funext i
    exact Option.some.inj (congrFun e i)
  simp only [multiplicity,count,ite_false,← sum_filter,sum_const,smul_eq_mul]
  exact (Nat.mul_le_mul_right _ one).trans (by rw [one_mul]; exact Nat.pow_le_pow_left room k)

omit [Fintype C] in
theorem single_row (x : R → C) (U : Finset R) (E : Finset (R → Option C))
    (hk : 1 ≤ k) (room : k*m ≤ U.card)
    (flip : old x ∉ E → ∀ S ⊆ U, S.card = k → moved x S ∈ E) :
    m^k ≤ ∑ y ∈ E, multiplicity m k x y := by
  by_cases bad : old x ∈ E
  · have c : 0 ≠ k := by omega
    exact le_trans (le_of_eq (by simp [multiplicity,hits_old,c]))
      (single_le_sum (f:=multiplicity m k x) (fun _ _ => Nat.zero_le _) bad)
  let s := E.filter fun y => multiplicity m k x y = 1
  have size : m^k ≤ s.card := by
    apply many x U room
    intro S sub sc
    refine mem_filter.mpr ⟨flip bad S sub sc,?_⟩
    simp [multiplicity,hits_moved,sc]
  refine size.trans ?_
  calc
    _ = ∑ _y ∈ s, 1 := by simp
    _ = ∑ y ∈ s, multiplicity m k x y :=
      sum_congr rfl fun _ h => (mem_filter.mp h).2.symm
    _ ≤ _ := sum_le_sum_of_subset (filter_subset _ _)

/-- U x may depend on the entire old table. The theorem needs only
that any change in those rows preserves the simulator's output. -/
theorem count {A : Type} (out : (R → Option C) → A)
    (good : (R → Option C) → A → Prop) (U : (R → C) → Finset R)
    (hk : 1 ≤ k) (room : m ≤ Fintype.card C)
    (manyRows : ∀ x, k*m ≤ (U x).card)
    (unchanged : ∀ x S, S ⊆ U x → out (moved x S) = out (old x))
    (different : ∀ x S, S.card = k → ∀ y, good (old x) y → ¬good (moved x S) y) :
    Fintype.card C^Fintype.card R * m^k ≤
      (univ.filter fun x => ¬good x (out x)).card * Fintype.card C^k := by
  let E := univ.filter fun x => ¬good x (out x)
  have flip (x : R → C) (ok : old x ∉ E) (S : Finset R)
      (sub : S ⊆ U x) (sc : S.card = k) : moved x S ∈ E := by
    simp [E] at ok
    exact mem_filter.mpr ⟨mem_univ _,by rw [unchanged x S sub]; exact different x S sc _ ok⟩
  calc
    _ = ∑ _x : R → C, m^k := by simp
    _ ≤ ∑ x, ∑ y ∈ E, multiplicity m k x y :=
      sum_le_sum fun x _ => single_row x (U x) E hk (manyRows x) (flip x)
    _ ≤ ∑ _y ∈ E, Fintype.card C^k := by
      rw [sum_comm]
      exact sum_le_sum fun y _ => single_column y room
    _ = _ := by simp [E]

end Lower

end Knowing.SparseQueries
