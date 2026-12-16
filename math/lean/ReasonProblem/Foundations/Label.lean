import ReasonProblem.Foundations.Dispatch
import ReasonProblem.Series.Search

/-! Construct a program's label by its clauses. Specializing one input
also transforms the label by a direct program. -/
namespace ReasonProblem.Simulate
open Current Arithmetic Script Selection Instructions Arity
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Label
variable {s : Kind} {a b c : Value s → Count}

def tag (i : Count) (q : Makes s a) : Makes s (fun x => key i (a x)) :=
  couple (value s i) q

def two (i : Count) (p : Makes s a) (q : Makes s b) :
    Makes s (fun x => key i (key (a x) (b x))) := tag i (couple p q)

def three (i : Count) (p : Makes s a) (q : Makes s b) (r : Makes s c) :
    Makes s (fun x => key i (triple (a x) (b x) (c x))) := tag i (couple p (couple q r))

def emit : {j k : Kind} → (p : Code j k) → Makes s (fun _ => write p)
  | _,_,.use => tag Tag.take (value s zero)
  | _,_,.base => tag Tag.base (value s zero)
  | _,_,.step p => tag Tag.step (emit p)
  | _,_,.skip => tag Tag.skip (value s zero)
  | _,_,.thenDo p q => two Tag.thenDo (emit p) (emit q)
  | _,_,.pair p q => two Tag.pair (emit p) (emit q)
  | _,_,.left => tag Tag.left (value s zero)
  | _,_,.right => tag Tag.right (value s zero)
  | _,_,.first p => tag Tag.first (emit p)
  | _,_,.second p => tag Tag.second (emit p)
  | _,_,.branch p q r => three Tag.branch (emit p) (emit q) (emit r)
  | _,_,.keep p => tag Tag.keep (emit p)
  | _,_,.fill p q => two Tag.fill (emit p) (emit q)
  | _,_,.repeatOn p q r => three Tag.repeatOn (emit p) (emit q) (emit r)

def fixFirst {t : Kind} (p : Code Test t) (i : Count) : Code .num t :=
  .thenDo (.pair (.atValue i) .use) p

theorem fixed {t : Kind} (p : Code Test t) (i x : Count) :
    eval (fixFirst p i) x = eval p (i,x) := by
  change eval p (eval (Code.atValue (s := .num) i) x,x) = _
  exact congrArg (fun y : Count => eval p (y,x)) (Code.literal (s := .num) i x)

def special {t : Kind} (p : Code Test t) :
    Makes .num (fun i => write (fixFirst p i)) :=
  let lit : Makes .num (fun x => write (Code.atValue (s := .num) x)) :=
    (Build.literalOf (use .num)).also fun i => (write_literal _ i).symm
  two Tag.thenDo (two Tag.pair lit (emit (Code.use (s := .num)))) (emit p)

end Label
end ReasonProblem.Simulate

namespace ReasonProblem.Thirds.Search
open Current Script Instructions
variable {f : Count → Count}

def onInputs (s : Search) (c : Makes .num f) : Search :=
  ⟨fun i => s.check (f i),s.test.after ((c.extend .num).withOther (last .num .num))⟩

theorem appears_on (s : Search) (c : Makes .num f) (i : Count) :
    (s.onInputs c).Appears i ↔ s.Appears (f i) := Iff.rfl

end ReasonProblem.Thirds.Search
