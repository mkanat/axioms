import ReasonProblem.Storage.Question

/-! Reading a supplied participant without opening it. The trial is the
part of the inscription already read. On a strict reply, append the
corresponding mark. On a tie, return the trial. -/
namespace ReasonProblem.Inscription
open ReasonSpace ReasonSpace.Paper
variable {I : Type} {a b c : I}

theorem prefix_order (ab : a ≠ b) (p x y : List Bool) :
    share a b (p ++ x) < share a b (p ++ y) ↔ share a b x < share a b y := by
  induction p with
  | nil => exact Iff.rfl
  | cons i p h =>
    rw [List.cons_append,List.cons_append,← h]
    cases i
    · rw [low ab,low ab]
      exact div_lt_div_iff_of_pos_right (by norm_num)
    · rw [high,high]
      rw [div_lt_div_iff_of_pos_right (by norm_num : (0:ℝ) < 2),add_lt_add_iff_left]

variable [Fintype I] (s : Laws I)

def Reply (a b c : I) (u : W I) (p : List Bool) (out : Option Bool) :=
  let v := weights (spell a b p)
  Permitted a b c u v ∧
    match out with
    | none => Left s a b c u v ∧ Right s a b c u v
    | some false => Left s a b c u v ∧ ¬ Right s a b c u v
    | some true => Right s a b c u v ∧ ¬ Left s a b c u v

theorem exclusive {u : W I} {p : List Bool} {i j : Option Bool}
    (l : Reply s a b c u p i) (r : Reply s a b c u p j) : i = j := by
  obtain _|(_|_) := i <;> obtain _|(_|_) := j <;> unfold Reply at l r <;> tauto

theorem finish (ab : a ≠ b) (ac : a ≠ c) (bc : b ≠ c) (p : List Bool) :
    Reply s a b c (weights (spell a b p)) p none := by
  obtain ⟨l,r⟩ := compare s ab ac bc p p
  exact ⟨permitted ab ac bc _ _,l.mpr le_rfl,r.mpr le_rfl⟩

theorem advance (ab : a ≠ b) (ac : a ≠ c) (bc : b ≠ c) (p : List Bool)
    (i : Bool) (tail : List Bool) :
    Reply s a b c (weights (spell a b (p ++ i :: tail))) p (some i) := by
  refine ⟨permitted ab ac bc _ _,?_⟩
  obtain ⟨l,r⟩ := compare s ab ac bc (p ++ i :: tail) p
  have low : share a b (p ++ false :: tail) < share a b p := by
    simpa using (prefix_order ab p _ _).mpr (halves ab tail).1
  have high : share a b p < share a b (p ++ true :: tail) := by
    simpa using (prefix_order ab p _ _).mpr (halves ab tail).2
  cases i
  · exact ⟨l.mpr low.le,fun h => low.not_ge (r.mp h)⟩
  · exact ⟨r.mpr high.le,fun h => high.not_ge (l.mp h)⟩

/-- The fixed procedure sees only u and the current trial, never the
list that witnesses the input promise. -/
inductive Read (s : Laws I) (a b c : I) (u : W I) : List Bool → List Bool → Prop where
  | stop : Reply s a b c u p none → Read s a b c u p p
  | more {i : Bool} : Reply s a b c u p (some i) →
      Read s a b c u (p ++ [i]) out → Read s a b c u p out

theorem finishes (ab : a ≠ b) (ac : a ≠ c) (bc : b ≠ c) (p w : List Bool) :
    Read s a b c (weights (spell a b (p ++ w))) p (p ++ w) := by
  induction w generalizing p with
  | nil => rw [List.append_nil]; exact .stop (finish s ab ac bc _)
  | cons i w go =>
    exact .more (advance s ab ac bc p i w) (by simpa using go (p ++ [i]))

theorem deterministic {u : W I} {p x y : List Bool}
    (l : Read s a b c u p x) (r : Read s a b c u p y) : x = y := by
  induction l with
  | stop t =>
    cases r with
    | stop => rfl
    | more b => cases exclusive s t b
  | more t _ ih =>
    cases r with
    | stop b => cases exclusive s t b
    | more b h =>
      cases Option.some.inj (exclusive s t b)
      exact ih h

theorem read_iff (ab : a ≠ b) (ac : a ≠ c) (bc : b ≠ c) (w z : List Bool) :
    Read s a b c (weights (spell a b w)) [] z ↔ z = w := by
  have f : Read s a b c (weights (spell a b w)) [] w := finishes s ab ac bc [] w
  exact ⟨fun r => deterministic s r f,fun e => e.symm ▸ f⟩

end ReasonProblem.Inscription

namespace ReasonProblem.Inscription
open ReasonSpace ReasonSpace.Paper
variable {I : Type} [Fintype I] (s : Laws I) {a b c : I} {u : W I}

/-- Charge one ternary Similarity question for each reply including a tie. -/
inductive Cost (s : Laws I) (a b c : I) (u : W I) :
    List Bool → List Bool → ℕ → Prop where
  | stop : Reply s a b c u p none → Cost s a b c u p p 1
  | more : Reply s a b c u p (some i) →
      Cost s a b c u (p ++ [i]) z n → Cost s a b c u p z (n+1)

theorem exact_cost (p z : List Bool) (n : ℕ) :
    Cost s a b c u p z n ↔ Read s a b c u p z ∧ p.length + n = z.length + 1 := by
  constructor
  · intro k
    induction k with
    | stop h => exact ⟨.stop h,rfl⟩
    | more h _ ih =>
      obtain ⟨r,e⟩ := ih
      simp only [List.length_append,List.length_singleton] at e
      exact ⟨.more h r,by omega⟩
  rintro ⟨r,e⟩
  induction r generalizing n with
  | stop h =>
    have : n = 1 := by omega
    subst n
    exact .stop h
  | more h tail ih =>
    have bound {w z : List Bool} (r : Read s a b c u w z) : w.length ≤ z.length := by
      induction r with
      | stop => exact le_rfl
      | more _ _ f => simp at f; omega
    have lt := bound tail
    cases n with
    | zero => simp at lt; omega
    | succ n =>
      exact .more h (ih n (by simp only [List.length_append,List.length_singleton]; omega))

theorem initial_cost (ab : a ≠ b) (ac : a ≠ c) (bc : b ≠ c) (w z : List Bool) (n : ℕ) :
    Cost s a b c (weights (spell a b w)) [] z n ↔ z = w ∧ n = w.length + 1 := by
  rw [exact_cost,read_iff s ab ac bc,List.length_nil,Nat.zero_add]
  constructor <;> rintro ⟨rfl,k⟩ <;> exact ⟨rfl,k⟩

end ReasonProblem.Inscription
