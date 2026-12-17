import ReasonProblem.Higher.Bundle

/-! Run the same finite trial on each prescribed row. The number of
failed trials is a measure in the proof, absent from the instructions. -/
namespace ReasonProblem.Higher
open Current StabilitySearch Possibility Selection Loop
noncomputable section

def memo (p : Replies) : ℕ → Count
  | 0 => zero
  | n+1 => front (p n) (memo p n)

def state (p : Replies) (n : ℕ) : Loop.State := ⟨standard.symm n,memo p n⟩

theorem same_memo {p q : Replies} (n : ℕ) :
    memo p n = memo q n ↔ Prefix p q n := by
  induction n with
  | zero => exact ⟨fun _ _ h => (Nat.not_lt_zero _ h).elim,fun _ => rfl⟩
  | succ n ih =>
    constructor
    · intro e i h
      obtain ⟨a,b⟩ := front_eq (a := p n) (b := q n) e
      rcases Nat.lt_or_eq_of_le (Nat.le_of_lt_succ h) with u|rfl
      · exact ih.mp b i u
      exact a
    intro h
    exact congrArg₂ front (h n (by omega)) (ih.mpr fun i e => h i (by omega))

theorem states {p q : Replies} {n m : ℕ} :
    state p n = state q m ↔ n = m ∧ Prefix p q n := by
  constructor
  · intro e
    have t := standard.symm.injective (show standard.symm n = standard.symm m from
      congrArg Loop.State.position e)
    subst m
    exact ⟨rfl,(same_memo n).mp (congrArg Loop.State.seen e)⟩
  rintro ⟨rfl,h⟩
  simp only [state,(same_memo _).mpr h]

def reached (s : World) : ℕ → Loop.State
  | 0 => initial
  | n+1 => advance (look s) (reached s n)

def test (s : World) (i : Count) (n : ℕ) := consult (look s) i (reached s n)
def Accepts (s : World) (i : Count) := ∃ n, test s i n = true

theorem progress (t p : Replies) (n : ℕ) :
    reached (bundle t p) n = state p n := by
  induction n with
  | zero => rfl
  | succ n ih =>
    rw [reached,ih]
    simp only [advance,state,memo,at_data,Equiv.apply_symm_apply]
    rfl

theorem checks (t p : Replies) (i : Count) (n : ℕ) :
    test (bundle t p) i n = t (standard (slot i (state p n))) := by
  rw [test,progress,consult,at_table]

theorem first {s : World} {i : Count} (h : Accepts s i) :
    ∃ n, test s i n = true ∧ ∀ k < n, test s i k = false :=
  ⟨Nat.find h,Nat.find_spec h,fun _ k => Bool.eq_false_iff.mpr (Nat.find_min h k)⟩

end
end ReasonProblem.Higher
