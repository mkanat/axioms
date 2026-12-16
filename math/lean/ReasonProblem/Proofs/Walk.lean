import ReasonProblem.Proofs.Traversal

/-! Equations of the actual traversal at a single node. -/
namespace ReasonProblem.Numbering
open Current Arithmetic Quantity CollectionOrderSyntax Written Script Selection
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

open Arity

private theorem no_step (x : Count) : agrees (next x) zero = false := by
  cases e : agrees (next x) zero
  · rfl
  exact (no_zero x ((agrees_iff _ _).mp e)).elim

private theorem same_step (x y : Count) : agrees (next x) (next y) = agrees x y :=
  same_answer ((agrees_iff _ _).trans ((Iff.intro cancel (congrArg next)).trans
    (agrees_iff _ _).symm))

variable (l : Extend) (n : Count) (σ : Map)

theorem variableAt (x : Count) : walk l (next n) σ (var x) = σ x := by
  rw [another,layer,var,firstPart_key,secondPart_key]
  exact ite_eq_left ((agrees_iff _ _).mpr rfl)

theorem baseAt : walk l (next n) σ start = start := by
  rw [another,layer]
  simp only [start,firstPart_key,secondPart_key,Mark.base,Mark.ref,no_step,same_step,-eq_self]
  rfl

theorem stepAt (x : Count) :
    walk l (next n) σ (step x) = step (walk l n σ x) := by
  rw [another,layer]
  simp only [step,firstPart_key,secondPart_key,Mark.step,Mark.base,Mark.ref,no_step,
    same_step,-eq_self]
  rfl

theorem allAt (x : Count) :
    walk l (next n) σ (all x) = all (walk l n (eval l σ) x) := by
  rw [another,layer]
  simp only [all,firstPart_key,secondPart_key,Mark.all,Mark.step,Mark.base,Mark.ref,no_step,
    same_step,-eq_self]
  rfl

theorem witnessAt (x : Count) :
    walk l (next n) σ (witness x) = witness (walk l n (eval l σ) x) := by
  rw [another,layer]
  simp only [witness,firstPart_key,secondPart_key,Mark.witness,Mark.all,Mark.step,Mark.base,
    Mark.ref,no_step,same_step,-eq_self]
  rfl

theorem binaryAt (d x y : Count) :
    let t := next (next (next (next (next d))))
    walk l (next n) σ (binary t x y) = binary t (walk l n σ x) (walk l n σ y) := by
  dsimp only
  rw [another,layer]
  simp only [binary,firstPart_key,secondPart_key,Mark.witness,Mark.all,Mark.step,Mark.base,
    Mark.ref,no_step,same_step,-eq_self]
  rfl

theorem left_short (op x y : Count) : x <ₙ binary op x y :=
  (key_left _ _).then_le (key_right _ _).le

theorem right_short (op x y : Count) : y <ₙ binary op x y :=
  (key_right _ _).then_le (key_right _ _).le

end ReasonProblem.Numbering

namespace ReasonProblem.Numbering
open Current Arithmetic Quantity CollectionOrderSyntax Written Script Selection

variable {V W : Type} {a : Scope V} {b : Scope W} {σ : V → Expr W} {m : Map}
def Represents (a : Scope V) (b : Scope W) (σ : V → Expr W) (m : Map) :=
  ∀ i, m (a.slot i) = term b (σ i)

/-- There is no binder inside an arithmetic expression. This proof
therefore works for every instruction l for passing below a binder. -/
theorem replaceAt (l : Extend) (h : Represents a b σ m) (x : Expr V)
    (n : Count) (bound : term a x <ₙ n) :
    walk l n m (term a x) = term b (x.sub σ) := by
  induction x generalizing n with
  | var i =>
    obtain ⟨r,rfl⟩ := (split n).resolve_left fun e => not_lt_zero _ (e ▸ bound)
    exact (variableAt l r m _).trans (h i)
  | base =>
    obtain ⟨r,rfl⟩ := (split n).resolve_left fun e => not_lt_zero _ (e ▸ bound)
    exact baseAt l r m
  | step x ih =>
    obtain ⟨r,rfl⟩ := (split n).resolve_left fun e => not_lt_zero _ (e ▸ bound)
    have t : term a x <ₙ r := (key_right (term a x) Mark.step).then_le (lt_next.mp bound)
    exact (stepAt l r m _).trans (congrArg step (ih _ t))
  | add x y u v =>
    obtain ⟨r,rfl⟩ := (split n).resolve_left fun e => not_lt_zero _ (e ▸ bound)
    have t : sum (term a x) (term a y) ≤ₙ r := lt_next.mp bound
    exact (binaryAt l r m zero _ _).trans (congrArg₂ sum
      (u r ((left_short _ _ _).then_le t)) (v r ((right_short _ _ _).then_le t)))
  | mul x y u v =>
    obtain ⟨r,rfl⟩ := (split n).resolve_left fun e => not_lt_zero _ (e ▸ bound)
    have t : product (term a x) (term a y) ≤ₙ r := lt_next.mp bound
    exact (binaryAt l r m (next zero) _ _).trans (congrArg₂ product
      (u r ((left_short _ _ _).then_le t)) (v r ((right_short _ _ _).then_le t)))

def shift (x : Count) := traverse .use (fun j => var (next j)) x

theorem shifted (a : Scope V) (x : Expr V) :
    shift (term a x) = term a.more (x.sub Expr.shift) :=
  replaceAt .use (a := a) (b := a.more) (σ := Expr.shift) (m := fun j => var (next j))
    (fun _ => rfl) x _ (before _)

end ReasonProblem.Numbering
