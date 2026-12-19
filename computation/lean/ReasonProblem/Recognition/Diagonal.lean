import ReasonProblem.Recognition.Countable
import ReasonProblem.Recognition.Families

/-! Given disjoint regions, decide which of them to include by
diagonalizing against every written list, once with each sign. -/
namespace ReasonProblem.Recognition
open ReasonSpace.Paper Completions Possibility Evidence
noncomputable section
open Classical
variable {J : Type} [Fintype J] {C : Laws J → Prop}

def Eludes (C P : Laws J → Prop) :=
  (¬Recognized C (fun _ => P)) ∧ ¬Recognized C (fun _ s => ¬P s)

def marks (D : ℕ → Laws J → Prop) (pick : ℕ → Prop) (s : Laws J) :=
  ∃ i, D i s ∧ pick i

theorem diagonal (q : Question J) (D : ℕ → Laws J → Prop)
    (hit : ∀ i, ∃ s, C s ∧ D i s)
    (apart : ∀ i j s, D i s → D j s → i = j) :
    ∃ pick, Eludes C (marks D pick) := by
  choose point good inside using hit
  let B := {p : Book J // Written p}
  let _ : Countable B := books
  obtain ⟨p,w,_⟩ := nothing (C := C) q
  let _ : Nonempty B := ⟨⟨p,w⟩⟩
  obtain ⟨f,onto⟩ := exists_surjective_nat (B × Bool)
  let pick (i : ℕ) := (∃ k, Pass (f i).1.val (point i) (0,k)) ↔ (f i).2 = true
  have at_point (i) : marks D pick (point i) ↔ pick i := by
    constructor
    · rintro ⟨j,h,t⟩
      exact apart j i _ h (inside i) ▸ t
    exact fun t => ⟨i,inside i,t⟩
  refine ⟨pick,?_,?_⟩
  · intro yes
    obtain ⟨a,u,l⟩ := (recognition q).mp yes
    obtain ⟨i,e⟩ := onto (⟨a,u⟩,false)
    have k := l 0 (point i) (good i)
    simp only [at_point,pick,e,Bool.false_eq_true,iff_false] at k
    tauto
  intro no
  obtain ⟨a,u,l⟩ := (recognition q).mp no
  obtain ⟨i,e⟩ := onto (⟨a,u⟩,true)
  have k := l 0 (point i) (good i)
  simp only [at_point,pick,e,iff_true] at k
  tauto

theorem marks_open {D : ℕ → Laws J → Prop}
    (o : ∀ i, Observable answer (D i)) (pick : ℕ → Prop) :
    Observable answer (marks D pick) := by
  rintro s ⟨i,a,b⟩
  obtain ⟨l,t⟩ := o i s a
  exact ⟨l,fun x g => ⟨i,t x g,b⟩⟩

end
end ReasonProblem.Recognition
