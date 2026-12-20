import ReasonSpace.Consequences.Decisions.Comparisons
import Mathlib.SetTheory.Cardinal.Finite
import Mathlib.Order.Preorder.Finite
import Mathlib.Basic.Finite.Sigma

/-! Bounds independent of the dynamics. The indices of visits belong to
the proof. No index, counter or old configuration is supplied to the reader. -/

namespace RelationalTime
open ReasonSpace ReasonSpace.Paper

/-- The reader can inspect anything in the present state. Once it is fixed,
its judgment on the same two records must be the same in either order. -/
theorem retained_instants {R : Type*} [Finite R] {n : ℕ}
    (record : Fin n → R) (earlier : R → R → Prop)
    (correct : ∀ i j, earlier (record i) (record j) ↔ i < j) :
    n ≤ Nat.card R := by
  have inj : Function.Injective record := by
    intro i j eq
    apply le_antisymm <;> apply le_of_not_gt
    · rw [← correct,eq,correct]
      exact lt_irrefl _
    rw [← correct,eq,correct]
    exact lt_irrefl _
  simpa using Nat.card_le_card_of_injective record inj

theorem tuple_bound {P : Type*} [Finite P] {n k : ℕ} (record : Fin n → Fin k → P)
    (earlier : (Fin k → P) → (Fin k → P) → Prop)
    (correct : ∀ i j, earlier (record i) (record j) ↔ i < j) :
    n ≤ Nat.card P ^ k := by
  simpa [Nat.card_fun] using retained_instants record earlier correct

/-- The weak order of point differences is derived from the Similarity
answers. Any representing drawing gives the same comparison, even when
the pairs have no common endpoint. -/
def gapLE {P : Type} (r : Answers P) (a b c d : P) : Prop :=
  ∀ (V : Type) [NormedAddCommGroup V] [InnerProductSpace ℝ V] (p : P → V),
    Function.Injective p → r = drawingAnswers p → dist (p a) (p b) ≤ dist (p c) (p d)

theorem gapLE_iff {P V : Type} [Fintype P] [NormedAddCommGroup V] [InnerProductSpace ℝ V]
    {r : Answers P} {p : P → V} (inj : Function.Injective p) (eq : r = drawingAnswers p)
    (a b c d : P) : gapLE r a b c d ↔ dist (p a) (p b) ≤ dist (p c) (p d) := by
  refine ⟨fun h => h V p inj eq,fun h U _ _ q j e => ?_⟩
  by_cases ne : c = d
  · rw [ne,dist_self,dist_le_zero] at h
    rw [ne,inj h,dist_self,dist_self]
  have same : (ofDrawing p inj).answers = (ofDrawing q j).answers :=
    (converse p inj).answers.trans (eq.symm.trans (e.trans (converse q j).answers.symm))
  have t : RepresentsAll q (ofDrawing p inj) := by
    refine ⟨j,?_⟩
    rw [← (ofDrawing p inj).toLaws_rules,← (converse q j).2,← (ofDrawing q j).toLaws_rules]
    exact congrArg encode same
  rw [← div_le_one (dist_pos.mpr (inj.ne ne)),(converse p inj).ratio t ne a b,
      div_le_one (dist_pos.mpr (j.ne ne))] at h
  exact h

abbrev Ranking (P : Type*) := (P × P) × P × P → Fin 3

noncomputable def ranking {P : Type} (s : Answers P) : Ranking P := by
  classical
  exact fun ((a,b),c,d) =>
    if gapLE s a b c d then (if gapLE s c d a b then 1 else 0) else 2

theorem ranking_spec {P : Type} [Fintype P] {r : Answers P} (rules : Rules r) :
    ∃ (V : Type) (_ : NormedAddCommGroup V) (_ : InnerProductSpace ℝ V) (p : P → V),
      Function.Injective p ∧ r = drawingAnswers p ∧ ∀ a b c d, ranking r ((a,b),c,d) =
        if dist (p a) (p b) ≤ dist (p c) (p d) then
          (if dist (p c) (p d) ≤ dist (p a) (p b) then 1 else 0) else 2 := by
  obtain ⟨V,g,i,_,_,p,inj,eq⟩ := rules.representation
  exact ⟨V,g,i,p,inj,eq,by intros; simp only [ranking,gapLE_iff inj eq]⟩

/-- An upper bound, allowing even inconsistent tables. Fill unused entries
arbitrarily with a fixed value. -/
abbrev PointTable (P : Type*) := (P → Bool) × Ranking P

theorem table_count (P : Type*) [Finite P] :
    Nat.card (PointTable P) = 2 ^ Nat.card P * 3 ^ (Nat.card P ^ 4) := by
  simp [PointTable,Ranking,Nat.card_prod,Nat.card_fun]
  ring_nf

theorem distinct_readings_bound {Obs R : Type*} [Finite Obs] {n : ℕ}
    (view : Fin n → Obs) (read : Obs → R) (distinct : Function.Injective (read ∘ view)) :
    n ≤ Nat.card Obs := by
  simpa using Nat.card_le_card_of_injective view (Function.Injective.of_comp distinct)

theorem point_readings_bound {P R : Type*} [Finite P] {n : ℕ}
    (view : Fin n → PointTable P) (read : PointTable P → R)
    (distinct : Function.Injective (read ∘ view)) :
    n ≤ 2 ^ Nat.card P * 3 ^ (Nat.card P ^ 4) :=
  (distinct_readings_bound view read distinct).trans_eq (table_count P)

/-- For a fixed deterministic reader, visibility and the answers so far
determine every next question and whether to stop. A stopped transcript
can be padded to q slots. No bound on Collection depth is needed. -/
theorem question_bound {P R : Type*} [Finite P] {n q : ℕ}
    (transcript : Fin n → (P → Bool) × (Fin q → Fin 3))
    (read : (P → Bool) × (Fin q → Fin 3) → R)
    (distinct : Function.Injective (read ∘ transcript)) :
    n ≤ 2 ^ Nat.card P * 3 ^ q := by
  simpa [Nat.card_prod,Nat.card_fun] using distinct_readings_bound transcript read distinct

/-- All participants through depth d, allowing repeated children as well.
Repeated children contribute only a participant already in the previous set. -/
noncomputable def participants (P : Type*) : ℕ → Set (Term P)
  | 0 => Set.range Term.point
  | d+1 => participants P d ∪ Set.image2 Term.joint (participants P d) (participants P d)

instance finite_participants (P : Type*) [Finite P] (d : ℕ) : Finite ↥(participants P d) := by
  suffices h : (participants P d).Finite from h
  induction d with
  | zero => exact Set.finite_range _
  | succ _ ih => exact ih.union (ih.image2 _ ih)

abbrev SimilarityTable (P : Type*) (d : ℕ) :=
  ↥(participants P d) → ↥(participants P d) → ↥(participants P d) → Bool

/-- The reverse entry supplies the other bit. Both are false off the domain. -/
noncomputable def snapshot {P : Type*} (d : ℕ) (s : Answers P) :
    SimilarityTable P d := by
  classical
  exact fun a b c => decide (s a.val b.val c.val)

theorem finite_readings_recur {Obs : Type*} [Finite Obs] (view : ℕ → Obs) (start : ℕ) :
    ∃ i j, start ≤ i ∧ i < j ∧ view i = view j := by
  obtain ⟨a,b,lt,same⟩ := Set.finite_univ.exists_lt_map_eq_of_forall_mem
    (f := fun i => view (start+i)) (fun _ => Set.mem_univ _)
  exact ⟨start+a,start+b,by omega,by omega,same⟩

theorem no_strict_clock_on_fixed_creations {Obs R : Type*} [Finite Obs] [Preorder R]
    (view : ℕ → Obs) (read : Obs → R) : ¬ StrictMono (read ∘ view) := by
  obtain ⟨i,j,_,lt,same⟩ := finite_readings_recur view 0
  exact fun strict => (strict lt).ne (congrArg read same)

/-- Domains may change from visit to visit. A fixed family of finite observations
on each domain suffices, even if the decoder also sees the entire domain. -/
theorem later_creation_of_distinct_readings {P R : Type*} {Table : Finset P → Type*}
    [∀ D, Finite (Table D)] (held : ℕ → Finset P) (view : ∀ n, Table (held n))
    (read : ∀ D, Table D → R)
    (distinct : Function.Injective (fun n => read (held n) (view n)))
    (start : ℕ) (stock : Finset P) : ∃ k, start < k ∧ ∃ p ∈ held k, p ∉ stock := by
  classical
  by_contra last
  have within (k : ℕ) : held (start+k+1) ⊆ stock := by
    intro p member
    by_contra fresh
    exact last ⟨_,by omega,p,member,fresh⟩
  let Obs := (D : ↥stock.powerset) × Table D.val
  let obs (k : ℕ) : Obs := ⟨⟨_,Finset.mem_powerset.mpr (within k)⟩,view _⟩
  obtain ⟨i,j,_,lt,same⟩ := finite_readings_recur obs 0
  have eq : start+i+1 = start+j+1 :=
    distinct (congrArg (fun o : Obs => read o.1.val o.2) same)
  omega

theorem point_last_creation {P R : Type} (held : ℕ → Finset P)
    (states : ∀ n, Answers ↥(held n)) (read : ∀ D : Finset P, Ranking ↥D → R)
    (distinct : Function.Injective (fun n => read (held n) (ranking (states n))))
    (start : ℕ) (stock : Finset P) : ∃ k, start < k ∧ ∃ p ∈ held k, p ∉ stock :=
  later_creation_of_distinct_readings (Table := fun D => Ranking ↥D)
    held (fun n => ranking (states n)) read distinct start stock

theorem bounded_depth_last_creation {P R : Type} (d : ℕ) (held : ℕ → Finset P)
    (states : ∀ n, Answers ↥(held n)) (read : ∀ D : Finset P, SimilarityTable ↥D d → R)
    (distinct : Function.Injective (fun n => read (held n) (snapshot d (states n))))
    (start : ℕ) (stock : Finset P) : ∃ k, start < k ∧ ∃ p ∈ held k, p ∉ stock :=
  later_creation_of_distinct_readings (Table := fun D => SimilarityTable ↥D d)
    held (fun n => snapshot d (states n)) read distinct start stock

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
uniform finite bound while the entire observable domain is the fixed finite Obs.
Hidden state and the number of permitted transitions are unrestricted. -/
theorem fixed_creations_run_bound {State Obs R : Type*} [Finite Obs] [Preorder R]
    (next : State → State → Prop) (setup : State) (view : State → Obs)
    (read : Obs → R)
    (advances : ∀ a b, Relation.ReflTransGen next setup a → next a b →
      read (view a) < read (view b))
    {n : ℕ} (run : Fin (n+1) → State) (start : run 0 = setup)
    (steps : ∀ i : Fin n, next (run i.castSucc) (run i.succ)) :
    n+1 ≤ Nat.card Obs := by
  let table (i : Fin (n+1)) := view (run i)
  have reached : ∀ i, Relation.ReflTransGen next setup (run i) :=
    Fin.induction (start ▸ Relation.ReflTransGen.refl) fun i ih => ih.tail (steps i)
  have increasing : StrictMono (fun i => read (table i)) :=
    Fin.strictMono_iff_lt_succ.mpr fun i => advances _ _ (reached i.castSucc) (steps i)
  have unique : Function.Injective table := fun _ _ same => increasing.injective (congrArg read same)
  simpa using Nat.card_le_card_of_injective table unique

/-- No choice of rules on hidden states and no decoder of the fixed visible
creations can both keep returning from every reachable state and guarantee
a later visible reading at each return. -/
theorem no_continuing_rule_set_on_fixed_creations {State Obs R : Type*} [Finite Obs] [Preorder R]
    (next : State → State → Prop) (setup : State) (view : State → Obs)
    (read : Obs → R)
    (continues : ∀ a, Relation.ReflTransGen next setup a → ∃ b, next a b) :
    ¬ ∀ a b, Relation.ReflTransGen next setup a → next a b →
      read (view a) < read (view b) := by
  intro advances
  obtain ⟨run, start, steps⟩ := (can_continue_iff_finite_runs next setup).mp continues setup .refl
    (Nat.card Obs)
  exact Nat.not_succ_le_self _ (fixed_creations_run_bound next setup view read advances run start steps)

end RelationalTime
