import RelationalCrypto.Creation

/-! Models of the comparison rules. Length values here belong to the model builder. -/

namespace RelationalCrypto

namespace Comparison

/-- Build a model by comparing measurements of pairs. The abstract interface exposes only
the comparison. -/
def ofMeasure {P M : Type*} [LinearOrder M] (f : P × P → M)
    (swap : ∀ a b, f (a,b) = f (b,a)) (diag : ∀ a b, f (a,a) = f (b,b))
    (pos : ∀ {a b}, a ≠ b → f (a,a) < f (a,b)) : Comparison P where
  lt p q := f p < f q
  decidableLt _ _ := inferInstance
  order := {
    irrefl := fun p => lt_irrefl (f p)
    trans := fun _ _ _ => lt_trans
    incomp_trans := by
      intro p q r ⟨hpq, hqp⟩ ⟨hqr, hrq⟩
      exact ⟨not_lt_of_ge (_root_.le_trans (le_of_not_gt hqr) (le_of_not_gt hpq)),
             not_lt_of_ge (_root_.le_trans (le_of_not_gt hqp) (le_of_not_gt hrq))⟩ }
  reverse a b := by simp [Tied, swap a b]
  diagonal a b := by simp [Tied, diag a b]
  positive := pos

end Comparison

namespace Discrete

variable {P : Type*} [DecidableEq P]

def length (p : P × P) : Nat := if p.1 = p.2 then 0 else 1

def comparison (P : Type*) [DecidableEq P] : Comparison P :=
  Comparison.ofMeasure length (by intro a b; simp [length, eq_comm])
    (by simp [length]) (by intro a b h; simp [length, h])

theorem ball_of_ne {a b : P} (h : a ≠ b) : (comparison P).ball a b = Set.univ := by
  ext x
  change (comparison P).Le (a,x) (a,b) ↔ True
  rw [(comparison P).le_iff]
  change (¬ length (a,b) < length (a,x)) ↔ True
  simp [length, h]
  split <;> decide

theorem between_iff {a b c : P} : (comparison P).Between a b c ↔ a = b ∨ b = c := by
  constructor
  · intro h
    by_cases hab : a = b
    · exact Or.inl hab
    · apply Or.inr
      by_contra hbc
      apply hab
      apply (comparison P).between_iff.mp h a ((comparison P).center_mem a b)
      simp [ball_of_ne (Ne.symm hbc)]
  · rintro (rfl | rfl)
    · exact (comparison P).between_left _ _
    · exact (comparison P).between_right _ _

theorem no_midpoint {a c : P} (h : a ≠ c) :
    ¬ ∃ b, (comparison P).Between a b c ∧ (comparison P).Congruent (b,a) (b,c) := by
  rintro ⟨b, hb, eq⟩
  rcases between_iff.mp hb with rfl | rfl
  · exact h ((comparison P).congruent_diagonal_iff.mp
             ((comparison P).congruent_equivalence.symm eq))
  · exact h ((comparison P).congruent_diagonal_iff.mp eq).symm

/-- Attempt to extend a nonzero segment AB one more copy beyond B (§4.3). -/
theorem no_extension {a b : P} (h : a ≠ b) :
    ¬ ∃ x, (comparison P).Between a b x ∧ (comparison P).Congruent (b,x) (a,b) := by
  rintro ⟨x, hx, eq⟩
  obtain rfl := (between_iff.mp hx).resolve_left h
  exact h ((comparison P).congruent_diagonal_iff.mp ((comparison P).congruent_equivalence.symm eq))

theorem three_point_counterexample :
    ¬ ∃ x : Fin 3, (comparison (Fin 3)).Between 0 1 x ∧
                    (comparison (Fin 3)).Congruent (1,x) (0,1) :=
  no_extension (by decide)

end Discrete

namespace MidpointAtCreation

/-- Labels 0 and 1 are the endpoints. The self-pairs, the endpoint pair, and
all remaining pairs occupy the three ranks specified by the example in §4.3. -/
private def rank (p : Fin 4 × Fin 4) : Nat :=
  if p.1 = p.2 then 0 else if p.1 < 2 ∧ p.2 < 2 then 2 else 1

def fourPoints : Comparison (Fin 4) :=
  Comparison.ofMeasure rank (by decide) (by decide) (by decide)

def threePoints := Creation.restrict fourPoints Fin.castSuccEmb

theorem old_comparisons (a b c d : Fin 3) :
    fourPoints.lt (a.castSucc, b.castSucc) (c.castSucc, d.castSucc) ↔
      threePoints.lt (a,b) (c,d) := Iff.rfl

/-- After creating point 2, it is the unique equidifferent point between the endpoints. -/
theorem unique_midpoint : ∀ b : Fin 3,
    threePoints.Between 0 b 1 ∧ threePoints.Congruent (b,0) (b,1) ↔ b = 2 := by
  simp only [Comparison.between_iff, Comparison.ball, Set.mem_setOf_eq, Comparison.le_iff,
    Comparison.Congruent, Tied]
  letI := threePoints.decidableLt
  decide

/-- Point 3 ties point 2 at both centers, destroying the old betweenness witness. -/
theorem midpoint_lost :
    fourPoints.Congruent (0,3) (0,2) ∧ fourPoints.Congruent (1,3) (1,2) ∧
      ¬ fourPoints.Between 0 2 1 := by
  simp only [Comparison.between_iff, Comparison.ball, Set.mem_setOf_eq, Comparison.le_iff,
    Comparison.Congruent, Tied]
  letI := fourPoints.decidableLt
  decide

end MidpointAtCreation
end RelationalCrypto
