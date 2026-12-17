import ReasonProblem.Quantifiers.Transfer

/-! Existence of a single lawful witness with countably many
individually observable obligations characterizes the first level. -/
namespace ReasonProblem.Quantifiers
open Possibility

variable {X S : Type} {d : S → Replies} {c : X → Replies} {P : X → Prop}

def Checks (d : S → Replies) (c : X → Replies) (P : X → Prop) :=
  ∃ O : ℕ → X × S → Prop, (∀ i, Seen (stack c d) (O i)) ∧
    ∀ x, P x ↔ ∃ s, ∀ i, O i (x,s)

theorem first (a : Valid d) (c : X → Replies) (P : X → Prop) :
    At d 1 c P ↔ Checks d c P := by
  constructor
  · intro h
    obtain ⟨Q,k,t⟩ := (across a 1 c P).mp h
    obtain ⟨O,e,g⟩ := (level_one Q).mp k
    obtain ⟨r,b,surj⟩ := a.2
    refine ⟨_,fun i => (b.join c).seen (e i),fun x => ?_⟩
    rw [t,g]
    exact ⟨by
      rintro ⟨y,u⟩
      obtain ⟨s,rfl⟩ := surj y
      exact ⟨s,u⟩,fun ⟨s,u⟩ => ⟨r s,u⟩⟩
  rintro ⟨O,e,g⟩
  exact ⟨_,(Generated.every O (fun i => .evidence _ (e i))).deny,
    fun x => by simp only [g,not_not]⟩

theorem certificates (a : Valid d) (h : Generated c P) :
    Checks d c P ∧ Checks d c (fun x => ¬P x) := by
  have g : At d 0 c P := h
  exact ⟨(first a _ _).mp (g.weaken a),(first a _ _).mp (g.complement a)⟩

end ReasonProblem.Quantifiers
