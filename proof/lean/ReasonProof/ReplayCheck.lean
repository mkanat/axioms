import ReasonProof.Check
import Proof

namespace ReasonProof.Path
open ReasonSpace.Paper
variable {I : Type} [DecidableEq I]
abbrev Handler (I : Type) := I × I → Option Bool
variable (book : Array (Arrow I)) (goal : I × I)

def finish : Handler I :=
  fun u => if matchesPair u goal then some false else none

def next (i : Nat) (k : Handler I) : Handler I :=
  fun u => do
    let e ← book[i]?
    guard (matchesPair u (e.subject, e.first))
    let later ← k (e.subject, e.second)
    return e.strict || later

abbrev Written := Check.Written ([] : List Nat) List.cons
abbrev Result := Check.Result ([] : List Nat) List.cons (finish goal) (next book)

theorem unique_result (p : List Nat) :
    Written p ↔ ∃ y, Result book goal p y ∧ ∀ b, Result book goal p b → b = y :=
  Check.result_iff _ _ _ _ (fun _ _ e => by cases e)
    (fun _ _ _ _ => List.cons.inj) p

theorem relates {a b c : ℝ} {x y : Bool} (h : Rel x a b) (k : Rel y b c) :
    Rel (x || y) a c := by
  cases x <;> cases y
  · exact Eq.trans h k
  · exact lt_of_eq_of_lt h k
  · exact lt_of_lt_of_eq h k
  exact lt_trans h k

theorem sound (measure : I × I → ℝ) (flip : ∀ v, measure v.swap = measure v)
    (valid : ∀ e ∈ book, Rel e.strict (measure (e.subject, e.first)) (measure (e.subject, e.second))) :
    ∀ p k, Result book goal p k →
      ∀ u b, k u = some b → Rel b (measure u) (measure goal) := by
  have same (a b : I × I) (h : matchesPair a b = true) : measure a = measure b := by
    simp only [matchesPair, decide_eq_true_eq] at h
    rcases h with rfl | rfl
    · rfl
    · exact flip _
  refine Check.verify ([] : List Nat) List.cons (finish goal) (next book) (fun _ k => ∀ u b, k u = some b → Rel b (measure u) (measure goal)) ?_ ?_
  · intro u b ok
    simp only [finish] at ok
    split at ok
    · cases ok
      exact same _ _ (by assumption)
    contradiction
  intro i p k good u b ok
  cases he : book[i]? with
  | none => simp [next, he] at ok
  | some e =>
    by_cases h : matchesPair u (e.subject, e.first) = true
    · cases ht : k (e.subject, e.second) with
      | none => simp [next, he, h, ht, guard] at ok
      | some t =>
        simp [next, he, h, ht, guard] at ok
        subst b
        rw [same _ _ h]
        exact relates (valid e (Array.mem_of_getElem? he)) (good _ _ ht)
    · simp [next, he, h, guard] at ok

/-- Agreement is a consequence of the two equations for the actual program. -/
theorem agrees : ∀ p y, Result book goal p y → (fun u => replay book goal u p) = y :=
  Check.agrees _ _ _ _ (fun p u => replay book goal u p) rfl (fun _ _ => rfl)

theorem runs (p : List Nat) (h : Written p) :
    Result book goal p (fun u => replay book goal u p) := by
  obtain ⟨y, e⟩ := Check.total _ _ (finish goal) (next book) p h
  exact (agrees book goal _ _ e).symm ▸ e

theorem answer [Fintype I] {p : List Nat} {q : Arrow I} (h : Written p)
    (legal : Ask (atom q.subject) (atom q.first) (atom q.second))
    (ok : replay book (q.subject, q.second) (q.subject, q.first) p = some q.strict)
    (s : Laws I) (valid : ∀ e ∈ book, e.holds s) : q.holds s := by
  obtain ⟨V, grp, ip, _, _, points, g⟩ := s.representation
  let len := fun v : I × I => dist (points v.1) (points v.2)
  have readArrow (e : Arrow I) (a : Ask (atom e.subject) (atom e.first) (atom e.second)) :
      e.holds s ↔ Rel e.strict (len (e.subject, e.first)) (len (e.subject, e.second)) := by
    cases he : e.strict <;> simp [Arrow.holds, Rel, he, g.tie a, g.favors a, len]
  apply (readArrow q legal).mpr
  refine sound book (q.subject, q.second) len (fun _ => dist_comm ..) ?_ p _
    (runs _ _ p h) (q.subject, q.first) _ ok
  intro e mem
  have r := valid e mem
  have a : Ask (atom e.subject) (atom e.first) (atom e.second) := by
    unfold Arrow.holds at r
    split at r <;> exact s.domain r.1
  exact (readArrow e a).mp r

def sample : Array (Arrow Nat) := #[⟨0, 1, 2, true⟩, ⟨2, 0, 1, true⟩]

/-- Both paths are finished writings. The invalid index gives a definite
rejection, even though the first step is valid. -/
theorem examples :
    (∃ k, Result sample (1, 2) [0, 1] k ∧ k (1, 0) = some true) ∧
    (∃ k, Result sample (1, 2) [0, 9] k ∧ k (1, 0) = none) := by
  have written (j : Nat) : Written [0, j] :=
    Check.more _ _ 0 (Check.more _ _ j (Check.empty _ _))
  exact ⟨⟨_, runs _ _ _ (written 1), by decide⟩, ⟨_, runs _ _ _ (written 9), by decide⟩⟩

/-- Only this comparison uses induction on Lean's old lists of indices. -/
theorem as_list (p : List Nat) : Written p := by
  induction p with
  | nil => exact Check.empty _ _
  | cons i _ prior => exact Check.more _ _ i prior

end ReasonProof.Path
