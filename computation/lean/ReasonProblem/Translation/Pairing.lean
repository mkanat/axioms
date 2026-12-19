import ReasonProblem.Translation.Output
import ReasonProblem.Interpret.Ratio
import ReasonProblem.Finite.Search

/-! Implement the target theory's pairing convention by Collection
arithmetic. Recover the entries by bounded tests, without a square root. -/
namespace ReasonProblem.Interpret.Recursive
open Current Quantity CollectionOrderSyntax Script Instructions Selection

def pack (x y : Count) :=
  if less x y then y *ₙ y +ₙ x else x *ₙ x +ₙ x +ₙ y

theorem pack_eq (x y : Count) :
    standard (pack x y) = Nat.pair (standard x) (standard y) := by
  simp only [pack,Nat.pair,less_iff,lt_numbers,apply_ite standard,standard_plus,standard_times]

def packed {s : Kind} {x y : Value s → Count} (a : Makes s x) (b : Makes s y) :
    Makes s (fun u => pack (x u) (y u)) :=
  conditional (lt a b) (add (multiply b b) a) (add (add (multiply a a) a) b)

def possible (z x : Count) :=
  someBefore (next z) fun y => agrees (pack x y) z

def firstPart (z : Count) := Selection.find (next z) (possible z)
def lastPart (z : Count) :=
  Selection.find (next z) fun y => agrees (pack (firstPart z) y) z

def fstCode : Makes .num firstPart :=
  search (s := .num) (p := possible) (more (use .num))
    (anyBefore (s := .both .num .num) (p := fun x y => agrees (pack x.2 y) x.1)
      (more (previous .num .num)) (eq (packed ((last .num .num).extend .num) (last _ .num))
        ((previous .num .num).extend .num)))

def sndCode : Makes .num lastPart :=
  search (s := .num) (p := fun z i => agrees (pack (firstPart z) i) z) (more (use .num))
    (eq (packed (fstCode.extend .num) (last .num .num)) (previous _ _))

theorem unpack (z : Count) :
    standard (firstPart z) = (standard z).unpair.1 ∧
    standard (lastPart z) = (standard z).unpair.2 := by
  let x := standard.symm (standard z).unpair.1
  let y := standard.symm (standard z).unpair.2
  have lx : x <ₙ next z := lt_next.mpr ((le_numbers _ _).mpr
    ((standard.apply_symm_apply _).trans_le (Nat.unpair_left_le _)))
  have ly : y <ₙ next z := lt_next.mpr ((le_numbers _ _).mpr
    ((standard.apply_symm_apply _).trans_le (Nat.unpair_right_le _)))
  have w : pack x y = z := standard.injective (by simp [pack_eq,x,y])
  have p : possible z x = true := (some_iff _ _).mpr ⟨y,ly,(agrees_iff _ _).mpr w⟩
  have h : possible z (firstPart z) = true := (found _ _ ⟨x,lx,p⟩).2
  have a := (some_iff _ _).mp h
  have r : pack (firstPart z) (lastPart z) = z :=
    (agrees_iff _ _).mp (found _ _ a).2
  have g := congrArg standard r
  rw [pack_eq] at g
  exact Nat.pair_eq_pair.mp (g.trans (Nat.pair_unpair _).symm)

end ReasonProblem.Interpret.Recursive
