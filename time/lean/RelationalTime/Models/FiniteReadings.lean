import RelationalTime.Observer.Inspection
import Mathlib.Order.Preorder.Finite
import Mathlib.Basic.Finite.Prod
import Mathlib.Basic.Finite.Sigma
import Mathlib.Order.Fin.Basic
import Mathlib.Data.Fin.Tuple.Basic
import Mathlib.SetTheory.Cardinal.Finite

/-! The limit on readings of a fixed finite set (§3.3). Indices enumerate returns
in the proof. The reader receives only the current answers. -/

namespace RelationalTime

private instance : Finite DifferenceTest :=
  Finite.of_surjective (fun b : Bool => if b then DifferenceTest.less else .equal) (by
    rintro (_ | _)
    · exact ⟨true, rfl⟩
    · exact ⟨false, rfl⟩)

abbrev AnswerTable (P : Type*) := DifferenceTest × (P × P) × (P × P) → Bool

/-- After any proposed last creation, some two subsequent returns agree on every
question. The tail can begin arbitrarily late. -/
theorem finite_readings_recur {P : Type*} [Finite P]
    (states : ℕ → ObserverAxioms.Comparison P) (start : ℕ) :
    ∃ i j, start ≤ i ∧ i < j ∧
      DifferenceTest.answer (states i) = DifferenceTest.answer (states j) := by
  let table (n : ℕ) : AnswerTable P := DifferenceTest.answer (states (start + n))
  obtain ⟨a, b, earlier, same⟩ := Set.finite_univ.exists_lt_map_eq_of_forall_mem
    (f := table) (fun _ => Set.mem_univ _)
  exact ⟨start + a, start + b, by omega, by omega, same⟩

/-- Even a decoder with the complete table as input cannot give a strictly
later reading at every return on a fixed finite domain. -/
theorem no_strict_clock_on_fixed_creations {P R : Type*} [Finite P] [Preorder R]
    (states : ℕ → ObserverAxioms.Comparison P) (read : AnswerTable P → R) :
    ¬ StrictMono (fun n => read (DifferenceTest.answer (states n))) := by
  obtain ⟨i, j, _, earlier, same⟩ := finite_readings_recur states 0
  exact fun strict => (strict earlier).ne (congrArg read same)

/-- Even pairwise distinguishability requires new creations. Visible subsets
may vary and the readings need no ordering. -/
theorem later_creation_of_distinct_readings {P R : Type*} (held : ℕ → Finset P)
    (view : (n : ℕ) → ObserverAxioms.Comparison ↥(held n))
    (read : (domain : Finset P) → AnswerTable ↥domain → R)
    (distinct : Function.Injective (fun n => read (held n) (DifferenceTest.answer (view n))))
    (start : ℕ) (stock : Finset P) : ∃ k, start < k ∧ ∃ p ∈ held k, p ∉ stock := by
  classical
  by_contra last
  have within (k : ℕ) : held (start + k + 1) ⊆ stock := by
    intro p member
    by_contra fresh
    exact last ⟨_, by omega, p, member, fresh⟩
  let Snapshot := (D : ↥stock.powerset) × AnswerTable ↥D.val
  let snapshot (k : ℕ) : Snapshot :=
    ⟨⟨held (start+k+1), Finset.mem_powerset.mpr (within k)⟩, DifferenceTest.answer (view _)⟩
  obtain ⟨i, j, lt, same⟩ := Set.finite_univ.exists_lt_map_eq_of_forall_mem
    (f := snapshot) (fun _ => Set.mem_univ _)
  have equalIndex := distinct (congrArg (fun obs : Snapshot => read obs.1.val obs.2) same)
  omega

/-- Strictly later readings at every return imply pairwise distinguishability. -/
theorem later_creation_on_run {P R : Type*} [Preorder R] (held : ℕ → Finset P)
    (view : (n : ℕ) → ObserverAxioms.Comparison ↥(held n))
    (read : (domain : Finset P) → AnswerTable ↥domain → R)
    (advance : StrictMono (fun n => read (held n) (DifferenceTest.answer (view n))))
    (start : ℕ) (stock : Finset P) : ∃ k, start < k ∧ ∃ p ∈ held k, p ∉ stock :=
  later_creation_of_distinct_readings held view read advance.injective start stock

/-- The relation describes possible completed returns in the proof. It can
include branching and states with history. Only observations reach the reader.
Checking every reachable one-return transition is necessary and sufficient
for strict advance along every nonempty finite run from a reachable state. -/
theorem advances_on_runs_iff_steps {State Obs R : Type*} [Preorder R]
    (next : State → State → Prop) (setup : State) (observe : State → Obs) (read : Obs → R) :
    (∀ a b, Relation.ReflTransGen next setup a → Relation.TransGen next a b →
      read (observe a) < read (observe b)) ↔
    (∀ a b, Relation.ReflTransGen next setup a → next a b →
      read (observe a) < read (observe b)) := by
  constructor
  · intro runs a b reached step
    exact runs a b reached (.single step)
  · intro steps a b reached run
    induction run with
    | single step => exact steps _ _ reached step
    | tail path step ih => exact ih.trans (steps _ _ (reached.trans path.to_reflTransGen) step)

/-- Equal visible snapshots on a reachable nonempty path disprove every
snapshot decoder, even if the states or the creations in the universe differ. -/
theorem repeated_observation_rules_out_reading {State Obs R : Type*} [Preorder R]
    (next : State → State → Prop) (setup : State) (observe : State → Obs) {a b : State}
    (reached : Relation.ReflTransGen next setup a) (later : Relation.TransGen next a b)
    (same : observe a = observe b) (read : Obs → R) :
    ¬ ∀ s t, Relation.ReflTransGen next setup s → next s t → read (observe s) < read (observe t) := by
  intro advances
  have strict := (advances_on_runs_iff_steps next setup observe read).2 advances a b reached later
  exact strict.ne (congrArg read same)

/-- From every reachable state, the clock can make any finite number of
further returns exactly when it can always make one more. Finite runs suffice
for this statement, including when the set of permitted choices branches. -/
theorem can_continue_iff_finite_runs {State : Type*} (next : State → State → Prop) (setup : State) :
    (∀ a, Relation.ReflTransGen next setup a → ∃ b, next a b) ↔
    (∀ a, Relation.ReflTransGen next setup a → ∀ n : ℕ, ∃ run : Fin (n+1) → State,
      run 0 = a ∧ ∀ i : Fin n, next (run i.castSucc) (run i.succ)) := by
  constructor
  · intro continues a reached n
    induction n generalizing a with
    | zero => exact ⟨fun _ => a, rfl, Fin.elim0⟩
    | succ n ih =>
      obtain ⟨b, step⟩ := continues a reached
      obtain ⟨rest, start, steps⟩ := ih b (reached.tail step)
      refine ⟨Fin.cons a rest, Fin.cons_zero .., ?_⟩
      intro i
      refine Fin.cases ?_ (fun j => ?_) i
      · simpa [start] using step
      · simpa only [← Fin.succ_castSucc, Fin.cons_succ] using steps j
  · intro runs a reached
    obtain ⟨run, start, steps⟩ := runs a reached 1
    exact ⟨run 1, start ▸ steps 0⟩

/-- Any rule set that strictly advances on every reachable return has this
uniform finite bound while the entire observable domain is the fixed P.
Hidden state and the number of permitted transitions are unrestricted. -/
theorem fixed_creations_run_bound {State P R : Type*} [Finite P] [Preorder R]
    (next : State → State → Prop) (setup : State) (view : State → ObserverAxioms.Comparison P)
    (read : AnswerTable P → R)
    (advances : ∀ a b, Relation.ReflTransGen next setup a → next a b →
      read (DifferenceTest.answer (view a)) < read (DifferenceTest.answer (view b)))
    {n : ℕ} (run : Fin (n+1) → State) (start : run 0 = setup)
    (steps : ∀ i : Fin n, next (run i.castSucc) (run i.succ)) :
    n+1 ≤ Nat.card (AnswerTable P) := by
  let table (i : Fin (n+1)) := DifferenceTest.answer (view (run i))
  have reached : ∀ i, Relation.ReflTransGen next setup (run i) :=
    Fin.induction (start ▸ Relation.ReflTransGen.refl) fun i ih => ih.tail (steps i)
  have increasing : StrictMono (fun i => read (table i)) :=
    Fin.strictMono_iff_lt_succ.mpr fun i => advances _ _ (reached i.castSucc) (steps i)
  have unique : Function.Injective table := fun _ _ same => increasing.injective (congrArg read same)
  simpa using Nat.card_le_card_of_injective table unique

/-- No choice of rules on hidden states and no decoder of the fixed visible
creations can both keep returning from every reachable state and guarantee
a later visible reading at each return. -/
theorem no_continuing_rule_set_on_fixed_creations {State P R : Type*} [Finite P] [Preorder R]
    (next : State → State → Prop) (setup : State) (view : State → ObserverAxioms.Comparison P)
    (read : AnswerTable P → R)
    (continues : ∀ a, Relation.ReflTransGen next setup a → ∃ b, next a b) :
    ¬ ∀ a b, Relation.ReflTransGen next setup a → next a b →
      read (DifferenceTest.answer (view a)) < read (DifferenceTest.answer (view b)) := by
  intro advances
  obtain ⟨run, start, steps⟩ := (can_continue_iff_finite_runs next setup).mp continues setup .refl
    (Nat.card (AnswerTable P))
  exact Nat.not_succ_le_self _ (fixed_creations_run_bound next setup view read advances run start steps)

end RelationalTime
