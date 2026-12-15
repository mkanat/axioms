import ReasonComputer.Reader
import Mathlib.Data.List.ProdSigma

/-! A finite expansion of the choice on a fixed stock. There are no
callbacks in a tree. An internal node asks one legal individual question.
A leaf designates two old individuals or requests a stop. -/
namespace ReasonComputer

inductive Questions (I : Type) where
  | done (answer : Option (I × I))
  | ask (i j k : I) (ij : i ≠ j) (ik : i ≠ k) (jk : j ≠ k)
      (yes no : Questions I)

namespace Questions
variable {I : Type}

def run (q : I → I → I → Bool) : Questions I → Option (I × I)
  | .done a => a
  | .ask i j k _ _ _ y n => if q i j k then run q y else run q n

def depth : Questions I → Nat
  | .done _ => 0
  | .ask _ _ _ _ _ _ y n => max (depth y) (depth n) + 1

/-- Two answer tables can disagree arbitrarily on repeated slots.
The execution of *any* such tree is unchanged. No equality oracle is needed. -/
theorem run_congr {q q' : I → I → I → Bool}
    (agree : ∀ i j k, i ≠ j → i ≠ k → j ≠ k → q i j k = q' i j k)
    (t : Questions I) : run q t = run q' t := by
  induction t with
  | done => rfl
  | ask i j k ij ik jk _ _ y n => simp only [run,agree i j k ij ik jk,y,n]

abbrev Triple (I : Type) := I × I × I
variable [DecidableEq I]

/-- Fill all branches before any answers are supplied. Repetition in a template
is known from the stock slots while building the tree. -/
def expand (stock : List I) : List (Triple I) → (Triple I → Bool) → Questions I
  | [], a => .done (move (fun i j k => a (i,j,k)) stock)
  | (i,j,k) :: ts, a =>
    let branch := fun b => expand stock ts (Function.update a (i,j,k) b)
    if ij : i = j then branch true else
    if jk : j = k then branch true else
    if ik : i = k then branch false else
    .ask i j k ij ik jk (branch true) (branch false)

theorem bound (stock : List I) (ts : List (Triple I)) (a : Triple I → Bool) :
    depth (expand stock ts a) ≤ ts.length := by
  induction ts generalizing a with
  | nil => exact le_rfl
  | cons t ts ih =>
    rcases t with ⟨i,j,k⟩
    rw [expand,List.length_cons]
    dsimp only
    split_ifs
    · exact Nat.le_succ_of_le (ih _)
    · exact Nat.le_succ_of_le (ih _)
    · exact Nat.le_succ_of_le (ih _)
    · exact Nat.succ_le_succ (max_le (ih _) (ih _))

def tests (xs : List I) : List (Triple I) := xs ×ˢ (xs ×ˢ xs)
def tree (xs : List I) := expand xs (tests xs) (fun _ => false)

theorem tree_bound (xs : List I) : depth (tree xs) ≤ xs.length ^ 3 := by
  refine (bound xs (tests xs) _).trans ?_
  simp [tests,List.length_product,pow_succ,mul_assoc]

open ReasonComputation ReasonSpace.Paper.Display
variable {d : Board} [DecidableEq d.labels]
  (q : d.labels → d.labels → d.labels → Bool)
  (truth : ∀ i j k, q i j k = true ↔ sees d i j k)

include truth

theorem expand_correct (stock : List d.labels) (ts : List (Triple d.labels))
    (a : Triple d.labels → Bool) (h : ∀ i j k, (i,j,k) ∉ ts → a (i,j,k) = q i j k) :
    run q (expand stock ts a) = move q stock := by
  induction ts generalizing a with
  | nil =>
    have eq : (fun i j k => a (i,j,k)) = q := by
      funext i j k
      exact h i j k (by simp)
    rw [expand,run,eq]
  | cons t ts ih =>
    rcases t with ⟨i,j,k⟩
    have step (b : Bool) (e : b = q i j k) :
        run q (expand stock ts (Function.update a (i,j,k) b)) = move q stock := by
      apply ih
      intro x y z out
      by_cases eq : (x,y,z) = (i,j,k)
      · simp only [Prod.mk.injEq] at eq
        obtain ⟨rfl,rfl,rfl⟩ := eq
        simpa using e
      · simp only [Function.update,eq,↓reduceDIte]
        exact h x y z (by simp [eq,out])
    rw [expand]
    dsimp only
    split_ifs with ij jk ik
    · apply step
      symm
      exact (truth ..).mpr (by simp [sees,comparePoints,ij])
    · apply step
      symm
      exact (truth ..).mpr (by simp [sees,comparePoints,jk])
    · apply step
      have no : ¬ q i j k = true := by rw [truth]; simp [sees,comparePoints,ik,Ne.symm jk,jk]
      exact (Bool.eq_false_iff.mpr no).symm
    · rw [run]
      cases m : q i j k <;> simp [step _ m.symm]

theorem tree_correct {stock : List d.labels} (full : ∀ i, i ∈ stock) :
    run q (tree stock) = move q stock := by
  apply expand_correct q truth
  simp [tests,full]

theorem legal_choice {stock : List d.labels} (full : ∀ i, i ∈ stock) (once : stock.Nodup)
    {w : Tape} (h : Prints d w) :
    (∀ i j, run q (tree stock) = some (i,j) ↔ Choose d i j) ∧
    (run q (tree stock) = none ↔ Stop d (read w)) := by
  rw [tree_correct q truth full]
  exact ⟨move_correct q truth full once h,stop_correct q truth full once h⟩

omit truth in
/-- A caller supplies answers only on legal triples. The completed table
exists solely for applying the reader correctness theorem. -/
theorem legal_choice_distinct {stock : List d.labels} (full : ∀ i, i ∈ stock)
    (once : stock.Nodup) {w : Tape} (h : Prints d w)
    (correct : ∀ i j k, i ≠ j → i ≠ k → j ≠ k → (q i j k = true ↔ sees d i j k)) :
    (∀ i j, run q (tree stock) = some (i,j) ↔ Choose d i j) ∧
    (run q (tree stock) = none ↔ Stop d (read w)) := by
  classical
  let all := fun i j k => decide (sees d i j k)
  have spec : ∀ i j k, all i j k = true ↔ sees d i j k := by simp [all]
  have agree : ∀ i j k, i ≠ j → i ≠ k → j ≠ k → q i j k = all i j k := by
    intro i j k ij ik jk
    exact Bool.eq_iff_iff.mpr ((correct i j k ij ik jk).trans (spec ..).symm)
  simp only [run_congr agree]
  exact legal_choice all spec full once h

end Questions
end ReasonComputer
