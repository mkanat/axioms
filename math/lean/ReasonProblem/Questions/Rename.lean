import ReasonProblem.Questions.Deduction

/-! Renaming under either binder and substitution of a term.
The two sorts have separate scopes. -/
namespace ReasonProblem.Questions
open Current Arithmetic Written Script Selection
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Form
variable {V W X Y Z U : Type}

private theorem lifted {σ : V → Expr X} {ρ : X → Expr Z} {δ : V → Expr Z}
    (e : ∀ i, Expr.sub ρ (σ i) = δ i) :
    ∀ i, Expr.sub (Expr.under ρ) (Expr.under σ i) = Expr.under δ i := by
  intro i
  cases i with
  | none => rfl
  | some i => exact (Expr.shift_under ρ (σ i)).trans (congrArg (Expr.sub Expr.shift) (e i))

private theorem more {τ : W → Y} {η : Y → U} {ζ : W → U}
    (e : ∀ j, η (τ j) = ζ j) :
    ∀ j, Option.map η (Option.map τ j) = Option.map ζ j := by
  intro j
  cases j with
  | none => rfl
  | some j => exact congrArg some (e j)

theorem combine (a : Form V W) {σ : V → Expr X} {ρ : X → Expr Z} {δ : V → Expr Z}
    {τ : W → Y} {η : Y → U} {ζ : W → U}
    (e : ∀ i, Expr.sub ρ (σ i) = δ i) (g : ∀ j, η (τ j) = ζ j) :
    sub ρ η (sub σ τ a) = sub δ ζ a := by
  have expr {V X Z : Type} {σ : V → Expr X} {ρ : X → Expr Z} {δ : V → Expr Z}
      (e : ∀ i, Expr.sub ρ (σ i) = δ i) (x : Expr V) :
      Expr.sub ρ (Expr.sub σ x) = Expr.sub δ x :=
    (Expr.compose σ ρ x).trans (Expr.pointwise e x)
  induction a generalizing X Y Z U with
  | empty => rfl
  | eq => exact congrArg₂ eq (expr e _) (expr e _)
  | test => exact congrArg₂ test (g _) (expr e _)
  | both _ _ a b => exact congrArg₂ both (a e g) (b e g)
  | either _ _ a b => exact congrArg₂ either (a e g) (b e g)
  | give _ _ a b => exact congrArg₂ give (a e g) (b e g)
  | all _ a => exact congrArg all (a (lifted e) g)
  | witness _ a => exact congrArg witness (a (lifted e) g)
  | every _ a => exact congrArg every (a e (more g))
  | someQ _ a => exact congrArg someQ (a e (more g))

theorem compose (a : Form V W) (σ : V → Expr X) (τ : W → Y) (ρ : X → Expr Z) (η : Y → U) :
    sub ρ η (sub σ τ a) = sub (fun i => Expr.sub ρ (σ i)) (fun j => η (τ j)) a :=
  combine a (fun _ => rfl) (fun _ => rfl)

theorem recover (a : Form (Option V) W) :
    put (sub (Expr.under Expr.shift) id a) (.var none) = a := by
  refine (combine a (δ := .var) (ζ := id) (σ := Expr.under Expr.shift)
    (ρ := Expr.plug (.var none)) (τ := id) (η := id) ?_ (fun _ => rfl)).trans
    (unchanged _ (fun _ => rfl) (fun _ => rfl))
  intro i
  cases i <;> rfl

theorem recovered (a : Form V (Option W)) :
    supply (sub Expr.var (Option.map some) a) none = a := by
  refine (combine a (δ := .var) (ζ := id) (σ := Expr.var)
    (ρ := Expr.var) (τ := Option.map some) (η := bind id none)
    (fun _ => rfl) ?_).trans (unchanged _ (fun _ => rfl) (fun _ => rfl))
  intro i
  cases i <;> rfl

variable (σ : V → Expr X) (τ : W → Y)

theorem weakened (a : Form V W) : sub (Expr.under σ) τ a.weaken = (sub σ τ a).weaken :=
  (compose a Expr.shift id (Expr.under σ) τ).trans (compose a σ τ Expr.shift id).symm

theorem raised (a : Form V W) : sub σ (Option.map τ) a.raise = (sub σ τ a).raise := by
  refine (compose a .var some σ (Option.map τ)).trans (combine a ?_ ?_).symm
  case refine_2 => exact fun _ => rfl
  exact fun _ => Expr.unchanged _

theorem supplied (a : Form V (Option W)) (j : W) :
    sub σ τ (supply a j) = supply (sub σ (Option.map τ) a) (τ j) := by
  refine (compose a .var (bind id j) σ τ).trans (combine a (fun _ => Expr.unchanged _) ?_).symm
  intro k
  cases k <;> rfl

theorem inserted (a : Form (Option V) W) (x : Expr V) :
    sub σ τ (put a x) = put (sub (Expr.under σ) τ a) (x.sub σ) := by
  refine (compose a (Expr.plug x) id σ τ).trans (combine a ?_ ?_).symm
  case refine_2 => exact fun _ => rfl
  intro i
  cases i with
  | none => rfl
  | some i => exact Expr.plug_shift _ _

theorem after (a : Form (Option V) W) :
    sub (Expr.under σ) τ a.following = (sub (Expr.under σ) τ a).following := by
  refine (compose a Expr.advance id (Expr.under σ) τ).trans (combine a ?_ ?_).symm
  case refine_2 => exact fun _ => rfl
  intro i
  cases i with
  | none => rfl
  | some i => exact Expr.advance_shift _

theorem comprehended (a : Form (Option V) W) :
    sub σ τ a.comprehension = (sub (Expr.under σ) τ a).comprehension :=
  congrArg (fun b => someQ (all ((test none (.var none)).equiv b)))
    (raised (Expr.under σ) τ a)

theorem numerical_sub (a : Form V W) (h : a.numerical) : (a.sub σ τ).numerical := by
  induction a generalizing X Y with
  | empty | eq | test => exact trivial
  | both _ _ u v | either _ _ u v | give _ _ u v => exact ⟨u _ _ h.1,v _ _ h.2⟩
  | all _ u | witness _ u => exact u _ _ h
  | every | someQ => exact False.elim h

end Form
end ReasonProblem.Questions
