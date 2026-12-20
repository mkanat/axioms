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

open ReasonSpace.Term

def Arrow.legal (e : Arrow I) :=
  Permitted (point e.subject) (point e.first) (point e.second)

def Arrow.holds (e : Arrow I) (r : Answers I) : Prop :=
  let f := r (point e.subject) (point e.first) (point e.second)
  let b := r (point e.subject) (point e.second) (point e.first)
  f ∧ if e.strict then ¬b else b

omit [DecidableEq I] in
theorem Arrow.read {V : Type} [NormedAddCommGroup V] [InnerProductSpace ℝ V]
    {r : Answers I} {p : I → V} (rep : r = drawingAnswers p)
    (e : Arrow I) (ok : e.legal) :
    e.holds r ↔ Rel e.strict (dist (p e.subject) (p e.first)) (dist (p e.subject) (p e.second)) := by
  have rev : Permitted (point e.subject) (point e.second) (point e.first) := by
    obtain ⟨u,v,w,i,j,k,a,b,c,h,l,m⟩ := ok
    exact ⟨v,u,fun t => w t.symm,i,k,j,a,c,b,l,h,m.symm⟩
  unfold Arrow.legal at ok
  cases he : e.strict <;>
    simp only [rep, Arrow.holds, drawingAnswers, he, ok, rev, true_and, ReasonSpace.Term.eval,
      Rel, Bool.false_eq_true, ite_false, ite_true]
  · exact le_antisymm_iff.symm
  exact lt_iff_le_not_ge.symm

/-- Any completion satisfying the book gives the answer returned by replay.
Existence of a completion is a separate premise for calling an answer forced. -/
theorem answer [Finite I] {book : Array (Arrow I)} {path : List Nat} {q : Arrow I}
    (legal : q.legal)
    (ok : replay book (q.subject, q.second) (q.subject, q.first) path = some q.strict)
    {r : Answers I} (rules : Rules r) (valid : ∀ e ∈ book, e.holds r) : q.holds r := by
  obtain ⟨V, grp, ip, _, _, p, _, rep⟩ := rules.representation
  apply (Arrow.read rep q legal).mpr
  apply replay_sound (fun v => dist (p v.1) (p v.2)) (fun _ => dist_comm _ _) _ ok
  intro e mem
  have g := valid e mem
  exact (Arrow.read rep e (rules.domain g.1)).mp g

omit [DecidableEq I] in
theorem midpoint_answer [Fintype I] (s : Laws I) {a b c : I} {d : W I}
    (m : s.M (atom a) (atom b) (atom c)) (legal : Ask d (atom b) (two a c)) :
    s.tie d (atom b) (two a c) := by
  obtain ⟨V, grp, ip, _, _, p, h⟩ := s.representation
  apply (h.tie legal).mpr
  rw [two, mark_pair, (h.mid (s.domain m.1.1) (s.domain m.2.1)).mp m]

end ReasonProof
