import Mathlib.Tactic.ByContra
import ObserverAxioms

/-! Pair comparisons and the induced total preorder (space §2.1). -/

namespace ObserverAxioms.Comparison

variable {P : Type*} (C : Comparison P)

theorem congruent_equivalence : Equivalence C.Congruent where
  refl p := ⟨C.order.irrefl p, C.order.irrefl p⟩
  symm h := ⟨h.2, h.1⟩
  trans := C.order.incomp_trans _ _ _

theorem lt_or_tied_or_gt (p q : P × P) :
    C.lt p q ∨ C.Congruent p q ∨ C.lt q p := by
  let := C.decidableLt
  by_cases h : C.lt p q
  · exact Or.inl h
  by_cases h' : C.lt q p
  · exact Or.inr (Or.inr h')
  · exact Or.inr (Or.inl ⟨h, h'⟩)

theorem lt_asymm {p q : P × P} (h : C.lt p q) : ¬ C.lt q p :=
  fun h' => C.order.irrefl p (C.order.trans _ _ _ h h')

/-- Read the ordinal comparison of two pairs using the observer's Axiom 4 decision. -/
def comparePairs (p q : P × P) : Ordering :=
  letI := C.decidableLt
  if C.lt p q then .lt else if C.lt q p then .gt else .eq

theorem comparePairs_spec (p q : P × P) :
    (C.comparePairs p q = .lt ↔ C.lt p q) ∧
    (C.comparePairs p q = .eq ↔ C.Congruent p q) ∧
    (C.comparePairs p q = .gt ↔ C.lt q p) := by
  rcases C.lt_or_tied_or_gt p q with h | h | h
  · simp [comparePairs, Tied, h, C.lt_asymm h]
  · simp [comparePairs, Tied, h.1, h.2]
  · simp [comparePairs, Tied, h, C.lt_asymm h]

theorem lt_congr {p p' q q' : P × P} (hp : C.Congruent p p')
    (hq : C.Congruent q q') : C.lt p q ↔ C.lt p' q' := by
  have replace : ∀ {s s' t t'}, C.Congruent s s' → C.Congruent t t' →
      C.lt s t → C.lt s' t' := by
    intro s s' t t' hs ht h
    have h₁ : C.lt s' t := by
      rcases C.lt_or_tied_or_gt s' t with h' | tie | rev
      · exact h'
      · exact False.elim ((C.congruent_equivalence.trans hs tie).1 h)
      · exact False.elim (hs.1 (C.order.trans _ _ _ h rev))
    rcases C.lt_or_tied_or_gt s' t' with h' | tie | rev
    · exact h'
    · exact False.elim ((C.congruent_equivalence.trans tie
                          (C.congruent_equivalence.symm ht)).1 h₁)
    · exact False.elim (ht.2 (C.order.trans _ _ _ rev h₁))
  exact ⟨replace hp hq, replace (C.congruent_equivalence.symm hp)
                              (C.congruent_equivalence.symm hq)⟩

theorem congruent_diagonal_iff {a b c : P} :
    C.Congruent (a,b) (c,c) ↔ a = b := by
  constructor
  · intro h
    by_contra ne
    exact (C.congruent_equivalence.trans h (C.diagonal c a)).2 (C.positive ne)
  · rintro rfl
    exact C.diagonal _ _

def Le (p q : P × P) : Prop := C.lt p q ∨ C.Congruent p q

theorem le_iff {p q : P × P} : C.Le p q ↔ ¬ C.lt q p := by
  constructor
  · rintro (h | h)
    · exact C.lt_asymm h
    · exact h.2
  · intro h
    rcases C.lt_or_tied_or_gt p q with hp | ht | hq
    · exact Or.inl hp
    · exact Or.inr ht
    · exact False.elim (h hq)

theorem le_refl (p : P × P) : C.Le p p := Or.inr (C.congruent_equivalence.refl p)

theorem le_trans {p q r : P × P} (hp : C.Le p q) (hq : C.Le q r) : C.Le p r := by
  rcases hp with h | h <;> rcases hq with k | k
  · exact Or.inl (C.order.trans _ _ _ h k)
  · exact Or.inl ((C.lt_congr (C.congruent_equivalence.refl p) k).mp h)
  · exact Or.inl ((C.lt_congr h (C.congruent_equivalence.refl r)).mpr k)
  · exact Or.inr (C.congruent_equivalence.trans h k)

theorem le_total (p q : P × P) : C.Le p q ∨ C.Le q p := by
  rcases C.lt_or_tied_or_gt p q with h | h | h
  · exact Or.inl (Or.inl h)
  · exact Or.inl (Or.inr h)
  · exact Or.inr (Or.inl h)

end ObserverAxioms.Comparison

namespace RelationalSpace
export ObserverAxioms (Comparison Tied)
end RelationalSpace

namespace RelationalSpace.Comparison
export ObserverAxioms.Comparison
  (mk rec recOn casesOn lt decidableLt decidableCongruent order reverse diagonal positive PreservesRanking
   Congruent congruent_equivalence lt_or_tied_or_gt lt_asymm comparePairs comparePairs_spec
   lt_congr congruent_diagonal_iff Le le_iff le_refl le_trans le_total)
end RelationalSpace.Comparison
