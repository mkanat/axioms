import ReasonProof.Solver
import ReasonProof.Answers
import ReasonSpace.Consequences.Decisions.Certificates

/-!
§11.5. Obtain a trial table from finite cases of the space paper. Each
feasibility question concerns one finite record on the names of one case.
No enumeration of the completions or of the stages of a run is required.
The reduction is a theorem. The matrix test itself is not implemented here.
-/
namespace ReasonProof.LocalCases
open ReasonSpace.Paper ReasonProblem.Completions ReasonProblem.Structural
open StabilityRule Reuse Table
variable {C : Type}

/-- Columns name proposed decisions. In a step case the columns of both
sides are tested in the same system, with any shared labels identified. -/
structure Case (C : Type) where
  count : ℕ
  facts : List (Entry (Fin count))
  test : C → Entry (Fin count)

def Realizes (b : Case C) (r : Row C) :=
  ∃ s : Laws (Fin b.count), Fits s.r b.facts ∧
    ∀ c, r c = true ↔ (b.test c).holds s.r

variable (b : Case C)

def ask (c : C) : Question (Fin b.count) := ⟨_, _, _, (b.test c).legal⟩
def wanted (c : C) : Reply :=
  ⟨((b.test c).forward, (b.test c).backward), (b.test c).answer⟩

theorem truth (s : Laws (Fin b.count)) (c : C) (a : Reply)
    (ha : (record (ask b c) a).holds s.r) :
    a = wanted b c ↔ (b.test c).holds s.r := by
  constructor
  · rintro rfl
    exact ha
  exact fun h => StabilityRule.unique (ask b c) s ha h

def project (a : C → Reply) : Row C := fun c => decide (a c = wanted b c)

noncomputable section
open Classical
variable [Fintype C]

def augmented (a : C → Reply) :=
  b.facts ++ Finset.univ.toList.map fun c => record (ask b c) (a c)

theorem fits (a : C → Reply) (s : Laws (Fin b.count)) :
    Fits s.r (augmented b a) ↔ Fits s.r b.facts ∧
      ∀ c, (record (ask b c) (a c)).holds s.r := by
  constructor
  · intro h
    exact ⟨fun e k => h e (List.mem_append_left _ k), fun c =>
      h _ (List.mem_append_right _ (List.mem_map.mpr
        ⟨c, Finset.mem_toList.mpr (Finset.mem_univ c), rfl⟩))⟩
  rintro ⟨base, checks⟩ e h
  rcases List.mem_append.mp h with k|k
  · exact base e k
  obtain ⟨c, _, rfl⟩ := List.mem_map.mp k
  exact checks c

/-- Keep one row per feasible complete reply assignment. Duplicates are harmless. -/
def rows : List (Row C) :=
  ((Finset.univ : Finset (C → Reply)).toList.filter
    (fun a => decide (∃ G, Certifies G (augmented b a)))).map (project b)

theorem mem_rows (r : Row C) : r ∈ rows b ↔ Realizes b r := by
  constructor
  · intro h
    obtain ⟨a, m, rfl⟩ := List.mem_map.mp h
    obtain ⟨s, ok⟩ := (certificate _).mpr (of_decide_eq_true (List.mem_filter.mp m).2)
    obtain ⟨g, k⟩ := (fits b a s).mp ok
    exact ⟨s, g, fun c => decide_eq_true_iff.trans (truth b s c (a c) (k c))⟩
  rintro ⟨s, g, k⟩
  choose a ha using fun c => has_answer (ask b c) s
  have ok := (certificate _).mp ⟨s, (fits b a s).mpr ⟨g, ha⟩⟩
  refine List.mem_map.mpr ⟨a, List.mem_filter.mpr
    ⟨Finset.mem_toList.mpr (Finset.mem_univ a), decide_eq_true ok⟩, ?_⟩
  funext c
  have iff : project b a c = true ↔ r c = true :=
    decide_eq_true_iff.trans ((truth b s c (a c) (ha c)).trans (k c).symm)
  exact Bool.eq_iff_iff.mpr iff

end

variable (initial : List (Case C)) (changes : List (Case (C ⊕ C)))

def start (r : Row C) := ∃ b ∈ initial, Realizes b r
def step (x y : Row C) := ∃ b ∈ changes, Realizes b (Sum.elim x y)
def column (c : C) (r : Row C) := r c = true

def sides (r : Row (C ⊕ C)) : Row C × Row C := (r ∘ Sum.inl, r ∘ Sum.inr)

noncomputable section
open Classical
variable [Fintype C]

def table : Input C :=
  ⟨initial.flatMap (fun b => rows b), (changes.flatMap fun b => rows b).map sides⟩

theorem base_iff (r : Row C) : r ∈ (table initial changes).bases ↔ start initial r := by
  simp only [table, List.mem_flatMap, mem_rows, start]

theorem edge_iff (x y : Row C) :
    (x, y) ∈ (table initial changes).edges ↔ step changes x y := by
  constructor
  · intro h
    obtain ⟨r, m, e⟩ := List.mem_map.mp h
    obtain ⟨b, k, p⟩ := List.mem_flatMap.mp m
    have join : Sum.elim x y = r := by
      have u : r ∘ Sum.inl = x := congrArg Prod.fst e
      have v : r ∘ Sum.inr = y := congrArg Prod.snd e
      rw [← u, ← v]
      funext c
      cases c <;> rfl
    exact ⟨b, k, join.symm ▸ (mem_rows b r).mp p⟩
  rintro ⟨b, k, p⟩
  exact List.mem_map.mpr ⟨Sum.elim x y, List.mem_flatMap.mpr
    ⟨b, k, (mem_rows b _).mpr p⟩, rfl⟩

theorem exact_table :
    Exact (start initial) (step changes) column (table initial changes) :=
  ⟨fun r m => ⟨r, (base_iff _ _ _).mp m, fun _ => Iff.rfl⟩,
    fun r m => ⟨r, (base_iff _ _ _).mpr m, fun _ => Iff.rfl⟩,
    fun p m => ⟨p.1, p.2, (edge_iff _ _ _ _).mp m, fun _ => Iff.rfl, fun _ => Iff.rfl⟩,
    fun x y m => ⟨(x, y), (edge_iff _ _ _ _).mpr m, fun _ => Iff.rfl, fun _ => Iff.rfl⟩⟩

def selected := Table.solve (table initial changes) Finset.univ.toList

/-- The only data are the local cases. No table or coverage premise. -/
theorem selection (c : C) :
    c ∈ selected initial changes ↔ ∃ K,
      Stable (start initial) (step changes) column K ∧
      Below (Satisfies column K) (column c) :=
  Table.decides (exact_table initial changes) _ (fun d =>
    Finset.mem_toList.mpr (Finset.mem_univ d)) c

/-- A construction need only be covered by the cases. It need not
realize every row for the retained assertions to hold on every run. -/
theorem transfer {X : Type*} {first : X → Prop} {next : X → X → Prop}
    (read : X → Row C)
    (base : ∀ x, first x → start initial (read x))
    (advance : ∀ x y, next x y → step changes (read x) (read y))
    (c : C) (h : c ∈ selected initial changes) :
    ∀ x, Reached first next x → read x c = true := by
  obtain ⟨K, stable, goal⟩ := (selection initial changes c).mp h
  have track : ∀ x, Reached first next x →
      Reached (start initial) (step changes) (read x) :=
    reuse _ _ (fun x a => beginAt _ _ (base x a))
      (fun x y p a => continueAt _ _ p (advance x y a))
  exact fun x r => goal _ (maintained _ _ _ stable _ (track x r))

end
end ReasonProof.LocalCases
