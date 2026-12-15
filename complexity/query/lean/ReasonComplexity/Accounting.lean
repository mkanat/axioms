import ReasonComputer.Questions

/-! Counts for the ruler search, recursive Collection reduction,
and the exhaustive fresh-reader strategy. -/
namespace ReasonComplexity
open ReasonSpace.Paper ReasonSpace.Paper.FiniteSearch

variable {I : Type} [DecidableEq I]

theorem scan_charge (o : Op) (a b : I) (ne : a ≠ b) (xs : List I) :
    (scan o a b ne xs).bound =
      2 * (xs.filter fun i => decide (a ≠ i ∧ b ≠ i)).length := by
  induction xs with
  | nil => rfl
  | cons i xs ih =>
    rw [scan,List.filter_cons]
    by_cases h : a = i <;> by_cases g : b = i <;>
      simp [h,g,Tree.bound] at ih ⊢ <;> omega

theorem search_charge (o : Op) (a b : I) (ne : a ≠ b) (xs : List I)
    (once : xs.Nodup) (full : ∀ i, i ∈ xs) :
    (choose o a b xs).bound = 2 * (xs.length - 2) := by
  rw [choose,dite_eq_right ne,scan_charge]
  let keep := fun i => decide (a ≠ i ∧ b ≠ i)
  have e : (xs.filter keep).toFinset = (xs.toFinset.erase a).erase b := by
    ext i; simp [keep,ne_comm,and_assoc,and_left_comm,and_comm]
  have m : b ∈ xs.toFinset.erase a := by simp [ne.symm,full]
  rw [show (xs.filter keep).length = (xs.filter keep).toFinset.card from
    (List.toFinset_card_of_nodup (once.filter _)).symm,e,
    Finset.card_erase_of_mem m,Finset.card_erase_of_mem (List.mem_toFinset.mpr (full a)),
    List.toFinset_card_of_nodup once]
  omega

/-- A step of the reduction can reuse the answer, or make at most
one new individual. r counts reads, c counts creations. -/
inductive Reduction : ℕ → ℕ → ℕ → ℕ → Prop
  | stop (n) : Reduction n 0 0 0
  | join {n m r c q k} : q ≤ 2*(n-2) → k ≤ 1 → Reduction (n+k) m r c →
      Reduction n (m+1) (q+r) (k+c)

theorem reduction_bound {n m r c} (h : Reduction n m r c) (start : 2 ≤ n) :
    c ≤ m ∧ r ≤ 2*m*(n-2) + m*(m-1) := by
  induction h with
  | stop => simp
  | @join n m r c q k a b _ ih =>
    obtain ⟨u,v⟩ := ih (by omega)
    refine ⟨by omega,?_⟩
    have g : n+k-2 ≤ n-2+1 := by omega
    refine (Nat.add_le_add a (v.trans (Nat.add_le_add_right (Nat.mul_le_mul_left _ g) _))).trans ?_
    cases m with
    | zero => simp
    | succ i =>
      simp only [Nat.add_sub_cancel]
      exact le_of_eq (by ring)

/-- Number of individual ternary questions after identifying reversals. -/
def survey (n : ℕ) := 3 * n.choose 3

def fresh : ℕ → ℕ → ℕ
  | _, 0 => 0
  | n, k+1 => survey n + fresh (n+1) k

theorem fresh_total (n k : ℕ) :
    fresh n k + 3*n.choose 4 = 3*(n+k).choose 4 := by
  induction k generalizing n with
  | zero => simp [fresh]
  | succ k ih =>
    have h := ih (n+1)
    rw [Nat.add_right_comm n 1 k, Nat.choose_succ_succ n 3] at h
    rw [fresh,survey, ← Nat.add_assoc]
    change fresh (n+1) k + 3*(n.choose 3 + n.choose 4) = _ at h
    omega

theorem survey_growth (n : ℕ) :
    survey (n+1) = survey n + 3*n.choose 2 := by
  unfold survey
  rw [Nat.choose_succ_succ n 2]
  change 3 * (n.choose 2 + n.choose 3) = _
  ring

open ReasonComputation ReasonComputer
theorem reader_run {d e : Board} {w : Tape} {k : ℕ}
    (p : Pulses d k e) (h : Prints d w) :
    Fintype.card e.labels = Fintype.card d.labels + k ∧
      ∃ v, Prints e v ∧ v.length = w.length + k := by
  refine ⟨exact_size p,?_⟩
  induction p with
  | start => exact ⟨w,h,rfl⟩
  | next _ step ih =>
    obtain ⟨u,g,e⟩ := ih
    obtain ⟨a,_,_,f⟩ := one_pulse g step
    exact ⟨_,f,by simp [e,Nat.add_assoc]⟩

end ReasonComplexity
