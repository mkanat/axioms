import ReasonProof.Solver
import ReasonProof.Switch

namespace ReasonProof.Switch
open ReasonSpace.Paper ReasonProblem.Structural Reuse Table

def row (a b : Bool) : Row Bool := fun c => if c then b else a

def swapTable : Input Bool where
  bases := [row true true]
  edges := [(row true true, row true true), (row true false, row false true),
    (row false true, row true false), (row false false, row false false)]

def unitRow (a : Bool) : Row Unit := fun _ => a

def oneTable : Input Unit where
  bases := [unitRow true]
  edges := [(unitRow true, unitRow true), (unitRow true, unitRow false),
      (unitRow false, unitRow true), (unitRow false, unitRow false)]

theorem both_no : ∃ x : State, ¬ goal x ∧ ¬ goal (swap x) := by
  have a : Ask (atom (0 : Fin 3)) (atom 1) (atom 2) := ask_atoms (by decide) (by decide) (by decide)
  have b : Ask (atom (1 : Fin 3)) (atom 0) (atom 2) := ask_atoms (by decide) (by decide) (by decide)
  let p : Fin 3 → ℝ := ![0, 3, 1]
  have pi : Function.Injective p := by
    intro i j h
    fin_cases i <;> fin_cases j <;> norm_num [p] at *
  refine ⟨(ofDrawing p pi, false), fun h => ?_, fun h => ?_⟩
  · have wrong := ((converse p pi).favors a).mp h
    norm_num [mark_atom, p, Real.dist_eq] at wrong
  have wrong := ((converse p pi).favors b).mp h
  norm_num [mark_atom, p, Real.dist_eq] at wrong

theorem all_cases (a b : Bool) :
    ∃ x, (a = true ↔ goal x) ∧ (b = true ↔ goal (swap x)) := by
  obtain ⟨x, u, v⟩ := states.1
  obtain ⟨y, l, r⟩ := states.2
  obtain ⟨z, d, e⟩ := both_no
  cases a <;> cases b
  · exact ⟨z, by simp [d], by simp [e]⟩
  · exact ⟨swap y, by simp [r], by simp [twice, l]⟩
  · exact ⟨y, by simp [l], by simp [r]⟩
  · exact ⟨x, by simp [u], by simp [v]⟩

theorem reads_two {a b : Bool} {x : State}
    (u : a = true ↔ goal x) (v : b = true ↔ goal (swap x)) :
    reads two (row a b) x := by
  intro c
  cases c
  · exact u
  · exact v

theorem row_sound (a b : Bool) :
    ∃ x y, step x y ∧ reads two (row a b) x ∧ reads two (row b a) y := by
  obtain ⟨x, h, k⟩ := all_cases a b
  exact ⟨x, swap x, rfl, reads_two h k, reads_two k (by rw [twice]; exact h)⟩

theorem exact_table : Exact start step two swapTable := by
  constructor
  · intro t h
    have e : t = row true true := List.mem_singleton.mp h
    obtain ⟨x, initial⟩ := states.1
    exact ⟨x, initial, e.symm ▸ reads_two (iff_of_true rfl initial.1) (iff_of_true rfl initial.2)⟩
  · exact fun _ h => ⟨_, .head _, reads_two (iff_of_true rfl h.1) (iff_of_true rfl h.2)⟩
  · intro p hp
    simp only [swapTable, List.mem_cons, List.not_mem_nil, or_false] at hp
    rcases hp with rfl|rfl|rfl|rfl
    · exact row_sound true true
    · exact row_sound true false
    · exact row_sound false true
    exact row_sound false false
  · intro x y s
    change y = swap x at s
    subst y
    classical
    let a := decide (goal x)
    let b := decide (goal (swap x))
    have h : a = true ↔ goal x := decide_eq_true_iff
    have k : b = true ↔ goal (swap x) := decide_eq_true_iff
    refine ⟨(row a b, row b a), ?_, reads_two h k, reads_two k (by rw [twice]; exact h)⟩
    have covers (i j : Bool) : (row i j, row j i) ∈ swapTable.edges := by
      cases i <;> cases j <;> simp [swapTable]
    exact covers a b

theorem single_sound (a b : Bool) :
    ∃ x y, step x y ∧ reads one (unitRow a) x ∧ reads one (unitRow b) y := by
  obtain ⟨x, h, k⟩ := all_cases a b
  exact ⟨x, swap x, rfl, fun _ => h, fun _ => k⟩

theorem exact_one : Exact start step one oneTable := by
  constructor
  · intro t h
    have e : t = unitRow true := List.mem_singleton.mp h
    obtain ⟨x, initial⟩ := states.1
    exact ⟨x, initial, fun _ => by rw [e]; exact iff_of_true rfl initial.1⟩
  · exact fun _ h => ⟨_, .head _, fun _ => iff_of_true rfl h.1⟩
  · intro p hp
    simp only [oneTable, List.mem_cons, List.not_mem_nil, or_false] at hp
    rcases hp with rfl|rfl|rfl|rfl
    · exact single_sound true true
    · exact single_sound true false
    · exact single_sound false true
    exact single_sound false false
  · intro x y _
    classical
    let a := decide (goal x)
    let b := decide (goal y)
    refine ⟨(unitRow a, unitRow b), ?_, fun _ => decide_eq_true_iff, fun _ => decide_eq_true_iff⟩
    have covers (i j : Bool) : (unitRow i, unitRow j) ∈ oneTable.edges := by
      cases i <;> cases j <;> simp [oneTable]
    exact covers a b

theorem result :
    Table.solve swapTable [false, true] = [false, true] ∧
    Table.solve oneTable [()] = [] := by decide

theorem audit :
    (∃ K, Stable start step two K ∧ Below (Satisfies two K) goal) ∧
    ¬ (∃ K, Stable start step one K ∧ Below (Satisfies one K) goal) := by
  have both := decides exact_table [false, true] (by intro c; cases c <;> simp) false
  have single := decides exact_one [()] (by intro c; cases c; exact .head _) ()
  exact ⟨both.mp (by rw [result.1]; exact .head _),
    fun h => List.not_mem_nil (result.2 ▸ single.mpr h)⟩

/-- A separate test table. Dropping the second claim exposes a failure of
the first on an edge that was previously irrelevant. -/
def cascade : Input Bool where
  bases := [row true true]
  edges := [(row true true, row true false), (row true false, row false false)]

theorem two_passes :
    Table.run cascade 1 [false, true] = [false] ∧
    Table.solve cascade [false, true] = [] ∧
    Table.solve cascade [] = [] := by decide

end ReasonProof.Switch
