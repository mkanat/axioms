import ReasonProblem.Interpreter.Spelling

/-! One layer of evaluation. Zero is a pending answer. A completed
answer is marked by one extra pairing, even if its value is zero. -/
namespace ReasonProblem.Simulate
open Current Selection Quantity Arity
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

abbrev Engine := Count → Count → Count
abbrev Layer := Engine → Engine

def waitFor (a : Count) (b : Count → Count) :=
  if isFirst a then zero else b (prior a)

theorem waits (b : Count → Count) : waitFor zero b = zero := rfl
theorem got (a : Count) (b : Count → Count) : waitFor (next a) b = b a := by
  unfold waitFor
  rw [prior_next]
  rfl

namespace Op

def take : Layer := fun _ _ x => next x
def base : Layer := fun _ _ _ => next zero
def step : Layer := fun f p x => waitFor (f p x) (fun a => next (next a))
def skip : Layer := base

def thenDo : Layer := fun f p x =>
  waitFor (f (firstPart p) x) (fun a => f (secondPart p) a)

def pair : Layer := fun f p x =>
  waitFor (f (firstPart p) x) fun a =>
  waitFor (f (secondPart p) x) fun b => next (key a b)

def left : Layer := fun _ _ x => next (firstPart x)
def right : Layer := fun _ _ x => next (secondPart x)

def first : Layer := fun f p x =>
  waitFor (f p x) fun a => next (front false a)

def second : Layer := fun f p x =>
  waitFor (f p x) fun a => next (front true a)

def branch : Layer := fun f p x =>
  waitFor (f (firstPart p) x) fun a =>
    f (if head a then secondPart (secondPart p) else firstPart (secondPart p)) (key x (rest a))

def keep : Layer := fun _ p x => next (key p x)

def fill : Layer := fun f p x =>
  waitFor (f (firstPart p) x) fun c =>
  waitFor (f (secondPart p) x) fun a =>
    f (firstPart c) (key (secondPart c) a)

def repeatOn : Layer := fun f p x =>
  waitFor (f (firstPart p) x) fun i =>
    let q := secondPart p
    if isFirst i then f (firstPart q) x
    else waitFor (f (key Tag.repeatOn (key (literal (prior i)) q)) x) fun a =>
      f (secondPart q) (triple x (prior i) a)

def missing : Layer := fun _ _ _ => zero

end Op

def choose (a b : Layer) : Layer := fun f c x =>
  if head c then a f (rest c) x else b f (rest c) x

theorem choose_here (a b : Layer) (f : Engine) (c x : Count) :
    choose a b f (key zero c) x = a f c x := by
  change (if head (front true c) then a f (rest (front true c)) x
    else b f (rest (front true c)) x) = _
  rw [head_front,rest_front]
  rfl

theorem choose_next (a b : Layer) (f : Engine) (n c x : Count) :
    choose a b f (key (next n) c) x = b f (key n c) x := by
  change (if head (front false (key n c)) then a f (rest (front false (key n c))) x
    else b f (rest (front false (key n c))) x) = _
  rw [head_front,rest_front]
  rfl

def increase : Layer :=
  choose Op.take <| choose Op.base <| choose Op.step <| choose Op.skip <|
  choose Op.thenDo <| choose Op.pair <| choose Op.left <| choose Op.right <|
  choose Op.first <| choose Op.second <| choose Op.branch <| choose Op.keep <|
  choose Op.fill <| choose Op.repeatOn Op.missing

end ReasonProblem.Simulate
