import ReasonProblem.Interpreter.Program
import ReasonProblem.Interpreter.Return

/-! Resolve the initial instruction and leave all recursive work
to the previous layer. -/
namespace ReasonProblem.Simulate
open Current Selection Arity Script
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

def Evaluates (p x y : Count) := Returns (fun n => trial n p x) y

def Handles (a : Layer) (p x y : Count) := Returns (fun n => a (trial n) p x) y

variable {a b : Layer} {p x y i : Count}

theorem dispatch (h : Handles increase p x y) : Evaluates p x y :=
  Returns.delay (initial _ _) (Returns.change h fun _ => layer _ _ _)

theorem here (b : Layer) (h : Handles a p x y) : Handles (choose a b) (key zero p) x y :=
  Returns.change h fun _ => choose_here _ _ _ _ _

theorem later (a : Layer) (h : Handles b (key i p) x y) :
    Handles (choose a b) (key (next i) p) x y :=
  Returns.change h fun _ => choose_next _ _ _ _ _ _

namespace Decode

theorem take (h : Handles Op.take p x y) : Evaluates (key Tag.take p) x y :=
  dispatch <| here _ h

theorem base (h : Handles Op.base p x y) : Evaluates (key Tag.base p) x y :=
  dispatch <| later Op.take <| here _ h

theorem step (h : Handles Op.step p x y) : Evaluates (key Tag.step p) x y :=
  dispatch <| later Op.take <| later Op.base <| here _ h

theorem skip (h : Handles Op.skip p x y) : Evaluates (key Tag.skip p) x y :=
  dispatch <| later Op.take <| later Op.base <| later Op.step <| here _ h

theorem thenDo (h : Handles Op.thenDo p x y) : Evaluates (key Tag.thenDo p) x y :=
  dispatch <| later Op.take <| later Op.base <| later Op.step <|
    later Op.skip <| here _ h

theorem pair (h : Handles Op.pair p x y) : Evaluates (key Tag.pair p) x y :=
  dispatch <| later Op.take <| later Op.base <| later Op.step <|
    later Op.skip <| later Op.thenDo <| here _ h

theorem left (h : Handles Op.left p x y) : Evaluates (key Tag.left p) x y :=
  dispatch <| later Op.take <| later Op.base <| later Op.step <|
    later Op.skip <| later Op.thenDo <| later Op.pair <| here _ h

theorem right (h : Handles Op.right p x y) : Evaluates (key Tag.right p) x y :=
  dispatch <| later Op.take <| later Op.base <| later Op.step <|
    later Op.skip <| later Op.thenDo <| later Op.pair <| later Op.left <| here _ h

theorem first (h : Handles Op.first p x y) : Evaluates (key Tag.first p) x y :=
  dispatch <| later Op.take <| later Op.base <| later Op.step <|
    later Op.skip <| later Op.thenDo <| later Op.pair <| later Op.left <|
    later Op.right <| here _ h

theorem second (h : Handles Op.second p x y) : Evaluates (key Tag.second p) x y :=
  dispatch <| later Op.take <| later Op.base <| later Op.step <|
    later Op.skip <| later Op.thenDo <| later Op.pair <| later Op.left <|
    later Op.right <| later Op.first <| here _ h

theorem branch (h : Handles Op.branch p x y) : Evaluates (key Tag.branch p) x y :=
  dispatch <| later Op.take <| later Op.base <| later Op.step <|
    later Op.skip <| later Op.thenDo <| later Op.pair <| later Op.left <|
    later Op.right <| later Op.first <| later Op.second <| here _ h

theorem keep (h : Handles Op.keep p x y) : Evaluates (key Tag.keep p) x y :=
  dispatch <| later Op.take <| later Op.base <| later Op.step <|
    later Op.skip <| later Op.thenDo <| later Op.pair <| later Op.left <|
    later Op.right <| later Op.first <| later Op.second <| later Op.branch <| here _ h

theorem fill (h : Handles Op.fill p x y) : Evaluates (key Tag.fill p) x y :=
  dispatch <| later Op.take <| later Op.base <| later Op.step <|
    later Op.skip <| later Op.thenDo <| later Op.pair <| later Op.left <|
    later Op.right <| later Op.first <| later Op.second <| later Op.branch <|
    later Op.keep <| here _ h

theorem repeatOn (h : Handles Op.repeatOn p x y) : Evaluates (key Tag.repeatOn p) x y :=
  dispatch <| later Op.take <| later Op.base <| later Op.step <|
    later Op.skip <| later Op.thenDo <| later Op.pair <| later Op.left <|
    later Op.right <| later Op.first <| later Op.second <| later Op.branch <|
    later Op.keep <| later Op.fill <| here _ h

end Decode
end ReasonProblem.Simulate
