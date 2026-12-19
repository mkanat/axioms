import ReasonProblem.Interpreter.Step

/-! Compile the interpreter into the very same language. Each
additional layer uses only a supplied previous layer. -/
namespace ReasonProblem.Simulate
open Current Quantity Selection Arity Script Instructions
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

abbrev EngineType := Kind.give .num (.give .num .num)
abbrev Supplies (s : Kind) (f : Value s → Engine) := Gives s EngineType f

abbrev Built (a : Layer) := ∀ {s : Kind} {f : Value s → Engine} {p x : Value s → Count},
  Supplies s f → Makes s p → Makes s x → Makes s (fun u => a (f u) (p u) (x u))

namespace Build
variable {s : Kind} {f : Value s → Engine} {p x : Value s → Count}

def left (p : Makes s x) : Makes s (fun u => firstPart (x u)) := firstProgram.after p
def right (p : Makes s x) : Makes s (fun u => secondPart (x u)) := secondProgram.after p
def tail (p : Makes s x) : Makes s (fun u => rest (x u)) :=
  (written Written.Examples.halve).after p

def invoke (h : Supplies s f) (a : Makes s p) (b : Makes s x) :
    Makes s (fun u => f u (p u) (x u)) := by
  refine ⟨.fill (.fill h.code a.code) b.code,?_⟩
  intro u
  change eval h.code u (eval a.code u) (eval b.code u) = _
  rw [h.ok,a.ok,b.ok]

def constant (n : Count) := value s n

def literalOf (p : Makes s x) : Makes s (fun u => literal (x u)) :=
  iterateFor (s := s) (t := .num) (step := fun _ => key Tag.step)
    p (constant (key Tag.base zero)) (couple (constant Tag.step) (result s .num))

def waiting {q : Value s → Count → Count} (a : Makes s p)
    (b : Makes s (fun u => q u (prior (p u)))) : Makes s (fun u => waitFor (p u) (q u)) :=
  conditional (atStart a) (constant zero) b

def take : Built Op.take := fun _ _ x => Instructions.more x
def base : Built Op.base := fun _ _ _ => constant (next zero)

def step : Built Op.step := fun f p x =>
  let a := invoke f p x
  waiting (q := fun _ n => next (next n)) a
    (Instructions.more (Instructions.more (previousNumber a)))

def thenDo : Built Op.thenDo := by
  intro s f p x h a b
  let r := invoke h (left a) b
  exact waiting (q := fun u n => f u (secondPart (p u)) n) r
    (invoke h (right a) (previousNumber r))

def pair : Built Op.pair := by
  intro s f p x h a b
  let r := invoke h (left a) b
  let t := invoke h (right a) b
  exact waiting (q := fun u m => waitFor (f u (secondPart (p u)) (x u))
    (fun n => next (key m n))) r
    (waiting (q := fun u n => next (key (prior (f u (firstPart (p u)) (x u))) n)) t
      (Instructions.more (couple (previousNumber r) (previousNumber t))))

def first : Built Op.first := fun f p x =>
  let a := invoke f p x
  waiting (q := fun _ i => next (front false i)) a
    (Instructions.more (push (givenAnswer _ false) (previousNumber a)))

def second : Built Op.second := fun f p x =>
  let a := invoke f p x
  waiting (q := fun _ i => next (front true i)) a
    (Instructions.more (push (givenAnswer _ true) (previousNumber a)))

def branch : Built Op.branch := by
  intro s f p x h a b
  let r := invoke h (left a) b
  let i := previousNumber r
  exact waiting (q := fun u j =>
    f u (if head j then secondPart (secondPart (p u)) else firstPart (secondPart (p u)))
      (key (x u) (rest j))) r
    (invoke h (conditional (firstAnswer.after i) (right (right a)) (left (right a)))
      (couple b (tail i)))

def keep : Built Op.keep := fun _ p x => Instructions.more (couple p x)

def fill : Built Op.fill := by
  intro s f p x h a b
  let r := invoke h (left a) b
  let t := invoke h (right a) b
  let g := fun u (c i : Count) => f u (firstPart c) (key (secondPart c) i)
  exact waiting (q := fun u c => waitFor (f u (secondPart (p u)) (x u)) (g u c)) r
    (waiting (q := fun u => g u (prior (f u (firstPart (p u)) (x u)))) t
      (invoke (f := f) h (left (previousNumber r))
        (couple (right (previousNumber r)) (previousNumber t))))

end Build
end ReasonProblem.Simulate

namespace ReasonProblem.Simulate.Build
open Current Quantity Selection Arity Script Instructions

def repeatOn : Built Op.repeatOn := by
  intro s f p x h a b
  let r := invoke h (left a) b
  let i := previousNumber r
  let j := previousNumber i
  let q := right a
  let prev := couple (constant Tag.repeatOn) (couple (literalOf j) q)
  let g := fun u n c => f u (secondPart (secondPart (p u))) (triple (x u) (prior n) c)
  let body := fun u n =>
    if isFirst n then f u (firstPart (secondPart (p u))) (x u)
    else waitFor (f u (key Tag.repeatOn (key (literal (prior n)) (secondPart (p u)))) (x u))
      (g u n)
  let t := invoke h prev b
  exact waiting (q := body) r
    (conditional (atStart i) (invoke h (left q) b)
      (waiting (q := fun u => g u (prior (f u (firstPart (p u)) (x u)))) t
        (invoke (f := f) h (right q) (couple b (couple j (previousNumber t))))))

def select {a b : Layer} (h : Built a) (k : Built b) : Built (choose a b) :=
  fun f p x => conditional (firstAnswer.after p) (h f (tail p) x) (k f (tail p) x)

def getLeft : Built Op.left := fun _ _ x => Instructions.more (left x)
def getRight : Built Op.right := fun _ _ x => Instructions.more (right x)
def missing : Built Op.missing := fun _ _ _ => constant zero

def all : Built increase :=
  select take <| select base <| select step <| select base <|
  select thenDo <| select pair <| select getLeft <| select getRight <|
  select first <| select second <| select branch <| select keep <|
  select fill <| select repeatOn missing

abbrev Stage := EngineType
abbrev First := Kind.both Stage .num

def instruction :=
  all (((use EngineType).extend .num).extend .num)
    ((last Stage .num).extend .num) (last First .num)

def upgrade : Code EngineType EngineType := .keep (.keep instruction.code)

theorem computed (f : Engine) (p x : Count) :
    eval upgrade f p x = increase f p x :=
  instruction.ok ((f,p),x)

end ReasonProblem.Simulate.Build

namespace ReasonProblem.Simulate
open Current Script Instructions

def trial := Attach.iterate (X := Engine) (fun _ _ => zero) (eval Build.upgrade)

theorem initial (p x : Count) : trial zero p x = zero := rfl
private theorem oneMore (f : Layer) (n p x : Count) :
    Attach.iterate (X := Engine) (fun _ _ => zero) f (next n) p x =
      f (Attach.iterate (X := Engine) (fun _ _ => zero) f n) p x := rfl

theorem layer (n p x : Count) : trial (next n) p x = increase (trial n) p x :=
  (oneMore (eval Build.upgrade) n p x).trans (Build.computed (trial n) p x)

def engine : Gives .num EngineType trial :=
  iterateFor (s := .num) (t := EngineType) (step := fun _ => eval Build.upgrade)
    (use .num) (written (.keep (.keep .base)))
    ((written Build.upgrade).after (result _ _))

def evaluate {s : Kind} {n p x : Value s → Count}
    (depth : Makes s n) (c : Makes s p) (v : Makes s x) :
    Makes s (fun u => trial (n u) (p u) (x u)) :=
  Build.invoke (engine.after depth) c v

end ReasonProblem.Simulate
