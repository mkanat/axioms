import ReasonProblem.Classical.Read

/-! A syntactic fragment with no side conditions. Build the conversion
entirely from its grammar. Marks for the source proof can be untrusted. -/
namespace ReasonProblem.Written.ClassicalProof
open Claim Script
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false
variable {V W : Type} {s t u v w : Kind} {d : Formula V u}
  {a : Formula V s} {b : Formula V t} {h : Formula V v} {c : Formula V w}
open Current

inductive Positive : {V : Type} → {t : Kind} → Formula V t → Type 1 where
  | simple : Elementary p → Positive p
  | both : Positive l → Positive r → Positive (.both l r)
  | either : Positive l → Positive r → Positive (.either l r)
  | give : Elementary l → Positive r → Positive (.give l r)
  | witness : Positive p → Positive (.witness p)

inductive Request : {V : Type} → {t : Kind} → Formula V t → Type 1 where
  | positive : Positive p → Request p
  | all : Request p → Request (.all p)

def Positive.ready : {V : Type} → {t : Kind} → {p : Formula V t} → Positive p → Ready p
  | _,_,_,.simple e => e.ready
  | _,_,_,.both a b => Ready.both a.ready b.ready
  | _,_,_,.either a b => Ready.either a.ready b.ready
  | _,_,_,.give a b => Ready.give a.ready b.ready a.decides
  | _,_,_,.witness e => Ready.witness e.ready

def Request.goal : {V : Type} → {t : Kind} → {p : Formula V t} → Request p → Goal p
  | _,_,_,.positive e => .finish e.ready
  | _,_,_,.all e => .all e.goal

theorem unchanged (g : Request a) : Nonempty (PA a) ↔ Nonempty (Source a) :=
  same g.goal

namespace Parse
open Reading
variable {p : Binary t}

def compile (q : Positive p) (w : List Bool) : Option (Code .num .num) :=
  match proof (.all (.witness p)) w with
  | none => none
  | some d => some (ClassicalProof.extract q.ready d)

theorem compiles (q : Positive p) (d : PA (.all (.witness p))) :
    compile q (pack (book closed d)) = some (ClassicalProof.extract q.ready d) := by
  unfold compile
  rw [restored]

theorem exactly (q : Positive p) (w : List Bool) :
    (compile q w).isSome = (proof (.all (.witness p)) w).isSome := by
  unfold compile
  cases proof _ _ <;> rfl

theorem works (q : Positive p) {w : List Bool} {c : Code .num .num}
    (h : compile q w = some c) (x : Count) {y : Data .num} (r : Run c (.num x) y) :
    trueAt noRoles (bind (bind absent x) (content y)) p := by
  unfold compile at h
  cases e : proof (.all (.witness p)) w with
  | none => rw [e] at h; exact (Bool.false_ne_true (congrArg Option.isSome h)).elim
  | some d =>
    rw [e] at h
    have eq : ClassicalProof.extract q.ready d = c := Option.some.inj h
    exact valid_run q.ready d x (eq.symm ▸ r)

theorem rejects (q : Positive p) :
    compile q [] = none ∧ compile q [true] = none ∧ compile q [false] = none :=
  ⟨rfl,rfl,rfl⟩

end Parse
end ReasonProblem.Written.ClassicalProof
