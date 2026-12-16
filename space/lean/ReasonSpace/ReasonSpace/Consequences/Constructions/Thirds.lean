import ReasonSpace.Consequences.Constructions.Steps

/-! §36. Use the same candidate enumeration as bisection, with a different
pair of tie tests. The Observer only needs identities and the two answers. -/
namespace ReasonSpace.Paper.FiniteSearch
variable {I : Type} [Fintype I] {s : Laws I} {a b : I}

theorem third_legal (q : Test I) :
    Ask (atom q.t) (atom q.a) (two q.t q.b) ∧
    Ask (atom q.a) (atom q.t) (pair (atom q.a) (two q.t q.b)) :=
  third_questions q.at' q.ab q.tb

def ThirdAnswers (s : Laws I) (bits : Test I → Bool × Bool) :=
  ∀ q, ((bits q).1 = true ↔ s.tie (atom q.t) (atom q.a) (two q.t q.b)) ∧
       ((bits q).2 = true ↔ s.tie (atom q.a) (atom q.t) (pair (atom q.a) (two q.t q.b)))

variable [DecidableEq I] {bits : Test I → Bool × Bool}

private theorem scan_thirds (ok : ThirdAnswers s bits) (ab : a ≠ b) (xs : List I) :
    match (scan .bisect a b ab xs).run bits with
    | some t => s.M (atom a) (atom t) (two t b)
    | none => ∀ i ∈ xs, ¬ s.M (atom a) (atom i) (two i b) := by
  induction xs with
  | nil => simp [scan,Tree.run]
  | cons i xs ih =>
    have skip (miss : ¬ s.M (atom a) (atom i) (two i b)) :
        match (scan .bisect a b ab xs).run bits with
        | some t => s.M (atom a) (atom t) (two t b)
        | none => ∀ j ∈ i :: xs, ¬ s.M (atom a) (atom j) (two j b) := by
      cases e : (scan .bisect a b ab xs).run bits <;> rw [e] at ih
      · exact List.forall_mem_cons.mpr ⟨miss,ih⟩
      exact ih
    rw [scan]
    by_cases ai : a = i
    · rw [dite_eq_left ai]
      exact skip fun m => (s.domain m.1.1).px (congrArg atom ai.symm)
    rw [dite_eq_right ai]
    by_cases bi : b = i
    · rw [dite_eq_left bi]
      exact skip fun m => (s.domain m.1.1).py (by rw [two,bi,pair_self])
    rw [dite_eq_right bi,Tree.run]
    let q := test .bisect a b i ab ai bi
    have hit : ((bits q).1 && (bits q).2) = true ↔ s.M (atom a) (atom i) (two i b) := by
      rw [Bool.and_eq_true,(ok q).1,(ok q).2]
      rfl
    by_cases h : s.M (atom a) (atom i) (two i b)
    · rw [ite_eq_left (hit.mpr h)]; exact h
    rw [ite_eq_right (mt hit.mp h)]
    exact skip h

/-- Every consistent branch either identifies a third or certifies that
no existing label qualifies and the two ties can be requested on creation.
Budget two questions per listed candidate plus two for creation. -/
theorem third_search (ok : ThirdAnswers s bits) (ab : a ≠ b) (xs : List I)
    (nodup : xs.Nodup) (full : ∀ i, i ∈ xs) :
    let tree := scan .bisect a b ab xs
    tree.bound + 2 ≤ 2 * Fintype.card I + 2 ∧
    match tree.run bits with
    | some t => s.M (atom a) (atom t) (two t b)
    | none => (∀ i, ¬ s.M (atom a) (atom i) (two i b)) ∧
      ∃ next : Laws (Option I), Extends s next ∧
        next.M (atom (some a)) (atom none) (two none (some b)) := by
  dsimp only
  constructor
  · have k := bound .bisect a b xs
    rw [choose,dite_eq_right ab] at k
    have := nodup.length_le_card
    omega
  have g := scan_thirds ok ab xs
  cases e : (scan .bisect a b ab xs).run bits <;> rw [e] at g
  · have miss := fun i => g i (full i)
    exact ⟨miss,(s.third_possible ab).resolve_left (fun ⟨i,m⟩ => miss i m)⟩
  exact g

end ReasonSpace.Paper.FiniteSearch
