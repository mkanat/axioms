import ReasonProblem.Logic.Meaning

/-! One assumption may bundle any finite list by conjunction.
Only the displayed arithmetic equations are initial calculations.
No constructor accepts a semantic truth, arbitrary oracle, or logical axiom. -/
namespace ReasonProblem.Written
open Current Script
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false

inductive Equation {V : Type} : Expr V → Expr V → Type where
  | addBase (y : Expr V) : Equation (.add .base y) y
  | addStep (x y : Expr V) : Equation (.add (.step x) y) (.step (.add x y))
  | mulBase (y : Expr V) : Equation (.mul .base y) .base
  | mulStep (x y : Expr V) : Equation (.mul (.step x) y) (.add y (.mul x y))

theorem Equation.read {V : Type} {x y : Expr V} (e : Equation x y) (ρ : V → Count) :
    x.read ρ = y.read ρ := by cases e <;> rfl

open Claim

inductive Book {R : Kind → Type} : {V : Type} → {s t : Kind} →
    Claim R V s → Claim R V t → Type 1 where
  | given : Book h h
  | thenShow : Book h a → Book a b → Book h b
  | impossible : Book h .empty → Book h a
  | pair : Book h a → Book h b → Book h (.both a b)
  | left : Book h (.both a b) → Book h a
  | right : Book h (.both a b) → Book h b
  | first : Book h a → Book h (.either a b)
  | second : Book h b → Book h (.either a b)
  | casesOnEither : Book h (.either a b) →
      Book (.both h a) c → Book (.both h b) c → Book h c
  | assumeThat : Book (.both h a) b → Book h (.give a b)
  | applyTo : Book h (.give a b) → Book h a → Book h b
  | generalize : Book (weaken h) p → Book h (.all p)
  | specialize (x : Expr V) {p : Claim R (Option V) s} :
      Book h (.all p) → Book h (put p x)
  | exhibit (x : Expr V) {p : Claim R (Option V) s} :
      Book h (put p x) → Book h (.witness p)
  | openWitness : Book h (.witness p) →
      Book (.both (weaken h) p) (weaken c) → Book h c
  | same (x : Expr V) : Book h (.eq x x)
  | replace (p : Claim R (Option V) s) {x y : Expr V} :
      Book h (.eq x y) → Book h (put p x) → Book h (put p y)
  | compute : Equation x y → Book h (.eq x y)
  | apart : Book h (.eq (.step x) .base) → Book h .empty
  | cancel : Book h (.eq (.step x) (.step y)) → Book h (.eq x y)
  | induct {p : Claim R (Option V) s} : Book h (put p .base) →
      Book (.both (weaken h) p) (following p) → Book h (.all p)

end ReasonProblem.Written

namespace ReasonProblem.Written.Book
open Script Current Claim

/-- Truth preservation does not identify truth with having a program. -/
theorem sound {V : Type} {s t : Kind} {R : Kind → Type}
    {h : Claim R V s} {a : Claim R V t} (d : Book h a) (M : Meaning R)
    (ρ : V → Count) (given : trueAt M ρ h) : trueAt M ρ a := by
  induction d with
  | given => exact given
  | thenShow _ _ u v => exact v ρ (u ρ given)
  | impossible _ u => exact False.elim (u ρ given)
  | pair _ _ u v => exact ⟨u ρ given,v ρ given⟩
  | left _ u => exact (u ρ given).1
  | right _ u => exact (u ρ given).2
  | first _ u => exact Or.inl (u ρ given)
  | second _ u => exact Or.inr (u ρ given)
  | casesOnEither _ _ _ u l r =>
    exact Or.elim (u ρ given) (fun g => l ρ ⟨given,g⟩) (fun g => r ρ ⟨given,g⟩)
  | assumeThat _ u => exact fun g => u ρ ⟨given,g⟩
  | applyTo _ _ f x => exact f ρ given (x ρ given)
  | generalize _ u =>
    exact fun n => u (bind ρ n) ((truth_weaken M ρ _ n).mpr given)
  | specialize x _ u => exact (truth_put M ρ _ x).mpr (u ρ given _)
  | exhibit x _ u => exact ⟨_,(truth_put M ρ _ x).mp (u ρ given)⟩
  | openWitness _ _ u v =>
    obtain ⟨n,g⟩ := u ρ given
    exact (truth_weaken M ρ _ n).mp (v (bind ρ n) ⟨(truth_weaken M ρ _ n).mpr given,g⟩)
  | same => exact rfl
  | @replace _ _ _ _ p x y _ _ e v =>
    have eq : x.read ρ = y.read ρ := e ρ given
    exact (truth_put M ρ p y).mpr (eq ▸ (truth_put M ρ p x).mp (v ρ given))
  | compute e => exact e.read ρ
  | apart _ u => exact Arithmetic.no_zero _ (u ρ given)
  | cancel _ u => exact Arithmetic.cancel (u ρ given)
  | induct _ _ z f =>
    exact Attach.every (fun n => trueAt M (bind ρ n) _)
      ((truth_put M ρ _ .base).mp (z ρ given))
      fun n ih => (truth_next M ρ _ n).mp
        (f (bind ρ n) ⟨(truth_weaken M ρ _ n).mpr given,ih⟩)

end ReasonProblem.Written.Book
