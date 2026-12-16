import ReasonProblem.Ground.Scope
import ReasonProblem.Ground.Opaque
import ReasonProblem.Questions.Participants

/-! At a single stage, relate the meaning on actual participants
to the raw inscriptions read by the third individual. This part
uses the space paper's interpretation of permitted questions. -/
namespace ReasonProblem.Presence
open ReasonSpace ReasonSpace.Paper Current Written Questions Inscription Ground

variable {I : Type} [Fintype I] {s : Laws I} {a b c : I} {m : Mode}
  {p : Form Empty Empty}

def Output (s : Laws I) (a b c : I) (q : Layout.Request) :=
  let r := fun i => useAt a b (q.r.atRole i)
  let d := fun j => spell a b (q.d.atRole j).val
  let z := spell a b q.result.val
  Inputs a b r d ∧ Legal (spell a b q.marks) ∧
    Second.Answer s a b c (weights (spell a b q.marks)) (some q.result) ∧
    Legal z ∧ (∀ w, Read s a b c (weights z) [] w ↔ w = q.result.val) ∧
    ∀ mode, Represents a b mode q.body r d z

variable (h : Start.Ready s a b c)
include h

theorem output (q : Layout.Request) (ok : q.body.numerical) : Output s a b c q :=
  ⟨⟨fun _ => (literal h.first _).number,fun _ => (written h.first _).question⟩,h.write _,
    ⟨_,(h.read _ _).mpr rfl,Layout.receives q ok⟩,h.write _,h.read _,
    fun mode => (represents h.first mode q.body (fun _ => literal h.first _)
      (fun _ => written h.first _) (written h.first _)).mpr (q.works ok mode)⟩

theorem accepted (e : Second.Given m s a b c p) : Sentence a b m p := by
  obtain ⟨proof⟩ := (Second.exactly h _ _).mp e
  exact closed h.first proof

open Questions.Ink Satisfaction

theorem missed (m : Mode) :
    Sentence a b m truth.comprehension.deny ∧
    ¬Second.Given m s a b c truth.comprehension.deny ∧
    ¬Second.Given m s a b c truth.comprehension :=
  ⟨(boundary h.first m).2.1,mt (Second.exactly h _ _).mp (Satisfaction.independent m).2,
    mt (accepted h) (boundary h.first m).1⟩

/-- At the very same stage, the proof reader succeeds on actual
statements, is sound on every acceptance and misses a specific truth. -/
structure Stage (s : Laws I) (a b c : I) : Prop where
  ready : Start.Ready s a b c
  reads : ∀ u, Between a b u → ∃! z, Classify s a b c u z
  values : ∀ t, Number a b t ∨ Ground.Question a b t →
    ∃ z, Classify s a b c (weights t) z ∧
      (∀ n, z.1 = some n ↔ Gives a b t n) ∧ (∀ q, z.2 = some q ↔ Bears a b t q)
  writes : ∀ q : Layout.Request, q.body.numerical → Output s a b c q
  exampleProof : ∀ mode, Second.Given mode s a b c (.every (.all shift.comprehension))
  sound : ∀ mode φ, Second.Given mode s a b c φ → Sentence a b mode φ
  limitation : ∀ mode, Sentence a b mode truth.comprehension.deny ∧
    ¬Second.Given mode s a b c truth.comprehension.deny ∧
    ¬Second.Given mode s a b c truth.comprehension

theorem at_stage : Stage s a b c :=
  ⟨h,fun _ => classify h,fun _ e => by
      obtain ⟨k,l⟩ := eligible h e
      obtain ⟨_,g,_⟩ := classify h l
      exact ⟨_,g,exact_roles h k l g⟩,
    output h,fun m => (Second.exactly h _ _).mpr ⟨(shiftProof m).proof⟩,
    fun _ _ => accepted h,missed h⟩

omit h

def Available (s : Laws I) :=
  ∃ (t : Laws (Option I)) (u : Laws (Option (Option I))) (v : Laws (Option (Option (Option I)))),
    Extends s t ∧ Extends t u ∧ Extends u v ∧ Stage v (some (some none)) (some none) none

theorem from_any (s : Laws I) : Available s := by
  obtain ⟨t,u,v,k,l,o,r⟩ := Start.from_any s
  exact ⟨t,u,v,k,l,o,at_stage r⟩

theorem from_nothing : Available (blank Empty (by simp)) := from_any _

end ReasonProblem.Presence
