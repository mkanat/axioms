import ReasonProblem.Proofs.Spelling

/-! A numerical traversal for substitution. The argument passed below
a binder is changed by a written instruction. The evaluator uses only a
finite depth supplied by the code being traversed. -/
namespace ReasonProblem.Numbering
open Current Arithmetic Quantity CollectionOrderSyntax Written Script Selection
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

open Arity Instructions

abbrev MapKind := Kind.give .num .num
abbrev Walker := Kind.give MapKind MapKind
abbrev Map := Count → Count
abbrev Visit := Map → Count → Count
abbrev Extend := Code MapKind MapKind

def layer (l : Extend) (g : Visit) (σ : Map) (w : Count) :=
  let tag := firstPart w
  let a := secondPart w
  if agrees tag Mark.ref then σ a
  else if agrees tag Mark.base then start
  else if agrees tag Mark.step then step (g σ a)
  else if agrees tag Mark.all || agrees tag Mark.witness then key tag (g (eval l σ) a)
  else binary tag (g σ (firstPart a)) (g σ (secondPart a))

namespace Build
variable {s : Kind} {x : Value s → Count} {m : Value s → Map} {v : Value s → Visit}

def call {a b : Kind} {f : Value s → Value a → Value b} {y : Value s → Value a}
    (p : Gives s (.give a b) f) (q : Gives s a y) :
    Gives s b (fun u => f u (y u)) := by
  refine ⟨.fill p.code q.code,?_⟩
  intro u
  exact congrArg₂ (fun (g : Value a → Value b) arg => g arg) (p.ok u) (q.ok u)

def atIndex (p : Makes s x) := firstProgram.after p
def inside (p : Makes s x) := secondProgram.after p
def fixed (n : Count) := value s n
def mark (i : Count) (p : Makes s x) := couple (fixed i) p

def body (l : Extend) (g : Gives s Walker v) (σ : Gives s MapKind m) (w : Makes s x) :
    Makes s (fun u => layer l (v u) (m u) (x u)) :=
  let t := atIndex w
  let a := inside w
  let child := call g σ
  conditional (eq t (fixed Mark.ref)) (call σ a) <|
  conditional (eq t (fixed Mark.base)) (mark Mark.base (fixed zero)) <|
  conditional (eq t (fixed Mark.step)) (mark Mark.step (call child a)) <|
  conditional (or (eq t (fixed Mark.all)) (eq t (fixed Mark.witness)))
    (couple t (call (call g ((written l).after σ)) a))
    (couple t (couple (call child (atIndex a)) (call child (inside a))))

def inner (l : Extend) :=
  body l (((use Walker).extend MapKind).extend .num)
    ((last Walker MapKind).extend .num) (last (.both Walker MapKind) .num)

def deeper (l : Extend) : Code Walker Walker := .keep (.keep (inner l).code)

theorem deeper_correct (l : Extend) (g : Visit) (σ : Map) (w : Count) :
    eval (deeper l) g σ w = layer l g σ w :=
  (inner l).ok ((g,σ),w)

end Build

def walk (l : Extend) := Attach.iterate (X := Visit) (fun _ _ => zero) (eval (Build.deeper l))

theorem another (l : Extend) (n : Count) (σ : Map) (x : Count) :
    walk l (next n) σ x = layer l (walk l n) σ x :=
  Build.deeper_correct l (walk l n) σ x

def traverse (l : Extend) (σ : Map) (x : Count) :=
  walk l (next x) σ x

namespace Build
def walking (l : Extend) : Gives .num Walker (walk l) :=
  iterateFor (s := .num) (t := Walker) (step := fun _ => eval (deeper l))
    (use .num) (written (.keep (.keep .base))) ((written (deeper l)).after (result _ _))

def traversal {s : Kind} {x : Value s → Count} {m : Value s → Map}
    (l : Extend) (σ : Gives s MapKind m) (a : Makes s x) :
    Makes s (fun u => traverse l (m u) (x u)) :=
  let q := call (call ((walking l).after (more a)) σ) a
  q

end Build
end ReasonProblem.Numbering
