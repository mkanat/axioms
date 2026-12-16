import ReasonProblem.Classical.Recover

/-! Recover positive conclusions under any number of initial universal
quantifiers. Besides quantifier-free tests, implication accepts any
earlier condition with a proof of decision in the original calculus. -/
namespace ReasonProblem.Written.ClassicalProof
open Claim Script
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false
variable {V W : Type} {s t u v w : Kind} {d : Formula V u}
  {a : Formula V s} {b : Formula V t} {h : Formula V v} {c : Formula V w}

abbrev Ready (a : Formula V s) := ∀ {u : Kind} (d : Formula V u), Preserves d a

def Elementary.ready : {s : Kind} → {p : Formula V s} → Elementary p → Ready p
  | _,_,.empty,_,d => absurdity d
  | _,_,.eq x y,_,d => literal d x y
  | _,_,.both p q,_,d => (p.ready d).both (q.ready d)
  | _,_,.either p q,_,d => (p.ready d).either (q.ready d)
  | _,_,.give p q,_,d => (p.ready d).give (q.ready d) p.decides

def Ready.both (e : Ready a) (f : Ready b) : Ready (.both a b) := fun d => (e d).both (f d)
def Ready.either (e : Ready a) (f : Ready b) : Ready (.either a b) := fun d => (e d).either (f d)
def Ready.give (e : Ready a) (f : Ready b) (t : Decides a) : Ready (.give a b) :=
  fun d => (e d).give (f d) t
def Ready.witness {p : Formula (Option V) s} (e : Ready p) : Ready (.witness p) :=
  fun d => Preserves.witness (e d.weaken)

/-- Each terminal formula carries the proofs of its two conversions.
These take values in the Book syntax, not in a semantic assertion. -/
inductive Goal : {V : Type} → {t : Kind} → Formula V t → Type 1 where
  | finish : Ready p → Goal p
  | all : Goal p → Goal (.all p)

def Goal.convert : {V : Type} → {t : Kind} → {p : Formula V t} → Goal p → Uniform p → Book yes p
  | _,_,p,.finish h,e => (h p).obtain e
  | _,_,_,.all g,e => .generalize (convert g (Uniform.openAll e))

def Goal.recover (test : Goal a) (e : PA a) : Book yes a :=
  test.convert e.carry

theorem same (g : Goal a) : Nonempty (PA a) ↔ Nonempty (Source a) :=
  ⟨fun ⟨e⟩ => ⟨(g.recover e).discharge⟩,fun ⟨e⟩ => ⟨PA.ofDirect e⟩⟩

open Current
variable {p : Binary s}

def solves (q : Ready p) (d : PA (.all (.witness p))) : TheoremOf (.all (.witness p)) :=
  Goal.recover (.all (.finish (Ready.witness q))) d

def extract (q : Ready p) (d : PA (.all (.witness p))) : Code .num .num :=
  solution (solves q d)

theorem valid_run (q : Ready p) (d : PA (.all (.witness p))) (x : Count) {y : Data .num}
    (r : Run (extract q d) (.num x) y) :
    trueAt noRoles (bind (bind absent x) (content y)) p :=
  solves_run (solves q d) x r

def execute (q : Ready p) (d : PA (.all (.witness p))) (x : Count) :
    (y : Data .num) × Run (extract q d) (.num x) y ×
      PLift (trueAt noRoles (bind (bind absent x) (content y)) p) :=
  Written.execute (solves q d) x

theorem answers (q : Elementary p) (d : PA (.all (.witness p))) :
    ∃ c : Code .num .num, ∀ x : Count,
      (∃ y, Nonempty (Run c (.num x) y)) ∧
      ∀ y, Run c (.num x) y → trueAt noRoles (bind (bind absent x) (content y)) p :=
  ⟨extract q.ready d,fun x => ⟨⟨_,⟨(execute q.ready d x).2.1⟩⟩,
    fun _ => valid_run q.ready d x⟩⟩

end ReasonProblem.Written.ClassicalProof
