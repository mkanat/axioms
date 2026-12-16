import ReasonSpace.Consequences.Decisions.Comparisons

/-! Path replay and the midpoint example in Proof From Reason Alone.
Run in the ReasonSpace project with `lake env lean ../../../proof/lean/Proof.lean`. -/

open ReasonSpace.Paper

namespace ReasonProof

variable {I : Type} [DecidableEq I]

/-- Index each strict decision once, each tie in both directions. -/
structure Arrow (I : Type) where
  subject : I
  first : I
  second : I
  strict : Bool

def matchesPair (u v : I × I) : Bool := decide (u = v ∨ u = v.swap)

/-- A successful replay returns whether a strict step occurred. -/
def replay (book : Array (Arrow I)) (goal : I × I) :
    I × I → List Nat → Option Bool
  | u, [] => if matchesPair u goal then some false else none
  | u, i :: path => do
    let e ← book[i]?
    guard (matchesPair u (e.subject, e.first))
    let later ← replay book goal (e.subject, e.second) path
    return e.strict || later

private def exampleBook : Array (Arrow Nat) :=
  #[⟨0, 1, 2, true⟩, ⟨2, 0, 1, true⟩, ⟨1, 2, 3, false⟩]

example : replay exampleBook (1, 2) (1, 0) [0, 1] = some true := by decide
example : replay exampleBook (1, 3) (1, 2) [2] = some false := by decide
example : replay exampleBook (1, 2) (1, 0) [1] = none := by decide
example : replay exampleBook (1, 2) (1, 0) [0, 9] = none := by decide

def Rel (strict : Bool) (a b : ℝ) : Prop := if strict then a < b else a = b

private theorem chain {a b c : ℝ} {x y : Bool} (h : Rel x a b) (k : Rel y b c) :
    Rel (x || y) a c := by
  cases x <;> cases y <;> simp [Rel] at * <;> linarith

theorem replay_sound {book : Array (Arrow I)} {goal u : I × I} {path : List Nat}
    {strict : Bool} (length : I × I → ℝ) (flip : ∀ v, length v.swap = length v)
    (valid : ∀ e ∈ book, Rel e.strict (length (e.subject, e.first))
      (length (e.subject, e.second)))
    (ok : replay book goal u path = some strict) :
    Rel strict (length u) (length goal) := by
  have same (a b : I × I) (h : matchesPair a b = true) : length a = length b := by
    simp only [matchesPair, decide_eq_true_eq] at h
    rcases h with rfl | rfl
    · rfl
    · exact flip _
  induction path generalizing u strict with
  | nil =>
    simp only [replay] at ok
    split at ok
    · cases ok
      exact same _ _ (by assumption)
    · contradiction
  | cons i path ih =>
    cases he : book[i]? with
    | none => simp [replay, he] at ok
    | some e =>
      by_cases h : matchesPair u (e.subject, e.first) = true
      · cases ht : replay book goal (e.subject, e.second) path with
        | none => simp [replay, he, h, ht, guard] at ok
        | some t =>
          simp [replay, he, h, ht, guard] at ok
          subst strict
          rw [same _ _ h]
          exact chain (valid e (Array.mem_of_getElem? he)) (ih ht)
      · simp [replay, he, h, guard] at ok

variable [Fintype I]

def Arrow.holds (e : Arrow I) (s : Laws I) : Prop :=
  if e.strict then s.favors (atom e.subject) (atom e.first) (atom e.second)
  else s.tie (atom e.subject) (atom e.first) (atom e.second)

/-- Any completion satisfying the book gives the answer returned by replay.
Existence of a completion is a separate premise for calling an answer forced. -/
theorem answer {book : Array (Arrow I)} {path : List Nat} {q : Arrow I}
    (legal : Ask (atom q.subject) (atom q.first) (atom q.second))
    (ok : replay book (q.subject, q.second) (q.subject, q.first) path = some q.strict)
    (s : Laws I) (valid : ∀ e ∈ book, e.holds s) : q.holds s := by
  obtain ⟨V, grp, ip, _, _, p, h⟩ := s.representation
  let len := fun v : I × I => dist (p v.1) (p v.2)
  have readArrow (e : Arrow I) (a : Ask (atom e.subject) (atom e.first) (atom e.second)) :
      e.holds s ↔ Rel e.strict (len (e.subject, e.first)) (len (e.subject, e.second)) := by
    cases he : e.strict <;> simp [Arrow.holds, Rel, he, h.tie a, h.favors a, len]
  apply (readArrow q legal).mpr
  apply replay_sound len (fun _ => dist_comm _ _) _ ok
  intro e mem
  have g := valid e mem
  have a : Ask (atom e.subject) (atom e.first) (atom e.second) := by
    unfold Arrow.holds at g
    split at g <;> exact s.domain g.1
  exact (readArrow e a).mp g

omit [DecidableEq I] in
theorem midpoint_answer (s : Laws I) {a b c : I} {d : W I}
    (m : s.M (atom a) (atom b) (atom c)) (legal : Ask d (atom b) (two a c)) :
    s.tie d (atom b) (two a c) := by
  obtain ⟨V, grp, ip, _, _, p, h⟩ := s.representation
  apply (h.tie legal).mpr
  rw [two, mark_pair, (h.mid (s.domain m.1.1) (s.domain m.2.1)).mp m]

end ReasonProof
