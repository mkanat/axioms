import ReasonProblem.Finite.Uniform

/-! A fragment whose formulas themselves supply all required decisions.
The quantifier bounds are earlier expressions. No predicate oracle occurs. -/
namespace ReasonProblem.BoundedQuestion
open Current Quantity CollectionOrderSyntax Script Written Selection Instructions
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

inductive Form : Type → Type 1 where
  | equal (x y : Expr V) : Form V
  | less (x y : Expr V) : Form V
  | member (x y : Expr V) : Form V
  | related (g x y : Expr V) : Form V
  | deny (p : Form V) : Form V
  | both (p q : Form V) : Form V
  | either (p q : Form V) : Form V
  | existsLt (n : Expr V) (p : Form (Option V)) : Form V
  | everyLt (n : Expr V) (p : Form (Option V)) : Form V
  | existsIn (a : Expr V) (p : Form (Option V)) : Form V
  | everyIn (a : Expr V) (p : Form (Option V)) : Form V

def holds : {V : Type} → Form V → (V → Count) → Prop
  | _,.equal x y,r => x.read r = y.read r
  | _,.less x y,r => x.read r <ₙ y.read r
  | _,.member x y,r => member (x.read r) (y.read r) = true
  | _,.related g x y,r => relates (g.read r) (x.read r) (y.read r) = true
  | _,.deny p,r => ¬holds p r
  | _,.both p q,r => holds p r ∧ holds q r
  | _,.either p q,r => holds p r ∨ holds q r
  | _,.existsLt n p,r => ∃ i, i <ₙ n.read r ∧ holds p (bind r i)
  | _,.everyLt n p,r => ∀ i, i <ₙ n.read r → holds p (bind r i)
  | _,.existsIn a p,r => ∃ i, member i (a.read r) = true ∧ holds p (bind r i)
  | _,.everyIn a p,r => ∀ i, member i (a.read r) = true → holds p (bind r i)

def ask : {V : Type} → Form V → (V → Count) → Bool
  | _,.equal x y,r => agrees (x.read r) (y.read r)
  | _,.less x y,r => Quantity.less (x.read r) (y.read r)
  | _,.member x y,r => member (x.read r) (y.read r)
  | _,.related g x y,r => relates (g.read r) (x.read r) (y.read r)
  | _,.deny p,r => !(ask p r)
  | _,.both p q,r => ask p r && ask q r
  | _,.either p q,r => ask p r || ask q r
  | _,.existsLt n p,r => someBefore (n.read r) (fun i => ask p (bind r i))
  | _,.everyLt n p,r => allBefore (n.read r) (fun i => ask p (bind r i))
  | _,.existsIn a p,r => someIn (a.read r) (fun i => ask p (bind r i))
  | _,.everyIn a p,r => allIn (a.read r) (fun i => ask p (bind r i))

theorem answers {V : Type} (p : Form V) (r : V → Count) : ask p r = true ↔ holds p r := by
  induction p with
  | equal => exact agrees_iff _ _
  | less => exact less_iff _ _
  | member | related => exact Iff.rfl
  | deny p ih => exact (negate_iff _).trans (not_congr (ih r))
  | both p q h k => exact (both_iff _ _).trans (and_congr (h r) (k r))
  | either p q h k => exact (one_iff _ _).trans (or_congr (h r) (k r))
  | existsLt n p ih =>
    exact (some_iff _ _).trans (exists_congr fun i => and_congr Iff.rfl (ih (bind r i)))
  | everyLt n p ih =>
    exact (all_iff _ _).trans (forall_congr' fun i => imp_congr Iff.rfl (ih (bind r i)))
  | existsIn a p ih =>
    exact (some_in _ _).trans (exists_congr fun i => and_congr Iff.rfl (ih (bind r i)))
  | everyIn a p ih =>
    exact (all_in _ _).trans (forall_congr' fun i => imp_congr Iff.rfl (ih (bind r i)))

variable {s : Kind} {V : Type}
abbrev Access (s : Kind) (r : Value s → V → Count) := ∀ i, Makes s (fun x => r x i)

def argument {r : Value s → V → Count} (a : Access s r) (e : Expr V) :
    Makes s (fun x => e.read (r x)) :=
  ⟨e.write (fun i => (a i).code),fun x => Expr.computes (fun i => (a i).ok x) e⟩

def under {r : Value s → V → Count} (a : Access s r) :
    Access (.both s .num) (fun x => bind (r x.1) x.2)
  | none => last _ _
  | some i => (a i).extend _

def compile : {V : Type} → (p : Form V) → {s : Kind} → {r : Value s → V → Count} →
    Access s r → Asks s (fun x => ask p (r x))
  | _,.equal x y,_,_,a => eq (argument a x) (argument a y)
  | _,.less x y,_,_,a => lt (argument a x) (argument a y)
  | _,.member x y,_,_,a => inspect (argument a x) (argument a y)
  | _,.related g x y,_,_,a => related (argument a g) (argument a x) (argument a y)
  | _,.deny p,_,_,a => negate (compile p a)
  | _,.both p q,_,_,a => and (compile p a) (compile q a)
  | _,.either p q,_,_,a => or (compile p a) (compile q a)
  | _,.existsLt n p,_,r,a => anyBefore (p := fun x i => ask p (bind (r x) i))
      (argument a n) (compile p (under a))
  | _,.everyLt n p,_,r,a => everyBefore (p := fun x i => ask p (bind (r x) i))
      (argument a n) (compile p (under a))
  | _,.existsIn n p,_,r,a => anyIn (p := fun x i => ask p (bind (r x) i))
      (argument a n) (compile p (under a))
  | _,.everyIn n p,_,r,a => everyIn (p := fun x i => ask p (bind (r x) i))
      (argument a n) (compile p (under a))

def filterBy (p : Form (Option Empty)) :=
  filter (p := fun _ i => ask p (bind absent i)) (use .num)
    (compile p (s := .both .num .num) (r := fun x => bind absent x.2)
      (under (r := fun _ => absent) (fun i => Empty.elim i)))

theorem exact_filter (p : Form (Option Empty)) (a : Count) :
    Separates a (fun i => holds p (bind absent i))
      (content (run (filterBy p).code (.num a)).1) := by
  rw [answer,(filterBy p).ok]
  exact fun i => (restricted _ _ _).trans (and_congr Iff.rfl (answers _ _))

end ReasonProblem.BoundedQuestion
