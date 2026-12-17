import ReasonProof.Switch

/-! Why knowing every reachable answer differs from predicting the next one. -/
namespace ReasonProof.Timing
open ReasonSpace.Paper Reuse Records

/-- Positions in a proof. All three questions refer to the same present individuals. -/
def ask (s : Laws (Fin 3)) (_ : Unit) (i : Fin 3) :=
  if i = 0 then Switch.first s else if i = 1 then Switch.second s
  else s.favors (atom 0) (atom 2) (atom 1)

def next (i j : Fin 3) := (i = 0 ∧ j = 1) ∨ (i = 1 ∧ j = 2)

def immediate (s : Laws (Fin 3)) :=
  ∀ i j k, Same (ask s) i j → next j k → ∃ l, next i l ∧ Same (ask s) l k

theorem example_exists :
    ∃ s, Enough (ask s) next ∧ ¬immediate s := by
  obtain ⟨⟨s, b⟩, h⟩ := Switch.states.1
  have yes : Switch.first s ∧ Switch.second s := by
    cases b
    · exact h
    · exact ⟨h.2, h.1⟩
  have a : ask s () 0 := yes.1
  have b : ask s () 1 := yes.2
  have c : ¬ask s () 2 := fun k => yes.1.2 k.1
  have same : Same (ask s) 0 1 := fun _ => iff_of_true a b
  have u : next 0 1 := .inl ⟨rfl, rfl⟩
  have v : next 1 2 := .inr ⟨rfl, rfl⟩
  refine ⟨s, (enough_iff _ _).mpr ?_, ?_⟩
  · intro i j k e step
    rcases step with ⟨rfl, rfl⟩|⟨rfl, rfl⟩
    · exact ⟨i, beginAt _ _ rfl, trans _ e same⟩
    fin_cases i
    · exact ⟨2, continueAt _ _ (continueAt _ _ (beginAt _ _ rfl) u) v, refl _ _⟩
    · exact ⟨2, continueAt _ _ (beginAt _ _ rfl) v, refl _ _⟩
    · exact (c ((e ()).mpr b)).elim
  intro follows
  obtain ⟨l, go, q⟩ := follows 0 1 2 same v
  rcases go with ⟨_, rfl⟩|⟨bad, _⟩
  · exact c ((q ()).mp b)
  exact (show (0 : Fin 3) ≠ 1 by decide) bad

end ReasonProof.Timing
