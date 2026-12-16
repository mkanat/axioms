import ReasonProblem.Ground.Normal
import ReasonProblem.Ground.Overlap
import ReasonProblem.Questions.Arguments
import ReasonProblem.Rewriting.Recognize

/-! Test either role on any supplied finite description. Equality
of written labels is used for this reading of the syntax. There is no
equality test on anonymous participants. -/
namespace ReasonProblem.Ground
open ReasonSpace ReasonSpace.Paper Current Written Questions Inscription
open Numerals (Numeral wrap)
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

variable {I J V W : Type} {a b : I}

def proposal (w : List Bool) : Clause :=
  ((Reading.unpack w).bind (Reading.read Reading.closed.more)).getD never

theorem propose (q : Clause) : proposal (marks q) = q :=
  Questions.read_write q

/-- Compare with the complete text to exclude malformed or extra marks. -/
def decode (w : List Bool) : Option Clause :=
  if Layout.same (marks (proposal w)) w then some (proposal w) else none

theorem decoded (w : List Bool) (q : Clause) : decode w = some q ↔ w = marks q := by
  constructor
  · intro e
    unfold decode at e
    split at e
    · have h := Layout.agrees ‹_›
      exact h.symm.trans (congrArg marks (Option.some.inj e))
    exact (Bool.false_ne_true (congrArg Option.isSome e)).elim
  rintro rfl
  rw [decode,propose,Layout.identical]
  rfl

def checkAfterPair : List Bool → Option Clause
  | false :: w => decode w
  | [] | true :: _ => none

theorem after_pair (w : List Bool) (q : Clause) :
    checkAfterPair w = some q ↔ w = false :: marks q := by
  refine ⟨?_,fun h => h.symm ▸ (decoded _ q).mpr rfl⟩
  cases w with
  | nil => exact fun e => (Bool.false_ne_true (congrArg Option.isSome e)).elim
  | cons i w =>
    cases i
    · exact fun e => congrArg (List.cons _) ((decoded w q).mp e)
    exact fun e => (Bool.false_ne_true (congrArg Option.isSome e)).elim

variable [DecidableEq I]

def colors (a : I) (i : I) : Bool := if a = i then false else true

def candidate (a : I) (t : Term I) :=
  match Normal.form (colors a) t with
  | .edge _ => never
  | .text w => proposal w

theorem candidate_of (ab : a ≠ b) {t : Term I} {q : Clause} (e : Bears a b t q) :
    candidate a t = q := by
  have h : colors a a = false := ite_eq_left rfl
  have g : colors a b = true := ite_eq_right ab
  unfold candidate
  rw [Normal.recovers ab _ h g e.2]
  exact propose q

def recognize (a b : I) (t : Term I) :=
  if Rewriting.legal t && Rewriting.equivalent t (spell a b (marks (candidate a t)))
    then some (candidate a t) else none

theorem recognizes (ab : a ≠ b) (t : Term I) (q : Clause) :
    recognize a b t = some q ↔ Bears a b t q := by
  have k : (Rewriting.legal t &&
      Rewriting.equivalent t (spell a b (marks (candidate a t)))) = true ↔
      Bears a b t (candidate a t) :=
    (Quantity.both_iff _ _).trans
      (and_congr (Rewriting.legal_iff t) (Rewriting.equivalent_iff _ _))
  unfold recognize
  constructor
  · intro h
    by_cases e : (Rewriting.legal t &&
        Rewriting.equivalent t (spell a b (marks (candidate a t)))) = true
    · rw [ite_eq_left e] at h
      exact Option.some.inj h ▸ k.mp e
    rw [ite_eq_right e] at h
    exact (Bool.false_ne_true (congrArg Option.isSome h)).elim
  intro g
  have e := candidate_of ab g
  rw [ite_eq_left (k.mpr (e.symm ▸ g)),e]

theorem reject (ab : a ≠ b) (t : Term I) : recognize a b t = none ↔ ¬Question a b t := by
  constructor
  · rintro h ⟨q,g⟩
    exact Bool.false_ne_true (congrArg Option.isSome (h.symm.trans ((recognizes ab t q).mpr g)))
  intro h
  cases e : recognize a b t with
  | none => rfl
  | some q => exact (h ⟨_,(recognizes ab _ _).mp e⟩).elim

theorem as_number (ab : a ≠ b) (t : Term I) (n : Count) :
    Rewriting.accepts a b t = some n ↔ Gives a b t n :=
  Rewriting.accepts_iff ab t n

theorem both_roles (ab : a ≠ b) (t : Term I) :
    (∃ n q, Rewriting.accepts a b t = some n ∧ recognize a b t = some q) ↔
      Legal t ∧ Regroup t (three a b) := by
  apply Iff.trans _ (overlap ab t)
  constructor
  · rintro ⟨n,q,h,g⟩
    exact ⟨((as_number ab _ _).mp h).number,_,(recognizes ab _ _).mp g⟩
  rintro ⟨x,q,e⟩
  obtain ⟨n,k⟩ := x.read
  exact ⟨_,_,(as_number ab _ _).mpr k,(recognizes ab _ _).mpr e⟩

end ReasonProblem.Ground
