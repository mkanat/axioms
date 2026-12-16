import ReasonProblem.Questions.Formula

/-! Simultaneous substitution in two sorts. A question argument
may be replaced by any writing with the same answers, even under
both sorts of quantifiers. -/
namespace ReasonProblem.Questions
open Current Arithmetic Written Script Selection
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

variable {V W X Y : Type}

namespace Form

def sub : {V W X Y : Type} → (V → Expr X) → (W → Y) → Form V W → Form X Y
  | _,_,_,_,_,_,.empty => .empty
  | _,_,_,_,σ,_,.eq x y => .eq (x.sub σ) (y.sub σ)
  | _,_,_,_,σ,τ,.test j x => .test (τ j) (x.sub σ)
  | _,_,_,_,σ,τ,.both a b => .both (sub σ τ a) (sub σ τ b)
  | _,_,_,_,σ,τ,.either a b => .either (sub σ τ a) (sub σ τ b)
  | _,_,_,_,σ,τ,.give a b => .give (sub σ τ a) (sub σ τ b)
  | _,_,_,_,σ,τ,.all a => .all (sub (Expr.under σ) τ a)
  | _,_,_,_,σ,τ,.witness a => .witness (sub (Expr.under σ) τ a)
  | _,_,_,_,σ,τ,.every a => .every (sub σ (Option.map τ) a)
  | _,_,_,_,σ,τ,.someQ a => .someQ (sub σ (Option.map τ) a)

def weaken (a : Form V W) := a.sub Expr.shift id
def raise (a : Form V W) := a.sub Expr.var some
def put (p : Form (Option V) W) (x : Expr V) := p.sub (Expr.plug x) id
def following (p : Form (Option V) W) := p.sub Expr.advance id
def supply (p : Form V (Option W)) (j : W) := p.sub Expr.var (bind id j)

theorem unchanged (a : Form V W) {σ : V → Expr V} {τ : W → W}
    (e : ∀ i, σ i = .var i) (g : ∀ j, τ j = j) :
    sub σ τ a = a := by
  have u {W : Type} {τ : W → W} (h : ∀ j, τ j = j) : ∀ j, Option.map τ j = j := by
    intro j
    cases j with
    | none => rfl
    | some i => exact congrArg some (h i)
  have extend {V : Type} {σ : V → Expr V} (h : ∀ i, σ i = .var i) :
      ∀ j, Expr.under σ j = .var j := by
    intro j
    cases j with
    | none => rfl
    | some i => exact congrArg (Expr.sub Expr.shift) (h i)
  have v {V : Type} {σ : V → Expr V} (h : ∀ i, σ i = .var i) (x : Expr V) :
      Expr.sub σ x = x := (Expr.pointwise h _).trans (Expr.unchanged x)
  induction a with
  | empty => rfl
  | eq => exact congrArg₂ eq (v e _) (v e _)
  | test => exact congrArg₂ test (g _) (v e _)
  | both _ _ a b => exact congrArg₂ both (a e g) (b e g)
  | either _ _ a b => exact congrArg₂ either (a e g) (b e g)
  | give _ _ a b => exact congrArg₂ give (a e g) (b e g)
  | all _ a => exact congrArg all (a (extend e) g)
  | witness _ a => exact congrArg witness (a (extend e) g)
  | every _ a => exact congrArg every (a e (u g))
  | someQ _ a => exact congrArg someQ (a e (u g))

end Form

namespace Mode
variable (m : Mode) {D : Type} [View m D]

theorem inside {d : W → D} {c : Y → D} {τ : W → Y}
    (e : ∀ j, m.Same (c (τ j)) (d j)) (w : D) :
    ∀ j, m.Same (bind c w (Option.map τ j)) (bind d w j) := by
  intro j
  cases j with
  | none => exact m.self w
  | some j => exact e j

theorem substitute (a : Form V W) {σ : V → Expr X} {τ : W → Y}
    {r : V → Count} {d : W → D} {s : X → Count} {c : Y → D}
    (e : ∀ i, (σ i).read s = r i) (g : ∀ j, m.Same (c (τ j)) (d j)) :
    m.holds (a.sub σ τ) s c ↔ m.holds a r d := by
  induction a generalizing X Y with
  | empty => exact Iff.rfl
  | eq x y => exact m.congr (congrArg₂ Eq (Expr.subst_value e x) (Expr.subst_value e y)).to_iff
  | test j x =>
    exact (g j _).trans (congrArg (m.atWord (d j)) (Expr.subst_value e x)).to_iff
  | both _ _ a b => exact m.congr (and_congr (a e g) (b e g))
  | either _ _ a b => exact m.congr (or_congr (a e g) (b e g))
  | give _ _ a b => exact imp_congr (a e g) (b e g)
  | all _ a => exact forall_congr' fun i => a (Expr.raise e i) g
  | witness _ a => exact m.congr (exists_congr fun i => a (Expr.raise e i) g)
  | every _ a => exact forall_congr' fun w => a e (m.inside g w)
  | someQ _ a => exact m.congr (exists_congr fun w => a e (m.inside g w))

theorem extensional (a : Form V W) (r : V → Count) {d c : W → D}
    (g : ∀ j, m.Same (c j) (d j)) :
    m.holds a r c ↔ m.holds a r d := by
  have e := m.substitute a (σ := Expr.var) (τ := id) (r := r) (s := r) (fun _ => rfl) g
  rw [Form.unchanged a (τ := id) (fun _ => rfl) (fun _ => rfl)] at e
  exact e

variable (r : V → Count) (d : W → D)

theorem weaken (a : Form V W) (i : Count) :
    m.holds a.weaken (bind r i) d ↔ m.holds a r d :=
  m.substitute a (σ := Expr.shift) (τ := id) (fun _ => rfl) (fun _ => m.self _)

theorem raise (a : Form V W) (w : D) :
    m.holds a.raise r (bind d w) ↔ m.holds a r d :=
  m.substitute a (σ := Expr.var) (τ := some) (fun _ => rfl) (fun _ => m.self _)

theorem put (a : Form (Option V) W) (x : Expr V) :
    m.holds (a.put x) r d ↔ m.holds a (bind r (x.read r)) d :=
  m.substitute a (σ := Expr.plug x) (τ := id) (by intro i; cases i <;> rfl) (fun _ => m.self _)

theorem following (a : Form (Option V) W) (i : Count) :
    m.holds a.following (bind r i) d ↔ m.holds a (bind r (next i)) d :=
  m.substitute a (σ := Expr.advance) (τ := id) (by intro j; cases j <;> rfl) (fun _ => m.self _)

theorem supply (a : Form V (Option W)) (j : W) :
    m.holds (a.supply j) r d ↔ m.holds a r (bind d (d j)) :=
  m.substitute a (σ := Expr.var) (τ := bind id j) (fun _ => rfl)
    (by intro i; cases i <;> exact m.self _)

end Mode
end ReasonProblem.Questions
