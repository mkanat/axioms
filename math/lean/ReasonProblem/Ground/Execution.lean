import ReasonProblem.Ground.Scope
import ReasonProblem.Ground.Reader
import ReasonProblem.Reading.Extract
import ReasonProblem.Classical.Requests

/-! Run an extracted program on the supplied description. The
conclusion is stated directly on the given input and the written
output. Substitution does not require a canonical input. -/
namespace ReasonProblem.Ground
open ReasonSpace ReasonSpace.Paper Current Written Questions Inscription
open Numerals (Numeral wrap)
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

variable {I J V W : Type} {a b : I}

open Script
variable {k : Kind} {x y : Term I} {n j : Count} {p : Binary k} {f : Code .num .num}

/-- Ask for the meaning of the original postcondition, including
when the proof used classical reasoning. -/
def Meets (a b : I) (p : Binary k) (x y : Term I) :=
  Number a b x ∧ Number a b y ∧ arithmetic a b .direct p (bind (bind Empty.elim x) y)

theorem meets (ab : a ≠ b) (h : Gives a b x n) (g : Gives a b y j) :
    Meets a b p x y ↔ Claim.trueAt noRoles (bind (bind absent n) j) p := by
  have e : ∀ i, Gives a b (Empty.elim i) (absent i) := fun i => Empty.elim i
  have w := inner ab .direct p (extend (extend e h) g)
  exact ⟨fun v => w.mp v.2.2,fun v => ⟨h.number,g.number,w.mpr v⟩⟩

def answer (f : Code .num .num) (n : Count) : Count := content (run f (.num n)).1

variable [DecidableEq I]

def execute (a b : I) (f : Code .num .num) (t : Term I) :=
  (Rewriting.accepts a b t).map fun n => useAt a b (answer f n)

theorem executes (ab : a ≠ b) (f : Code .num .num) (x y : Term I) :
    execute a b f x = some y ↔ ∃ n, Gives a b x n ∧ useAt a b (answer f n) = y := by
  constructor
  · intro h
    unfold execute at h
    cases e : Rewriting.accepts a b x with
    | none =>
      rw [e] at h
      exact (Bool.false_ne_true (congrArg Option.isSome h)).elim
    | some n =>
      rw [e] at h
      exact ⟨_,(as_number ab _ _).mp e,Option.some.inj h⟩
  rintro ⟨n,g,rfl⟩
  rw [execute,(as_number ab _ _).mpr g]
  rfl

def Solves (a b : I) (p : Binary k) (f : Code .num .num) :=
  (∀ x, Number a b x ↔ ∃ y, execute a b f x = some y) ∧
  (∀ x y, execute a b f x = some y → Meets a b p x y)

theorem solves (ab : a ≠ b) (v : ∀ n, Claim.trueAt noRoles (bind (bind absent n) (answer f n)) p) :
    Solves a b p f := by
  constructor
  · intro x
    constructor
    · intro h
      obtain ⟨n,t⟩ := h.read
      exact ⟨_,(executes ab _ _ _).mpr ⟨_,t,rfl⟩⟩
    rintro ⟨y,h⟩
    obtain ⟨_,t,_⟩ := (executes ab _ _ _).mp h
    exact t.number
  intro x y h
  obtain ⟨n,t,rfl⟩ := (executes ab _ _ _).mp h
  exact (meets ab t (literal ab _)).mpr (v n)

variable {w : List Bool}

theorem direct (ab : a ≠ b) (e : Reading.extract p w = some f) : Solves a b p f :=
  solves ab fun n => Reading.works e n (run f (.num n)).2

theorem classical_run (ab : a ≠ b) (q : ClassicalProof.Positive p)
    (e : ClassicalProof.Parse.compile q w = some f) : Solves a b p f :=
  solves ab fun n => ClassicalProof.Parse.works q e n (run f (.num n)).2

end ReasonProblem.Ground
