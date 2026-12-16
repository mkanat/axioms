import ReasonProblem.Rules.Quantify

/-! Two slots in a numerical environment, and two kinds of slot in
a formula. Every lookup below is itself a program. -/
namespace ReasonProblem.Arity
open Current Quantity CollectionOrderSyntax Selection Script Observe Instructions BinaryRule Written
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

def possible (z x : Count) := someBefore z (fun y => agrees (key x y) z)
def firstPart (z : Count) := Selection.find z (possible z)
def secondPart (z : Count) := Selection.find z (fun y => agrees (key (firstPart z) y) z)

theorem firstPart_key (x y : Count) : firstPart (key x y) = x := by
  let z := key x y
  have h : possible z x = true :=
    (some_iff _ _).mpr ⟨y,key_right y x,(agrees_iff _ _).mpr rfl⟩
  have k : possible z (firstPart z) = true := (found _ _ ⟨x,key_left y x,h⟩).2
  obtain ⟨i,_,e⟩ := (some_iff _ _).mp k
  exact (key_unique _ _ x y ((agrees_iff _ _).mp e)).1

theorem secondPart_key (x y : Count) : secondPart (key x y) = y := by
  let z := key x y
  have h : agrees (key (firstPart z) y) z = true :=
    (agrees_iff _ _).mpr (congrArg (fun i => key i y) (firstPart_key x y))
  have k : agrees (key (firstPart z) (secondPart z)) z = true :=
    (found (fun i => agrees (key (firstPart z) i) z) z ⟨y,key_right y x,h⟩).2
  exact (key_unique _ _ x y ((agrees_iff _ _).mp k)).2

def firstProgram : Makes .num firstPart :=
  search (s := .num) (p := possible) (use .num)
    (anyBefore (s := .both .num .num) (p := fun x y => agrees (key x.2 y) x.1)
      (previous .num .num) (eq (couple ((last .num .num).extend .num) (last _ .num))
        ((previous .num .num).extend .num)))

def secondProgram : Makes .num secondPart :=
  search (s := .num) (p := fun z i => agrees (key (firstPart z) i) z) (use .num)
    (eq (couple (firstProgram.extend .num) (last .num .num)) (previous _ _))

variable {V S : Type}
abbrev Slots (V : Type) := V → Code .num .num
abbrev Has (a : Slots V) (n : Count) (r : V → Count) := ∀ i, eval (a i) n = r i
abbrev Matches (b : Slots S) (f : Count → Count) (w : S → Count → Count) :=
  ∀ i x, f (eval (b i) x) = w i x

def extend (a : Slots V) : Slots (Option V) :=
  bind (fun i => .thenDo firstProgram.code (a i)) secondProgram.code

def side (b : Bool) : Makes .num (front b) :=
  push (givenAnswer _ b) (use _)

def interleave (a : Slots S) : Slots (Option S) :=
  bind (fun i => .thenDo (a i) (side false).code) (side true).code

theorem extend_at {a : Slots V} {n : Count} {r : V → Count} (h : Has a n r) (x : Count) :
    Has (extend a) (key n x) (bind r x) := by
  intro i
  cases i with
  | none => exact (secondProgram.ok _).trans (secondPart_key _ _)
  | some i => exact (congrArg (eval (a i))
      ((firstProgram.ok _).trans (firstPart_key _ _))).trans (h i)

theorem interleave_at {a : Slots S} {f : Count → Count} {w : S → Count → Count}
    (h : Matches a f w) (g : Count → Count) :
    Matches (interleave a) (weave f g) (bind w g) := by
  intro i x
  cases i with
  | none => exact (congrArg (weave f g) ((side true).ok x)).trans (weave_yes _ _ _)
  | some i =>
    exact (congrArg (weave f g) ((side false).ok (eval (a i) x))).trans
      ((weave_no _ _ _).trans (h i x))

def number (a : Slots V) (x : Expr V) : Task := .thenDo .left (x.write a)

def probe (a : Slots V) (b : Slots S) (x : Expr V) (i : S) : Task :=
  .fill .right (.thenDo (number a x) (b i))

def same (a : Slots V) (x y : Expr V) : Task :=
  (numeral (eq (written (number a x)) (written (number a y)))).code

theorem same_at {a : Slots V} {n : Count} {r : V → Count} (h : Has a n r)
    (x y : Expr V) (f : Count → Count) :
    atInput (same a x y) n f = one ↔ x.read r = y.read r := by
  have g : atInput (same a x y) n f =
      BinaryRule.number (agrees (eval (x.write a) n) (eval (y.write a) n)) :=
    (numeral (eq (written (number a x)) (written (number a y)))).ok (n,f)
  rw [g,Expr.computes h,Expr.computes h]
  exact (number_eq _).trans (agrees_iff _ _)

end ReasonProblem.Arity
