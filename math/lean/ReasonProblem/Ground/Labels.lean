import ReasonProblem.Ground.Execution
import ReasonProblem.Rewriting.Names

/-! Separation of written labels from current individuals. Even the
theorem about all valid outputs has no comparison of the latter.
The writing is checked first. A place may be filled only by an
already supplied individual. -/
namespace ReasonProblem.Ground
open ReasonSpace ReasonSpace.Paper Current Written Questions Inscription
open Numerals (Numeral wrap)
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

variable {I J V W : Type} {a b : I}

variable {f : J → I} {u v : J}

theorem put_word (f : J → I) (u v : J) (w : List Bool) :
    Rewriting.put f (spell u v w) = spell (f u) (f v) w := by
  induction w with
  | nil => rfl
  | cons i _ ih =>
    cases i
    · exact congrArg (Term.joint (.point (f u))) ih
    exact congrArg (Term.joint (.point (f v))) ih

variable [DecidableEq J] (p : Rewriting.Distinct f) (e : u ≠ v)
include p e

theorem named_number (x : Term J) (n : Count) :
    Rewriting.accepts u v x = some n ↔ Gives (f u) (f v) (Rewriting.put f x) n :=
  Rewriting.reads p e x n

theorem named_question (x : Term J) (q : Clause) :
    recognize u v x = some q ↔ Bears (f u) (f v) (Rewriting.put f x) q := by
  apply (recognizes e x q).trans
  unfold Bears
  rw [← put_word]
  exact and_congr (Rewriting.legal_names p x).symm ⟨Rewriting.apply_to f,Rewriting.reflect p⟩

open Script

theorem named_run {k : Kind} {request : Binary k} {c : Code .num .num} (ok : Solves u v request c)
    (x y : Term J) (h : execute u v c x = some y) :
    Meets (f u) (f v) request (Rewriting.put f x) (Rewriting.put f y) := by
  obtain ⟨n,d,rfl⟩ := (executes e _ _ _).mp h
  have l := mt (@p u v) e
  have j := (named_number p e x n).mp ((as_number e x n).mpr d)
  have g := (meets e d (literal e (answer c n))).mp (ok.2 _ _ h)
  rw [Rewriting.written f u v (answer c n)]
  exact (meets l j (literal l _)).mpr g

end ReasonProblem.Ground
