import ReasonProblem.Current

/-! Attaching evidence using the existing traversal of a numeral's
finite Collection expression. We give two proofs of the erasure property. -/
namespace ReasonProblem.Attach
open ReasonSpace Current Numerals
universe u

def iterate {X : Type u} (z : X) (f : X → X) (x : Count) : X :=
  fold z f x.val

theorem start {X : Type u} (z : X) (f : X → X) : iterate z f zero = z := rfl
theorem pair_at {X : Type u} (z : X) (f : X → X) (x : Count) :
    iterate z f (next x) = f (iterate z f x) := rfl

def Rigid := ∀ g : Count → Count, g zero = zero →
  (∀ x, g (next x) = next (g x)) → ∀ x, g x = x

def shape : Term Bool → Prop
  | .point i => i = true
  | .joint l r => l = .point false ∧ Numeral false true r

theorem inspect {t : Term Bool} (h : Numeral false true t) : shape t := by
  cases h with
  | base => exact rfl
  | more k => exact ⟨rfl,k⟩

/-- First verification by reading each finite spelling. -/
theorem rigid : Rigid := by
  intro g hz hs x
  obtain ⟨t,h⟩ := x
  induction t with
  | point i =>
    have e : i = true := inspect h
    cases e
    exact hz
  | joint l r _ ih =>
    have e : l = .point false ∧ Numeral false true r := inspect h
    obtain ⟨rfl,k⟩ := e
    exact (hs ⟨r,k⟩).trans (congrArg next (ih k))

variable {P : Count → Type u} (z : P zero) (f : ∀ x, P x → P (next x))

def extend (u : Σ x, P x) : Σ x, P x := ⟨next u.1, f _ u.2⟩
def tag (x : Count) := iterate (X := Σ y, P y) ⟨zero,z⟩ (extend f) x

theorem erase (r : Rigid) (x : Count) : (tag z f x).1 = x :=
  r (fun y => (tag z f y).1) rfl (fun _ => rfl) x

def read (r : Rigid) (x : Count) : P x := (erase z f r x) ▸ (tag z f x).2

theorem read_zero (r : Rigid) : read z f r zero = z := rfl

private theorem transport (u : Σ x, P x) (x : Count) (e : u.1 = x) :
    (congrArg next e ▸ (extend f u).2 : P (next x)) = f x (e ▸ u.2) := by
  cases e
  rfl

theorem read_next (r : Rigid) (x : Count) :
    read z f r (next x) = f x (read z f r x) :=
  transport f (tag z f x) x (erase z f r x)

/-- A single traversal with a result attached to the current numeral. -/
def attach : ∀ x, P x := read z f rigid

theorem begin_at : attach z f zero = z := rfl
theorem continue_at (x : Count) : attach z f (next x) = f x (attach z f x) :=
  read_next z f rigid x

theorem induction_from (r : Rigid) (Q : Count → Prop) (base : Q zero)
    (more : ∀ x, Q x → Q (next x)) (x : Count) : Q x :=
  (read (P := fun x => PLift (Q x)) ⟨base⟩ (fun y p => ⟨more y p.down⟩) r x).down

theorem every (Q : Count → Prop) (base : Q zero)
    (more : ∀ x, Q x → Q (next x)) : ∀ x, Q x :=
  induction_from rigid Q base more

theorem iff_induction : Rigid ↔
    ∀ Q : Count → Prop, Q zero → (∀ x, Q x → Q (next x)) → ∀ x, Q x := by
  refine ⟨induction_from,?_⟩
  intro ind g base step
  exact ind (fun x => g x = x) base (fun x h => (step x).trans (congrArg next h))

/-- Pointwise uniqueness requires no function extensionality. -/
theorem unique (g : ∀ x, P x) (base : g zero = z)
    (step : ∀ x, g (next x) = f x (g x)) (x : Count) : g x = attach z f x := by
  apply every (fun n => g n = attach z f n) base _ x
  intro n ih
  exact (step n).trans ((congrArg (f n) ih).trans (continue_at z f n).symm)

def recOn {X : Type u} (z : X) (f : Count → X → X) : Count → X :=
  attach (P := fun _ => X) z f

theorem unique_rec {X : Type u} (z : X) (f : Count → X → X)
    (g : Count → X) (base : g zero = z) (step : ∀ x, g (next x) = f x (g x)) :
    ∀ x, g x = recOn z f x :=
  unique (P := fun _ => X) z f g base step

end ReasonProblem.Attach
