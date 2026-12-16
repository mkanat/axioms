import ReasonProblem.Logic.Source

/-! Read arbitrarily supplied writing, with no presupposition of well-formedness.
The binary tree concerns the layout of the writing only. A literal node
in the layout never instructs the Observer to group its two marks. -/
namespace ReasonProblem.Reading
open ReasonSpace Term Written Script
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

abbrev Tree := Term Bool

structure Scope (V : Type) where
  write : V → Tree
  read : Tree → Option V
  ok : ∀ i, read (write i) = some i

def closed : Scope Empty := ⟨Empty.elim,fun _ => none,fun i => Empty.elim i⟩

variable {V : Type} {s : Kind}

def Scope.more (σ : Scope V) : Scope (Option V) :=
  ⟨bind (fun i => joint (point false) (σ.write i)) (point true),
    fun t => match t with
      | .point true => some none
      | .joint (.point false) x => (σ.read x).map some
      | _ => none,
    by
      intro j
      cases j with
      | none => rfl
      | some i =>
        change (σ.read (σ.write i)).map some = _
        rw [σ.ok]
        rfl⟩

def writeExpr (σ : Scope V) : Expr V → Tree
  | .var i => joint (point false) (σ.write i)
  | .base => point false
  | .step x => joint (point true) (writeExpr σ x)
  | .add x y => joint (joint (point false) (writeExpr σ x)) (writeExpr σ y)
  | .mul x y => joint (joint (point true) (writeExpr σ x)) (writeExpr σ y)

def readExpr (σ : Scope V) : Tree → Option (Expr V)
  | .point false => some .base
  | .joint (.point false) i => (σ.read i).map .var
  | .joint (.point true) x => (readExpr σ x).map .step
  | .joint (.joint (.point false) x) y => do
    return .add (← readExpr σ x) (← readExpr σ y)
  | .joint (.joint (.point true) x) y => do
    return .mul (← readExpr σ x) (← readExpr σ y)
  | .point true | .joint (.joint (.joint _ _) _) _ => none

theorem expr_ok (σ : Scope V) (t : Expr V) : readExpr σ (writeExpr σ t) = some t := by
  induction t with
  | var i =>
    change (σ.read (σ.write i)).map Expr.var = _
    rw [σ.ok]
    rfl
  | base => rfl
  | step _ h => rw [writeExpr,readExpr,h]; rfl
  | add _ _ l r | mul _ _ l r => rw [writeExpr,readExpr,l,r]; rfl

abbrev Formula (V : Type) := (s : Kind) × Claim Closed V s

def write : {V : Type} → Scope V → {s : Kind} → Claim Closed V s → Tree
  | _,_,_,.empty => point false
  | _,σ,_,.eq x y => joint (joint (point false) (writeExpr σ x)) (writeExpr σ y)
  | _,_,_,.test p _ => Empty.elim p
  | _,σ,_,.both a b => joint (joint (point true) (write σ a)) (write σ b)
  | _,σ,_,.either a b =>
    joint (joint (joint (point false) (point false)) (write σ a)) (write σ b)
  | _,σ,_,.give a b =>
    joint (joint (joint (point true) (point false)) (write σ a)) (write σ b)
  | _,σ,_,.all p => joint (point false) (write σ.more p)
  | _,σ,_,.witness p => joint (point true) (write σ.more p)

def readSmall (σ : Scope V) (t : Tree) : Option (ULift.{1} (Expr V)) :=
  match readExpr σ t with
  | none => none
  | some x => some ⟨x⟩

theorem small_ok (σ : Scope V) (t : Expr V) :
    readSmall σ (writeExpr σ t) = some ⟨t⟩ := by
  unfold readSmall
  rw [expr_ok]

def read : {V : Type} → Scope V → Tree → Option (Formula V)
  | _,_,.point false => some ⟨_,.empty⟩
  | _,σ,.joint (.joint (.point false) x) y => do
    return ⟨_,.eq (← readSmall σ x).down (← readSmall σ y).down⟩
  | _,σ,.joint (.joint (.point true) x) y => do
    return ⟨_,.both (← read σ x).2 (← read σ y).2⟩
  | _,σ,.joint (.joint (.joint (.point false) (.point false)) x) y => do
    return ⟨_,.either (← read σ x).2 (← read σ y).2⟩
  | _,σ,.joint (.joint (.joint (.point true) (.point false)) x) y => do
    return ⟨_,.give (← read σ x).2 (← read σ y).2⟩
  | _,σ,.joint (.point false) x => do return ⟨_,.all (← read σ.more x).2⟩
  | _,σ,.joint (.point true) x => do return ⟨_,.witness (← read σ.more x).2⟩
  | _,_,.point true
  | _,_,.joint (.joint (.joint (.point _) (.point true)) _) _
  | _,_,.joint (.joint (.joint (.point _) (.joint _ _)) _) _
  | _,_,.joint (.joint (.joint (.joint _ _) _) _) _ => none

theorem read_ok (σ : Scope V) (p : Claim Closed V s) :
    read σ (write σ p) = some ⟨_,p⟩ := by
  induction p with
  | empty => rfl
  | test p _ => exact Empty.elim p
  | eq x y => rw [write,read,small_ok,small_ok]; rfl
  | both _ _ l r | either _ _ l r | give _ _ l r => rw [write,read,l,r]; rfl
  | all _ a | witness _ a => rw [write,read,a]; rfl

theorem distinguishes (σ : Scope V) (p q : Formula V)
    (e : write σ p.2 = write σ q.2) : p = q := by
  have eq : some p = some q := (read_ok σ p.2).symm.trans
    ((congrArg (read σ) e).trans (read_ok σ q.2))
  exact Option.some.inj eq

end ReasonProblem.Reading
