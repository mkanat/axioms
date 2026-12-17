/-! What does it mean for one yes-or-no reader to represent every predicate?
These implications concern existence in the proof. They use no selection
principle or excluded middle except as explicit hypotheses. -/
namespace ReasonProblem.Possibility.Representation

variable {S N : Type} {read : S → N → Bool} {allowed : S → Prop}

def Represents (read : S → N → Bool) (allowed : S → Prop) (P : N → Prop) :=
  ∃ s, allowed s ∧ ∀ n, read s n = true ↔ P n

def Patterns (read : S → N → Bool) (allowed : S → Prop) :=
  ∀ p : N → Bool, ∃ s, allowed s ∧ ∀ n, read s n = p n

/-- The only selections in question have two possible replies at each index. -/
def Selects (N : Type) :=
  ∀ A : N → Bool → Prop, (∀ n, ∃ b, A n b) → ∃ p : N → Bool, ∀ n, A n (p n)

theorem predicate_iff (patterns : Patterns read allowed) (P : N → Prop) :
    Represents read allowed P ↔ ∃ p : N → Bool, ∀ n, p n = true ↔ P n := by
  constructor
  · rintro ⟨s,_,e⟩
    exact ⟨read s,e⟩
  rintro ⟨p,h⟩
  obtain ⟨s,a,e⟩ := patterns p
  exact ⟨s,a,fun n => ⟨fun t => (h n).mp ((e n).symm.trans t),
    fun u => (e n).trans ((h n).mpr u)⟩⟩

theorem at_one (n : N) {P : N → Prop} (h : Represents read allowed P) :
    P n ∨ ¬P n := by
  obtain ⟨s,_,e⟩ := h
  cases t : read s n with
  | true => exact .inl ((e n).mp t)
  | false => exact .inr (fun u => Bool.false_ne_true (t.symm.trans ((e n).mpr u)))

theorem excluded_middle (zero : N) (all : ∀ P, Represents read allowed P) :
    ∀ Q : Prop, Q ∨ ¬Q :=
  fun Q => at_one zero (all (fun _ => Q))

theorem constant_iff (zero : N) (patterns : Patterns read allowed) (Q : Prop) :
    Represents read allowed (fun _ => Q) ↔ Q ∨ ¬Q := by
  refine ⟨at_one zero,fun h => (predicate_iff patterns _).mpr ?_⟩
  cases h with
  | inl q => exact ⟨fun _ => true,fun _ => ⟨fun _ => q,fun _ => rfl⟩⟩
  | inr h => exact ⟨fun _ => false,fun _ =>
      ⟨fun t => (Bool.false_ne_true t).elim,fun q => (h q).elim⟩⟩

theorem patterns_of_all (all : ∀ P, Represents read allowed P) :
    Patterns read allowed := by
  intro p
  obtain ⟨s,a,e⟩ := all (fun n => p n = true)
  have same (x y : Bool) (h : x = true ↔ y = true) : x = y := by
    cases x <;> cases y
    · rfl
    · exact h.mpr rfl
    · exact (h.mp rfl).symm
    · rfl
  exact ⟨s,a,fun n => same _ _ (e n)⟩

/-- If yes is permitted, take it. If the reader says no, any permitted
reply must be no. This argument needs no test for whether yes is permitted. -/
theorem selection (all : ∀ P, Represents read allowed P) : Selects N := by
  intro A h
  obtain ⟨s,_,e⟩ := all (fun n => A n true)
  refine ⟨read s,fun n => ?_⟩
  cases t : read s n with
  | true => exact (e n).mp t
  | false =>
    obtain ⟨b,k⟩ := h n
    cases b with
    | false => exact k
    | true => exact (Bool.false_ne_true (t.symm.trans ((e n).mpr k))).elim

theorem all_iff (zero : N) :
    (∀ P, Represents read allowed P) ↔
      Patterns read allowed ∧ (∀ Q : Prop, Q ∨ ¬Q) ∧ Selects N := by
  refine ⟨fun h => ⟨patterns_of_all h,excluded_middle zero h,selection h⟩,?_⟩
  rintro ⟨patterns,em,select⟩ P
  apply (predicate_iff patterns P).mpr
  apply select (fun n b => b = true ↔ P n)
  intro n
  cases em (P n) with
  | inl yes => exact ⟨true,fun _ => yes,fun _ => rfl⟩
  | inr no => exact ⟨false,fun t => (Bool.false_ne_true t).elim,fun u => (no u).elim⟩

end ReasonProblem.Possibility.Representation
