import ReasonProblem.Logic.Program

/-! Roles with scope. An extra role is at 'none'. All earlier roles
are behind 'some', including earlier bound roles. A substitution under
a binder leaves that new role alone. -/
namespace ReasonProblem.Written
open Current Script
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false

def bind {V X : Type} (e : V → X) (x : X) : Option V → X
  | none => x
  | some i => e i

inductive Expr (V : Type) where
  | var (i : V)
  | base
  | step (x : Expr V)
  | add (x y : Expr V)
  | mul (x y : Expr V)

namespace Expr
variable {V W U : Type}

def read (ρ : V → Count) : Expr V → Count
  | .var i => ρ i
  | .base => zero
  | .step a => next (read ρ a)
  | .add a b => plus (read ρ a) (read ρ b)
  | .mul a b => times (read ρ a) (read ρ b)

def sub (σ : V → Expr W) : Expr V → Expr W
  | .var i => σ i
  | .base => .base
  | .step x => .step (sub σ x)
  | .add x y => .add (sub σ x) (sub σ y)
  | .mul x y => .mul (sub σ x) (sub σ y)

def shift : V → Expr (Option V) := fun i => .var (some i)
def under (σ : V → Expr W) : Option V → Expr (Option W) :=
  bind (fun i => sub shift (σ i)) (.var none)
def plug (t : Expr V) : Option V → Expr V := bind .var t
def advance : Option V → Expr (Option V) := bind shift (.step (.var none))

theorem pointwise {σ τ : V → Expr W} (eq : ∀ i, σ i = τ i) (t : Expr V) :
    sub σ t = sub τ t := by
  induction t with
  | var i => exact eq i
  | base => rfl
  | step _ a => exact congrArg step a
  | add _ _ a b => exact congrArg₂ add a b
  | mul _ _ a b => exact congrArg₂ mul a b

theorem unchanged (t : Expr V) : sub .var t = t := by
  induction t with
  | var | base => rfl
  | step _ a => exact congrArg step a
  | add _ _ a b => exact congrArg₂ add a b
  | mul _ _ a b => exact congrArg₂ mul a b

theorem compose (σ : V → Expr W) (τ : W → Expr U) (t : Expr V) :
    sub τ (sub σ t) = sub (fun i => sub τ (σ i)) t := by
  induction t with
  | var | base => rfl
  | step _ a => exact congrArg step a
  | add _ _ a b => exact congrArg₂ add a b
  | mul _ _ a b => exact congrArg₂ mul a b

theorem shift_under (σ : V → Expr W) (t : Expr V) :
    sub (under σ) (sub shift t) = sub shift (sub σ t) :=
  (compose shift (under σ) t).trans (compose σ shift t).symm

theorem subst_value {ρ : V → Count} {δ : W → Count} {σ : V → Expr W}
    (eq : ∀ i, read δ (σ i) = ρ i) (t : Expr V) : read δ (sub σ t) = read ρ t := by
  induction t with
  | var i => exact eq i
  | base => rfl
  | step _ a => exact congrArg next a
  | add _ _ a b => exact congrArg₂ plus a b
  | mul _ _ a b => exact congrArg₂ times a b

theorem raise {ρ : V → Count} {δ : W → Count} {σ : V → Expr W}
    (eq : ∀ i, read δ (σ i) = ρ i) (x : Count) (i : Option V) :
    read (bind δ x) (under σ i) = bind ρ x i := by
  cases i with
  | none => rfl
  | some i =>
    exact (subst_value (δ := bind δ x) (ρ := δ) (σ := shift)
      (fun _ => rfl) (σ i)).trans (eq i)

def write {s : Kind} (v : V → Code s .num) : Expr V → Code s .num
  | .var i => v i
  | .base => .base
  | .step x => .step (write v x)
  | .add x y => .plus (write v x) (write v y)
  | .mul x y => .times (write v x) (write v y)

theorem computes {s : Kind} {v : V → Code s .num} {e : Value s} {ρ : V → Count}
    (eq : ∀ i, eval (v i) e = ρ i) (t : Expr V) : eval (write v t) e = read ρ t := by
  induction t with
  | var i => exact eq i
  | base => rfl
  | step _ a => exact congrArg next a
  | add _ _ a b => exact (Code.sum _ _ _).trans (congrArg₂ plus a b)
  | mul _ _ a b => exact (Code.product _ _ _).trans (congrArg₂ times a b)

end Expr

/-- R names predicate roles, classified by the form of the reply they
take. With no predicate roles this is just first-order arithmetic. -/
inductive Claim (R : Kind → Type) : Type → Kind → Type 1 where
  | empty : Claim R V .unit
  | eq (x y : Expr V) : Claim R V .unit
  | test (p : R k) (x : Expr V) : Claim R V k
  | both (a : Claim R V s) (b : Claim R V t) : Claim R V (.both s t)
  | either (a : Claim R V s) (b : Claim R V t) : Claim R V (.choice s t)
  | give (a : Claim R V s) (b : Claim R V t) : Claim R V (.give s t)
  | all (p : Claim R (Option V) k) : Claim R V (.give .num k)
  | witness (p : Claim R (Option V) k) : Claim R V (.both .num k)

abbrev Closed : Kind → Type := fun _ => Empty

namespace Claim
variable {V W U : Type} {R : Kind → Type} {s t : Kind}

def sub : {V : Type} → {s : Kind} → {W : Type} →
    (V → Expr W) → Claim R V s → Claim R W s
  | _,_,_,_,.empty => .empty
  | _,_,_,σ,.eq x y => .eq (x.sub σ) (y.sub σ)
  | _,_,_,σ,.test p x => .test p (x.sub σ)
  | _,_,_,σ,.both a b => .both (sub σ a) (sub σ b)
  | _,_,_,σ,.either a b => .either (sub σ a) (sub σ b)
  | _,_,_,σ,.give a b => .give (sub σ a) (sub σ b)
  | _,_,_,σ,.all p => .all (sub (Expr.under σ) p)
  | _,_,_,σ,.witness p => .witness (sub (Expr.under σ) p)

def weaken (p : Claim R V s) := sub Expr.shift p
def put (p : Claim R (Option V) s) (x : Expr V) := sub (Expr.plug x) p
def following (p : Claim R (Option V) s) := sub Expr.advance p
def yes : Claim R V .unit := .eq .base .base
def deny (p : Claim R V s) : Claim R V (.give s .unit) := .give p .empty

end Claim
end ReasonProblem.Written

namespace ReasonProblem.Written.Claim
open Script
variable {V W U : Type} {R : Kind → Type} {s : Kind}

private theorem identityUnder {σ : V → Expr V} (h : ∀ i, σ i = .var i) :
    ∀ j, Expr.under σ j = .var j := by
  intro j
  cases j with
  | none => rfl
  | some i => exact congrArg (Expr.sub Expr.shift) (h i)

theorem identity (p : Claim R V s) {σ : V → Expr V} (h : ∀ i, σ i = .var i) :
    sub σ p = p := by
  have expr {V : Type} {σ : V → Expr V} (h : ∀ i, σ i = .var i) (x : Expr V) :
      Expr.sub σ x = x := (Expr.pointwise h _).trans (Expr.unchanged x)
  induction p with
  | empty => rfl
  | eq => exact congrArg₂ eq (expr h _) (expr h _)
  | test => exact congrArg (test _) (expr h _)
  | both _ _ a b => exact congrArg₂ both (a h) (b h)
  | either _ _ a b => exact congrArg₂ either (a h) (b h)
  | give _ _ a b => exact congrArg₂ give (a h) (b h)
  | all _ a => exact congrArg all (a (identityUnder h))
  | witness _ a => exact congrArg witness (a (identityUnder h))

private theorem liftCompose {σ : V → Expr W} {τ : W → Expr U} {υ : V → Expr U}
    (e : ∀ i, Expr.sub τ (σ i) = υ i) :
    ∀ i, Expr.sub (Expr.under τ) (Expr.under σ i) = Expr.under υ i := by
  intro i
  cases i with
  | none => rfl
  | some i =>
    exact (Expr.shift_under τ (σ i)).trans (congrArg (Expr.sub Expr.shift) (e i))

theorem combine (p : Claim R V s) {σ : V → Expr W} {τ : W → Expr U} {υ : V → Expr U}
    (e : ∀ i, Expr.sub τ (σ i) = υ i) : sub τ (sub σ p) = sub υ p := by
  have expr {V W U : Type} {σ : V → Expr W} {τ : W → Expr U} {υ : V → Expr U}
      (e : ∀ i, Expr.sub τ (σ i) = υ i) (x : Expr V) :
      Expr.sub τ (Expr.sub σ x) = Expr.sub υ x :=
    (Expr.compose σ τ x).trans (Expr.pointwise e x)
  induction p generalizing W U with
  | empty => rfl
  | eq => exact congrArg₂ eq (expr e _) (expr e _)
  | test => exact congrArg (test _) (expr e _)
  | both _ _ a b => exact congrArg₂ both (a e) (b e)
  | either _ _ a b => exact congrArg₂ either (a e) (b e)
  | give _ _ a b => exact congrArg₂ give (a e) (b e)
  | all _ a => exact congrArg all (a (liftCompose e))
  | witness _ a => exact congrArg witness (a (liftCompose e))

theorem compose (p : Claim R V s) (σ : V → Expr W) (τ : W → Expr U) :
    sub τ (sub σ p) = sub (fun i => Expr.sub τ (σ i)) p :=
  combine p fun _ => rfl

theorem put_weaken (p : Claim R V s) (x : Expr V) : put (weaken p) x = p :=
  (combine p (σ := Expr.shift) (τ := Expr.plug x) (υ := Expr.var) (fun _ => rfl)).trans
    (identity p (fun _ => rfl))

/-- Replacing the outer input in 'for every y, x = y' by another free
role still compares the supplied value with the local y. -/
theorem avoid_capture (x : Expr V) :
    put (R := R) (.all (.eq (.var (some none)) (.var none))) x =
      .all (.eq (Expr.sub Expr.shift x) (.var none)) := rfl

end ReasonProblem.Written.Claim

namespace ReasonProblem.Written
open Script
namespace Expr
variable {V W : Type}

theorem plug_shift (t x : Expr V) : sub (plug x) (sub shift t) = t :=
  (compose shift (plug x) t).trans (unchanged t)

theorem advance_shift (t : Expr V) :
    sub advance (sub shift t) = sub shift t := compose shift advance t

end Expr

namespace Claim
variable {V W : Type} {R : Kind → Type} {s : Kind}

theorem sub_weaken (p : Claim R V s) (σ : V → Expr W) :
    sub (Expr.under σ) (weaken p) = weaken (sub σ p) :=
  (compose p Expr.shift (Expr.under σ)).trans (compose p σ Expr.shift).symm

theorem sub_put (p : Claim R (Option V) s) (σ : V → Expr W) (x : Expr V) :
    sub σ (put p x) = put (sub (Expr.under σ) p) (Expr.sub σ x) := by
  refine (compose p (Expr.plug x) σ).trans (combine p ?_).symm
  intro i
  cases i with
  | none => rfl
  | some i => exact Expr.plug_shift (σ i) _

theorem sub_following (p : Claim R (Option V) s) (σ : V → Expr W) :
    sub (Expr.under σ) (following p) = following (sub (Expr.under σ) p) := by
  refine (compose p Expr.advance (Expr.under σ)).trans (combine p ?_).symm
  intro i
  cases i with
  | none => rfl
  | some i => exact Expr.advance_shift (σ i)

end Claim
end ReasonProblem.Written
