import ReasonProof.StabilityRule

/-! Apply the general rule to the exact legal records of the space paper. -/
namespace ReasonProof.StabilityRule
open ReasonSpace.Paper ReasonProblem Completions Possibility
variable {J T : Type} [Fintype J]
variable (r : T → List (Entry J))

def requirements (i : T) := Matches (r i)
def completes (s : Laws J) := ∀ i, Matches (r i) s

theorem impossible :
    Refuted (requirements r) [] ↔ ¬ ∃ s, completes r s :=
  exact_refutation _ (fun i => excludes (r i))

abbrev Reply := {p : Bool × Bool // p.1 = true ∨ p.2 = true}

def record (q : Question J) (a : Reply) : Entry J :=
  ⟨q.p, q.x, q.y, q.ok, a.val.1, a.val.2, a.property⟩

def withAnswer (q : Question J) (a : Reply) : Option T → List (Entry J)
  | none => [record q a]
  | some i => r i

def rejects (q : Question J) (a : Reply) :=
  Refuted (requirements (withAnswer r q a)) []

theorem rejects_iff (q : Question J) (a : Reply) :
    rejects r q a ↔ ¬∃ s, completes r s ∧ (record q a).holds s.r := by
  refine (impossible _).trans (not_congr ?_)
  constructor
  · rintro ⟨s, h⟩
    exact ⟨s, fun i => h (some i), h none _ (.head _)⟩
  rintro ⟨s, h, k⟩
  refine ⟨s, ?_⟩
  rintro (_|i)
  · intro e m
    have eq : e = record q a := List.mem_singleton.mp m
    exact eq.symm ▸ k
  exact h i

theorem has_answer (q : Question J) (s : Laws J) : ∃ a, (record q a).holds s.r := by
  classical
  let f := decide (s.r q.p q.x q.y)
  let b := decide (s.r q.p q.y q.x)
  have u : f = true ↔ s.r q.p q.x q.y := decide_eq_true_iff
  have v : b = true ↔ s.r q.p q.y q.x := decide_eq_true_iff
  exact ⟨⟨(f, b), (s.total q.ok).imp u.mpr v.mpr⟩, u, v⟩

theorem unique (q : Question J) (s : Laws J) {a b : Reply}
    (x : (record q a).holds s.r) (y : (record q b).holds s.r) : a = b := by
  have same (i j : Bool) (h : i = true ↔ j = true) : i = j := by
    cases i <;> cases j <;> simp_all
  exact Subtype.ext (Prod.ext (same _ _ (x.1.trans y.1.symm)) (same _ _ (x.2.trans y.2.symm)))

/-- Consistency is a separate part of the meaning of a forced answer. -/
def forces (q : Question J) (a : Reply) :=
  (∃ s, completes r s) ∧ ∀ s, completes r s → (record q a).holds s.r

theorem forces_iff (q : Question J) (a : Reply) :
    forces r q a ↔ (∃ s, completes r s) ∧ ∀ b, b ≠ a → rejects r q b := by
  constructor
  · rintro ⟨h, k⟩
    refine ⟨h, fun b ne => (rejects_iff _ _ _).mpr ?_⟩
    rintro ⟨s, m, p⟩
    exact ne (unique _ s p (k s m))
  rintro ⟨h, k⟩
  refine ⟨h, ?_⟩
  intro s m
  obtain ⟨b, p⟩ := has_answer q s
  by_cases e : b = a
  · exact e ▸ p
  exact ((rejects_iff _ _ _).mp (k b e) ⟨s, m, p⟩).elim

end ReasonProof.StabilityRule
