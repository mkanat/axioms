import ReasonProblem.Questions.Arithmetic

/-! Evaluate a coded arithmetic expression at a coded assignment.
The two inputs are numerals, as is the result. No satisfaction
relation enters this calculation. -/
namespace ReasonProblem.Questions
open Current Arithmetic Written Script Selection
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Satisfaction
open Quantity CollectionOrderSyntax Numbering Arity

def fetch (e i : Count) := firstPart (Attach.iterate e secondPart i)
theorem fetch_zero (e x : Count) : fetch (key x e) zero = x := firstPart_key _ _
theorem fetch_next (e x : Count) : ∀ i, fetch (key x e) (next i) = fetch e i := by
  have h : ∀ i, Attach.iterate (key x e) secondPart (next i) = Attach.iterate e secondPart i :=
    Attach.every _ (secondPart_key x e) fun i u => congrArg secondPart u
  exact fun i => congrArg firstPart (h i)

variable {V : Type}

def Assignment (a : Scope V) (r : V → Count) (e : Count) :=
  ∀ i, fetch e (a.slot i) = r i

theorem Assignment.extend {a : Scope V} {r : V → Count} {e : Count}
    (h : Assignment a r e) (x : Count) : Assignment a.more (bind r x) (key x e) := by
  intro j
  cases j with
  | none => exact fetch_zero e _
  | some i => exact (fetch_next e x _).trans (h i)

abbrev Table := Kind.give .num MapKind

def line (g : Value Table) (e w : Count) :=
  let op := firstPart w
  let t := secondPart w
  if agrees op Mark.ref then fetch e t
  else if agrees op Mark.base then zero
  else if agrees op Mark.step then next (g e t)
  else if agrees op Mark.equal then plus (g e (firstPart t)) (g e (secondPart t))
  else times (g e (firstPart t)) (g e (secondPart t))

namespace Program
open Instructions
variable {s : Kind} {a b : Value s → Count}

def lookup (e : Makes s a) (i : Makes s b) : Makes s (fun u => fetch (a u) (b u)) :=
  firstProgram.after (iterateFor (s := s) (t := .num) (step := fun _ => secondPart) i e
    (secondProgram.after (result s .num)))

def body {g : Value s → Value Table} (p : Gives s Table g) (e : Makes s a) (w : Makes s b) :
    Makes s (fun x => line (g x) (a x) (b x)) :=
  let op := firstProgram.after w
  let t := secondProgram.after w
  let read := Build.call p e
  let l := Build.call read (firstProgram.after t)
  let r := Build.call read (secondProgram.after t)
  conditional (eq op (value _ Mark.ref)) (lookup e t) <|
    conditional (eq op (value _ Mark.base)) (value _ zero) <|
    conditional (eq op (value _ Mark.step)) (more (Build.call read t)) <|
    conditional (eq op (value _ Mark.equal)) (add l r) (multiply l r)

def main := body (((use Table).extend .num).extend .num)
    ((last Table .num).extend .num) (last (.both Table .num) .num)
def deeper : Code Table Table := .keep (.keep main.code)
def rows := Attach.iterate (X := Value Table) (fun _ _ => zero) (eval deeper)
theorem moreRows (n e w : Count) :
    rows (next n) e w = line (rows n) e w := main.ok ((rows n,e),w)

def valueOf (e w : Count) := rows (next w) e w

def allRows : Gives .num Table rows :=
  iterateFor (s := .num) (t := Table) (step := fun _ => eval deeper)
    (use .num) (written (.keep (.keep .base))) ((written deeper).after (result _ _))

def run (e : Makes s a) (w : Makes s b) : Makes s (fun u => valueOf (a u) (b u)) :=
  let c := Build.call (Build.call (allRows.after (more w)) e) w
  c

def paired := run firstProgram secondProgram

end Program

open Program

private theorem no_step (x : Count) : agrees (next x) zero = false := by
  cases e : agrees (next x) zero
  · rfl
  exact (no_zero x ((agrees_iff _ _).mp e)).elim

private theorem same_step (x y : Count) : agrees (next x) (next y) = agrees x y :=
  same_answer ((agrees_iff _ _).trans ((Iff.intro cancel (congrArg next)).trans
    (agrees_iff _ _).symm))

variable {a : Scope V} {r : V → Count} {e : Count}

theorem calculates (h : Assignment a r e) (x : Expr V) (n : Count) (u : term a x <ₙ n) :
    rows n e (term a x) = x.read r := by
  induction x generalizing n <;>
    obtain ⟨k,rfl⟩ := (split n).resolve_left fun f => not_lt_zero _ (f ▸ u)
  all_goals rw [moreRows,line]
  all_goals simp only [term,Numbering.var,Numbering.start,Numbering.step,Numbering.sum,Numbering.product,Numbering.binary,firstPart_key,
    secondPart_key,Mark.both,Mark.equal,Mark.witness,Mark.all,Mark.step,Mark.base,Mark.ref,
    no_step,same_step,-eq_self]
  · exact h _
  · rfl
  · rename_i t ih
    exact congrArg next (ih k ((key_right _ Mark.step).then_le (lt_next.mp u)))
  · rename_i x y l r'
    have z : sum (term a x) (term a y) ≤ₙ k := lt_next.mp u
    exact congrArg₂ plus (l k ((left_short _ _ _).then_le z)) (r' k ((right_short _ _ _).then_le z))
  rename_i x y l r'
  have z : product (term a x) (term a y) ≤ₙ k := lt_next.mp u
  exact congrArg₂ times (l k ((left_short _ _ _).then_le z)) (r' k ((right_short _ _ _).then_le z))

theorem expression (h : Assignment a r e) (x : Expr V) :
    valueOf e (term a x) = x.read r :=
  calculates h x _ (before _)

def calculation {f g : Describe.Env V → Count} (a : Describe.Names f) (b : Describe.Names g) :
    Describe.Names (fun r => valueOf (f r) (g r)) := by
  let q := Describe.Names.compiled paired (a.couple b)
  constructor
  apply q.graph.byIff
  intro r
  rw [firstPart_key,secondPart_key]

end Satisfaction
end ReasonProblem.Questions
