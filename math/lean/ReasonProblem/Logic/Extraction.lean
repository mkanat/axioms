import ReasonProblem.Logic.Compile

/-! Extract the witnessing numeral, together with a finite execution,
for an unrestricted formula of the specified arithmetic language. -/
namespace ReasonProblem.Written
open Current Script Claim

abbrev TheoremOf {s : Kind} (p : Claim Closed Empty s) := Book yes p
def absent : Empty → Count := Empty.elim

variable {s t : Kind}

def translate {p : Claim Closed Empty s} (d : TheoremOf p) : Code .unit s :=
  d.compile Empty.elim .skip

theorem proven {p : Claim Closed Empty s} (d : TheoremOf p) :
    trueAt noRoles absent p := d.sound noRoles absent rfl

theorem translated {p : Claim Closed Empty s} (d : TheoremOf p) :
    supports noChecks absent p (eval (translate d) ()) :=
  d.supplies noChecks (u := .unit) Empty.elim .skip () absent (fun i => Empty.elim i) rfl

theorem consistent (d : TheoremOf .empty) : False := proven d

abbrev Unary (t : Kind) := Claim Closed (Option Empty) t
abbrev Binary (t : Kind) := Claim Closed (Option (Option Empty)) t

def get {p : Unary t} (d : TheoremOf (.witness p)) : Code .unit .num :=
  .thenDo (translate d) .left

theorem actual {p : Unary t} (d : TheoremOf (.witness p)) :
    trueAt noRoles (bind absent (eval (get d) ())) p :=
  established noChecks _ p (eval (translate d) ()).2 (translated d)

def instanceCode {p : Unary t} (d : TheoremOf (.all p)) : Code .num t :=
  .fill (.thenDo .skip (translate d)) .use

theorem instance_ok {p : Unary t} (d : TheoremOf (.all p)) (x : Count) :
    supports noChecks (bind absent x) p (eval (instanceCode d) x) :=
  translated d x

def solution {p : Binary t} (d : TheoremOf (.all (.witness p))) : Code .num .num :=
  .thenDo (instanceCode d) .left

theorem solves {p : Binary t} (d : TheoremOf (.all (.witness p))) (x : Count) :
    trueAt noRoles (bind (bind absent x) (eval (solution d) x)) p :=
  established noChecks _ p (eval (instanceCode d) x).2 (instance_ok d x)

/-- Any finite run gives a correct answer. The run itself is supplied by
`execute` below. No bound, termination assumption or witness oracle. -/
theorem solves_run {p : Binary t} (d : TheoremOf (.all (.witness p))) (x : Count)
    {y : Data .num} (r : Run (solution d) (.num x) y) :
    trueAt noRoles (bind (bind absent x) (content y)) p := by
  have e : eval (solution d) x = content y := correct r
  exact e ▸ solves d x

def execute {p : Binary t} (d : TheoremOf (.all (.witness p))) (x : Count) :
    (y : Data .num) × Run (solution d) (.num x) y ×
      PLift (trueAt noRoles (bind (bind absent x) (content y)) p) :=
  let r := run (solution d) (.num x)
  ⟨r.1,r.2,⟨solves_run d x r.2⟩⟩

theorem chooses {p : Claim Closed Empty s} {q : Claim Closed Empty t}
    (d : TheoremOf (.either p q)) :
    (∃ v, eval (translate d) () = Sum.inl v ∧ trueAt noRoles absent p) ∨
    (∃ v, eval (translate d) () = Sum.inr v ∧ trueAt noRoles absent q) := by
  have h := translated d
  cases e : eval (translate d) () with
  | inl v =>
    rw [e] at h
    exact .inl ⟨_,rfl,established noChecks _ _ v h⟩
  | inr v =>
    rw [e] at h
    exact .inr ⟨_,rfl,established noChecks _ _ v h⟩

def decideFor {p : Unary t} (d : TheoremOf (.all (.either p (deny p)))) :
    Code .num .num :=
  .branch (instanceCode d) (.step .base) .base

theorem decides {p : Unary t} (d : TheoremOf (.all (.either p (deny p)))) (x : Count) :
    (eval (decideFor d) x = next zero ∧ trueAt noRoles (bind absent x) p) ∨
      (eval (decideFor d) x = zero ∧ ¬ trueAt noRoles (bind absent x) p) := by
  have h := instance_ok d x
  have eq : eval (decideFor d) x = Sum.elim (fun _ => next zero) (fun _ => zero)
      (eval (instanceCode d) x) := rfl
  rw [eq]
  cases e : eval (instanceCode d) x with
  | inl v =>
    rw [e] at h
    exact .inl ⟨rfl,established noChecks _ _ v h⟩
  | inr v =>
    rw [e] at h
    exact .inr ⟨rfl,established noChecks _ (deny p) v h⟩

end ReasonProblem.Written
