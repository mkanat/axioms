import ReasonProblem.Proofs.Under

/-! The three substitutions needed in the Hilbert presentation and
the writing of a concrete numeral. All are direct programs. -/
namespace ReasonProblem.Numbering
open Current Arithmetic Quantity CollectionOrderSyntax Written Script Selection
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

open Instructions
namespace Build

def putting :=
  let i := last .num .num
  conditional (atStart i) (previous .num .num) (mark Mark.ref (previousNumber i))

def replacing : Code .num MapKind := .keep putting.code

theorem replace_at (x i : Count) :
    eval replacing x i = if isFirst i then x else var (prior i) :=
  putting.ok (x,i)

def advancing :=
  let i := last .unit .num
  let v := mark Mark.ref i
  conditional (atStart i) (mark Mark.step v) v

def advancingCode : Code .unit MapKind := .keep advancing.code

theorem advance_at (i : Count) :
    eval advancingCode () i = if isFirst i then step (var i) else var i :=
  advancing.ok ((),i)

end Build

def replace (p x : Count) := traverse Build.enter (eval Build.replacing x) p
def weaken (p : Count) := traverse Build.enter (eval (Build.moveOut .unit) ()) p
def following (p : Count) := traverse Build.enter (eval Build.advancingCode ()) p
def numeral (n : Count) := Attach.iterate start step n

variable {V : Type} {s : Kind} (a : Scope V)

theorem instanceAt (p : Claim Closed (Option V) s) (x : Expr V) :
    replace (claim a.more p) (term a x) = claim a (p.put x) := by
  apply substitution p (σ := Expr.plug x)
  intro i
  rw [Build.replace_at]
  cases i with
  | none => rfl
  | some i =>
    rw [show a.more.slot (some i) = next (a.slot i) from rfl]
    rw [ite_eq_right (fun t => no_zero _ ((first_test _).mp t)),prior_next]
    rfl

theorem weakened (p : Claim Closed V s) :
    weaken (claim a p) = claim a.more p.weaken :=
  substitution p (σ := Expr.shift) (fun _ => Build.moves _ _ _)

theorem inductionAt (p : Claim Closed (Option V) s) :
    following (claim a.more p) = claim a.more p.following := by
  apply substitution p (σ := Expr.advance)
  intro i
  rw [Build.advance_at]
  cases i with
  | none => rfl
  | some i =>
    rw [show a.more.slot (some i) = next (a.slot i) from rfl]
    rw [ite_eq_right (fun t => no_zero _ ((first_test _).mp t))]
    rfl

namespace Build
variable {s : Kind} {x y : Value s → Count}

def instanceCode (p : Makes s x) (t : Makes s y) :
    Makes s (fun u => replace (x u) (y u)) :=
  traversal enter ((written replacing).after t) p

def extendCode (p : Makes s x) : Makes s (fun u => weaken (x u)) :=
  traversal enter ((written (moveOut .unit)).after (written (.skip (s := s)))) p

def inductionCode (p : Makes s x) : Makes s (fun u => following (x u)) :=
  traversal enter ((written advancingCode).after (written (.skip (s := s)))) p

def literal (v : Makes s x) : Makes s (fun u => numeral (x u)) :=
  iterateFor (t := .num) (step := fun _ => step) v
    (mark Mark.base (fixed zero)) (mark Mark.step (result s .num))

end Build
end ReasonProblem.Numbering
