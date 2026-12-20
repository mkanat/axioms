import ReasonProblem.Possibility.Records
import ReasonProblem.Logic.Structural

/-!
Infinite reasoning about finite labels. A refutation may close on a finite
conflict or split on all possible bounds in one use of Stability. Its meaning
is the consequence of these clauses alone. No proof tree is assumed as data.
-/
namespace ReasonProof.StabilityRule
open ReasonSpace.Paper ReasonProblem ReasonProblem.Structural Completions Possibility Evidence
variable {J T : Type} [Fintype J]
abbrev Bounds (J : Type) [Fintype J] := List (Question J × ℕ)
def Meets (l : Bounds J) (s : Laws J) := ∀ a ∈ l, By s.r a.1 a.2
variable (D : T → Laws J → Prop)

def Conflict (l : Bounds J) :=
  ∃ ds : List T, ∀ s : Laws J, Meets l s → (∀ d ∈ ds, D d s) → False

def rule (P : Bounds J → Prop) (l : Bounds J) :=
  Conflict D l ∨ ∃ q : Question J, ∀ n : ℕ, P ((q, n)::l)

theorem positive : Positive (rule D) :=
  fun {_ _} sub _ a => a.elim Or.inl (fun ⟨q, h⟩ => .inr ⟨q, fun n => sub _ (h n)⟩)

abbrev Refuted := Forced (rule D)

theorem leaf {l : Bounds J} (h : Conflict D l) : Refuted D l :=
  closed (positive D) _ (.inl h)

theorem split {l : Bounds J} (q : Question J) (h : ∀ n, Refuted D ((q, n)::l)) :
    Refuted D l := closed (positive D) _ (.inr ⟨q, h⟩)

theorem sound : ∀ l, Refuted D l → ∀ s, Meets l s → (∀ d, D d s) → False := by
  apply invariant (positive D) (P := fun l => ∀ s, Meets l s → (∀ d, D d s) → False)
  intro l h s b a
  rcases h with ⟨ds, e⟩|⟨q, k⟩
  · exact e s b (fun d _ => a d)
  have exclude (n : ℕ) (g : By s.r q n) : False := by
    refine k n s ?_ a
    intro u m
    rcases List.mem_cons.mp m with rfl|t
    · exact g
    exact b u t
  have no : ¬s.r q.p q.y q.x := fun yes => exclude 0 (fun w => (w yes).elim)
  -- The branch is indexed by the length of the finite pairing witness.
  obtain ⟨p,hp⟩ := q.ok.subject.finite
  obtain ⟨x,hx⟩ := q.ok.first.finite
  obtain ⟨y,hy⟩ := q.ok.second.finite
  have ok : ReasonSpace.Paper.Permitted p x y :=
    (permitted_iff ..).mpr (by rw [hp,hx,hy]; exact q.ok)
  obtain ⟨z,steps,allowed,miss⟩ := s.rules.stable ok (by
    rw [Laws.answers,hp,hy,hx]; exact no)
  obtain ⟨i,pos,hz⟩ := steps.count
  refine exclude i (fun _ => ⟨i,pos,le_rfl,?_⟩)
  rw [← hp,← hx,← hy,← hz]
  exact ⟨(permitted_iff ..).mp allowed,miss⟩

/-! Completeness uses classical reasoning in the proof, in particular when
selecting bounds which keep a partial proposal open. -/
noncomputable section
open Classical
abbrev OpenCase := {l : Bounds J // ¬Refuted D l}

theorem possible (l : OpenCase D) (ds : List T) :
    ∃ s, Meets l.val s ∧ ∀ d ∈ ds, D d s := by
  by_contra bad
  exact l.property (leaf D ⟨ds, fun s b w => bad ⟨s, b, w⟩⟩)

theorem extendible (l : OpenCase D) (q : Question J) :
    ∃ n, ¬Refuted D ((q, n)::l.val) := by
  by_contra no
  exact l.property (split D q (fun n => by_contra fun h => no ⟨n, h⟩))

def chooseBound (l : OpenCase D) (q : Question J) := (extendible D l q).choose

def extend (l : OpenCase D) : Option (Question J) → OpenCase D
  | none => l
  | some q => ⟨(q, chooseBound D l q)::l.val, (extendible D l q).choose_spec⟩

variable (root : OpenCase D) (f : ℕ → Option (Question J))

def stage : ℕ → OpenCase D
  | 0 => root
  | i+1 => extend D (stage i) (f i)

theorem keeps {m n : ℕ} (h : m ≤ n) {p : Question J × ℕ}
    (k : p ∈ (stage D root f m).val) : p ∈ (stage D root f n).val := by
  induction n, h using Nat.le_induction with
  | base => exact k
  | succ n _ ih =>
    rw [stage]
    cases f n
    · exact ih
    exact .tail _ ih

/-- An enumeration may repeat questions or leave unused slots. Only
permissible questions need to occur, including both orders. -/
def Covers := ∀ q, ∃ i, f i = some q

theorem orders_exist (J : Type) [Fintype J] :
    ∃ g : ℕ → Option (Question J), Covers g := by
  obtain ⟨g, h⟩ := exists_surjective_nat (Option (Question J))
  exact ⟨g, fun q => h (some q)⟩

variable (onto : Covers f)

def index (q : Question J) := (onto q).choose
def bound (q : Question J) :=
  chooseBound D (stage D root f (index f onto q)) q

theorem at_stage (q : Question J) (n : ℕ) (le : index f onto q + 1 ≤ n) :
    (q, bound D root f onto q) ∈ (stage D root f n).val := by
  apply keeps D root f le
  rw [stage, show f (index f onto q) = some q from (onto q).choose_spec]
  exact .head _

/-- A single assignment of bounds works for every pair of finite lists. -/
theorem fit : Possibility.Selection.Fits (requests D (bound D root f onto)) (fun _ => True) := by
  intro ds
  let raw := ds.filterMap (fun d => d.elim some (fun _ => none))
  let rank : T ⊕ Question J → ℕ := Sum.elim (fun _ => 0) (fun q => index f onto q + 1)
  let N := ds.toFinset.sup rank
  obtain ⟨s, h, g⟩ := possible D (stage D root f N) raw
  refine ⟨s, trivial, ?_⟩
  rintro (d|q) m
  · exact g d (List.mem_filterMap.mpr ⟨.inl d, m, rfl⟩)
  have ub : index f onto q + 1 ≤ N :=
    Finset.le_sup (f := rank) (List.mem_toFinset.mpr m)
  exact h _ (at_stage D root f onto q N ub)

theorem complete (finite_failure : ∀ d, Observable answer (fun s => ¬D d s))
    (h : ¬Refuted D []) : ∃ s, ∀ d, D d s := by
  obtain ⟨g, covers⟩ := orders_exist J
  exact (consistent_iff finite_failure).mpr ⟨_, fit D ⟨[], h⟩ g covers⟩

theorem exact_refutation (finite_failure : ∀ d, Observable answer (fun s => ¬D d s)) :
    Refuted D [] ↔ ¬ ∃ s, ∀ d, D d s :=
  ⟨fun h ⟨s, a⟩ => sound D [] h s (fun _ m => (List.not_mem_nil m).elim) a,
   fun no => by_contra fun h => no (complete D finite_failure h)⟩

end
end ReasonProof.StabilityRule
