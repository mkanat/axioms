import ReasonProblem.Ground.Examples

/-! Two individuals are necessary and sufficient for a legal
inscription of every arithmetic question that keeps the answers
well defined. This concerns denotation. Asking a comparison about
an opaque input has a separate Participation condition. -/
namespace ReasonProblem.Ground
open ReasonSpace ReasonSpace.Paper Current Written Questions Inscription
open Numerals (Numeral wrap)
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

variable {I J V W : Type} {a b : I}

def Two (I : Type) := ∃ a b : I, a ≠ b

theorem first_pair {x : Term I} (h : Legal x) :
    (∃ i, x = .point i) ∨ Two I := by
  induction h with
  | single i => exact .inl ⟨i,rfl⟩
  | group _ _ g l r =>
    right
    rcases l with ⟨a,rfl⟩|w
    · rcases r with ⟨b,rfl⟩|w
      · exact ⟨a,b,fun e => g (e ▸ Regroup.refl _)⟩
      exact w
    exact w

theorem participants {x y : Term I} (h : Legal x) (g : Legal y) (d : ¬Regroup x y) :
    Two I := by
  rcases first_pair h with ⟨a,rfl⟩|w
  · rcases first_pair g with ⟨b,rfl⟩|w
    · exact ⟨a,b,fun e => d (e ▸ Regroup.refl _)⟩
    exact w
  exact w

theorem contrary (m : Mode) {F : Clause → Term I} (c : Compatible m F) :
    ¬Regroup (F never) (F always) := by
  intro e
  have p : m.interprets always.2 (bind absent zero) := by
    have k := m.includeProof (rfl : zero = zero)
    cases m <;> exact k
  have q := (m.asks_write never zero).mp
    ((c never always e zero).mpr ((m.asks_write always zero).mpr p))
  apply m.refuted
  cases m <;> exact q

theorem harmful (ab : a ≠ b) (m : Mode) :
    ¬Preserves a b m (fun _ => tagged a b never) :=
  fun h => contrary m (necessary ab (fun _ => legal_tag ab _) h) (.refl _)

theorem minimum (I : Type) (m : Mode) :
    (∃ F : Clause → Term I, (∀ p, Legal (F p)) ∧ Compatible m F) ↔ Two I := by
  constructor
  · rintro ⟨F,l,c⟩
    exact participants (l _) (l _) (contrary m c)
  rintro ⟨a,b,e⟩
  exact ⟨tagged a b,legal_tag e,necessary e (legal_tag e) (separate e m)⟩

end ReasonProblem.Ground
