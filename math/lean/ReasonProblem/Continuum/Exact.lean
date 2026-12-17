import ReasonProblem.Continuum.Neighborhood

/-! Classify finite evidence for a predicate of the value, with no
restriction to the particular questions used by our reader. -/
namespace ReasonProblem.Continuum
open Continuum.Order StabilitySearch Completions Evidence Possibility
noncomputable section

def DecidedAt (P : Number → Prop) (x : Number) :=
  ∃ a b, inside a b x ∧ ∀ y, inside a b y → (P x ↔ P y)

def EvidenceFor (P : Number → Prop) :=
  Observable inspectAll (fun s => P (number s)) ∧
  Observable inspectAll (fun s => ¬P (number s))

theorem observed (P : Number → Prop) :
    Observable inspectAll (fun s => P (number s)) ↔
      ∀ x, P x → ∃ a b, inside a b x ∧ ∀ y, inside a b y → P y := by
  constructor
  · intro h x e
    obtain ⟨qs,g⟩ := h (give x) (by simpa only [recovers] using e)
    obtain ⟨a,b,t,m⟩ := neighborhood x qs
    exact ⟨a,b,t,fun y k => by simpa only [recovers] using g (give y) (m y k)⟩
  intro h s e
  obtain ⟨a,b,t,m⟩ := h (number s) e
  obtain ⟨qs,g⟩ := observable_interval a b s t
  exact ⟨qs,fun y k => m _ (g y k)⟩

theorem exactly (P : Number → Prop) :
    EvidenceFor P ↔ ∀ x, DecidedAt P x := by
  unfold EvidenceFor
  rw [observed P,observed (fun x => ¬P x)]
  constructor
  · rintro ⟨p,n⟩ x
    by_cases h : P x
    · obtain ⟨a,b,t,m⟩ := p x h
      exact ⟨a,b,t,fun y k => ⟨fun _ => m y k,fun _ => h⟩⟩
    obtain ⟨a,b,t,m⟩ := n x h
    exact ⟨a,b,t,fun y k => iff_of_false h (m y k)⟩
  intro h
  constructor
  · intro x p
    obtain ⟨a,b,t,m⟩ := h x
    exact ⟨a,b,t,fun y k => (m y k).mp p⟩
  intro x n
  obtain ⟨a,b,t,m⟩ := h x
  exact ⟨a,b,t,fun y k => mt (m y k).mpr n⟩

theorem necessary {P : Number → Prop} {S : Type} {f : Rule I S} {z : S}
    (total : ∀ s : Line, ∃ b, Decision.Returns inspectAll f s z b)
    (correct : ∀ s b, Decision.Returns inspectAll f s z b → (b = true ↔ P (number s))) :
    EvidenceFor P := Decision.necessary total correct

theorem one_read {P : Number → Prop} (q : Request)
    (h : ∀ x, x.yes q ↔ P x) : EvidenceFor P := by
  have each (s : Line) : look s.val q.address = true ↔ P (number s) := h (number s)
  constructor
  · intro s p
    exact ⟨per s.val q.address,fun t a =>
      (each t).mp ((evidence q.address a).symm.trans ((each s).mpr p))⟩
  intro s n
  exact ⟨per s.val q.address,fun t a p =>
    n ((each s).mp ((evidence q.address a).trans ((each t).mpr p)))⟩

theorem threshold (c : Number) :
    EvidenceFor (fun x => c < x) ↔ ∃ q : ℚ, (q : Number) = c := by
  constructor
  · intro h
    obtain ⟨a,b,t,g⟩ := (exactly _).mp h c
    refine ⟨b,le_antisymm (le_of_not_gt fun r => ?_) t.2⟩
    exact (lt_irrefl c) ((g b ⟨t.1.trans r,le_rfl⟩).mpr r)
  rintro ⟨q,rfl⟩
  exact one_read (ask q) fun x => reads_lt x q

theorem reversed (c : Number) : ¬EvidenceFor (fun x => x < c) := by
  intro h
  obtain ⟨a,b,t,g⟩ := (exactly _).mp h c
  obtain ⟨y,l,r⟩ := exists_between t.1
  exact (lt_irrefl c) ((g y ⟨l,r.le.trans t.2⟩).mpr r)

end
end ReasonProblem.Continuum
