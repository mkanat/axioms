import ReasonProblem.Proofs.Walk

/-! On entering a new scope the nearest role remains itself. A
replacement for an earlier role must have each reference moved out. -/
namespace ReasonProblem.Numbering
open Current Arithmetic Quantity CollectionOrderSyntax Written Script Selection
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

open Instructions

namespace Build
def shiftBody (s : Kind) := mark Mark.ref (more (last s .num))
def moveOut (s : Kind) : Code s MapKind := .keep (shiftBody s).code

theorem moves (s : Kind) (u : Value s) (i : Count) : eval (moveOut s) u i = var (next i) :=
  (shiftBody s).ok (u,i)

def shifting {s : Kind} {x : Value s → Count} (a : Makes s x) :=
  traversal .use (written (moveOut s)) a

def lifting :=
  let j := last MapKind .num
  let σ := previous MapKind .num
  conditional (atStart j) (mark Mark.ref (fixed zero))
    (shifting (call σ (previousNumber j)))

def enter : Extend := .keep lifting.code

theorem enters (m : Map) (i : Count) :
    eval enter m i = if isFirst i then var zero else
      traverse .use (eval (moveOut (.both MapKind .num)) (m,i)) (m (prior i)) :=
  lifting.ok (m,i)

end Build

variable {V W : Type} {a : Scope V} {b : Scope W} {σ : V → Expr W} {m : Map}

theorem Represents.under (h : Represents a b σ m) :
    Represents a.more b.more (Expr.under σ) (eval Build.enter m) := by
  intro i
  cases i with
  | none =>
    rw [Build.enters]
    rfl
  | some i =>
    rw [Build.enters]
    rw [show a.more.slot (some i) = next (a.slot i) from rfl]
    rw [ite_eq_right (fun t => no_zero _ ((first_test _).mp t)),prior_next,h i]
    exact replaceAt .use (a := b) (b := b.more) (σ := Expr.shift)
      (m := eval (Build.moveOut (.both MapKind .num)) (m,next (a.slot i)))
      (fun _ => Build.moves _ _ _) _ _ (before _)

end ReasonProblem.Numbering

namespace ReasonProblem.Numbering
open Current Arithmetic Quantity CollectionOrderSyntax Written Script Selection
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

variable {V W : Type} {a : Scope V} {b : Scope W} {σ : V → Expr W} {m : Map}

theorem substituteAt {s : Kind} (p : Claim Closed V s) (h : Represents a b σ m)
    (n : Count) (bound : claim a p <ₙ n) :
    walk Build.enter n m (claim a p) = claim b (p.sub σ) := by
  induction p generalizing W n m with
  | empty =>
    obtain ⟨n,rfl⟩ := (split n).resolve_left fun e => not_lt_zero _ (e ▸ bound)
    exact baseAt _ _ _
  | test i => exact Empty.elim i
  | eq p q =>
    obtain ⟨n,rfl⟩ := (split n).resolve_left fun e => not_lt_zero _ (e ▸ bound)
    have e : equal (term a p) (term a q) ≤ₙ n := lt_next.mp bound
    exact (binaryAt Build.enter n m Mark.ref _ _).trans (congrArg₂ equal
      (replaceAt _ h p n ((left_short _ _ _).then_le e))
      (replaceAt _ h q n ((right_short _ _ _).then_le e)))
  | both p q u v =>
    obtain ⟨n,rfl⟩ := (split n).resolve_left fun e => not_lt_zero _ (e ▸ bound)
    have e : both (claim a p) (claim a q) ≤ₙ n := lt_next.mp bound
    exact (binaryAt Build.enter n m Mark.base _ _).trans (congrArg₂ both
      (u h n ((left_short _ _ _).then_le e))
      (v h n ((right_short _ _ _).then_le e)))
  | either p q u v =>
    obtain ⟨n,rfl⟩ := (split n).resolve_left fun e => not_lt_zero _ (e ▸ bound)
    have e : either (claim a p) (claim a q) ≤ₙ n := lt_next.mp bound
    exact (binaryAt Build.enter n m Mark.step _ _).trans (congrArg₂ either
      (u h n ((left_short _ _ _).then_le e))
      (v h n ((right_short _ _ _).then_le e)))
  | give p q u v =>
    obtain ⟨n,rfl⟩ := (split n).resolve_left fun e => not_lt_zero _ (e ▸ bound)
    have e : give (claim a p) (claim a q) ≤ₙ n := lt_next.mp bound
    exact (binaryAt Build.enter n m Mark.all _ _).trans (congrArg₂ give
      (u h n ((left_short _ _ _).then_le e))
      (v h n ((right_short _ _ _).then_le e)))
  | all p u =>
    obtain ⟨n,rfl⟩ := (split n).resolve_left fun e => not_lt_zero _ (e ▸ bound)
    have e : all (claim a.more p) ≤ₙ n := lt_next.mp bound
    exact (allAt Build.enter n m _).trans (congrArg all
      (u h.under n ((key_right _ _).then_le e)))
  | witness p u =>
    obtain ⟨n,rfl⟩ := (split n).resolve_left fun e => not_lt_zero _ (e ▸ bound)
    have e : witness (claim a.more p) ≤ₙ n := lt_next.mp bound
    exact (witnessAt Build.enter n m _).trans (congrArg witness
      (u h.under n ((key_right _ _).then_le e)))

theorem substitution {s : Kind} (p : Claim Closed V s) (h : Represents a b σ m) :
    traverse Build.enter m (claim a p) = claim b (p.sub σ) :=
  substituteAt p h _ (before _)

end ReasonProblem.Numbering
