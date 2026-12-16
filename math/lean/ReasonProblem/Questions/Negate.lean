import ReasonProblem.Questions.Transform

/-! Translation of two-sorted formulas to stable conclusions.
This is a syntactic operation on a finite expression. Equality
and application are the only nonconstant atoms. -/
namespace ReasonProblem.Questions
open Current Arithmetic Written Script Selection
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

variable {V W X Y : Type}

namespace Form

def twice (a : Form V W) := a.deny.deny

def negative : {V W : Type} → Form V W → Form V W
  | _,_,.empty => .empty
  | _,_,.eq x y => (.eq x y : Form _ _).twice
  | _,_,.test j x => (.test j x : Form _ _).twice
  | _,_,.both a b => .both a.negative b.negative
  | _,_,.either a b => (.either a.negative b.negative : Form _ _).twice
  | _,_,.give a b => .give a.negative b.negative
  | _,_,.all a => .all a.negative
  | _,_,.witness a => (.witness a.negative : Form _ _).twice
  | _,_,.every a => .every a.negative
  | _,_,.someQ a => (.someQ a.negative : Form _ _).twice

theorem stays (a : Form V W) (h : a.numerical) : a.negative.numerical := by
  induction a with
  | empty => exact trivial
  | eq | test => exact ⟨⟨trivial,trivial⟩,trivial⟩
  | both _ _ u v | give _ _ u v => exact ⟨u h.1,v h.2⟩
  | either _ _ u v => exact ⟨⟨⟨u h.1,v h.2⟩,trivial⟩,trivial⟩
  | all _ u => exact u h
  | witness _ u => exact ⟨⟨u h,trivial⟩,trivial⟩
  | every | someQ => exact False.elim h

theorem commutes (a : Form V W) (σ : V → Expr X) (τ : W → Y) :
    (a.sub σ τ).negative = a.negative.sub σ τ := by
  induction a generalizing X Y with
  | empty | eq | test => rfl
  | both _ _ u v => exact congrArg₂ both (u _ _) (v _ _)
  | either _ _ u v => exact congrArg twice (congrArg₂ either (u _ _) (v _ _))
  | give _ _ u v => exact congrArg₂ give (u _ _) (v _ _)
  | all _ u => exact congrArg all (u _ _)
  | witness _ u => exact congrArg twice (congrArg witness (u _ _))
  | every _ u => exact congrArg every (u _ _)
  | someQ _ u => exact congrArg twice (congrArg someQ (u _ _))

theorem negative_weaken (a : Form V W) : a.weaken.negative = a.negative.weaken :=
  commutes _ _ _
theorem negative_raise (a : Form V W) : a.raise.negative = a.negative.raise :=
  commutes _ _ _
theorem negative_put (a : Form (Option V) W) (x : Expr V) :
    (a.put x).negative = a.negative.put x := commutes _ _ _
theorem negative_supply (a : Form V (Option W)) (j : W) :
    (a.supply j).negative = a.negative.supply j := commutes _ _ _
theorem negative_following (a : Form (Option V) W) : a.following.negative = a.negative.following :=
  commutes _ _ _

end Form

open Form
namespace Proof
abbrev Derives := Proof .direct (V := V) (W := W)
abbrev Stable (a : Form V W) := Derives a.twice a
variable {h a b c : Form V W}

def enter (p : Derives h a) : Derives h a.twice :=
  .assumeThat (.applyTo (.right .given) (.pass (.left .given) p))

def push (p : Derives a b) (q : Derives h a.twice) : Derives h b.twice :=
  .assumeThat (.applyTo (.pass (.left .given) q)
    (.assumeThat (.applyTo (.right (.left .given)) (.pass (.right .given) p))))

def absorb (p : Derives h a.twice) (q : Derives (.both h a) b) (g : Stable b) :
    Derives h b :=
  .pass (.assumeThat (.applyTo (.pass (.left .given) p)
    (.assumeThat (.applyTo (.right (.left .given))
      (.pass (.pair (.left (.left .given)) (.right .given)) q))))) g

def collapse (a : Form V W) : Stable a.twice :=
  .assumeThat (.applyTo (.left .given)
    (.assumeThat (.applyTo (.right .given) (.right (.left .given)))))

def stable : {V W : Type} → (a : Form V W) → Stable a.negative
  | _,_,.empty => .applyTo .given (.assumeThat (.right .given))
  | _,_,.eq _ _ => collapse _
  | _,_,.test _ _ => collapse _
  | _,_,.both a b => .pair (.pass (push (.left .given) .given) (stable a))
    (.pass (push (.right .given) .given) (stable b))
  | _,_,.either _ _ => collapse _
  | _,_,.give _ b => .assumeThat (absorb (.left .given)
    (.applyTo (.right .given) (.right (.left .given))) (stable b))
  | _,_,.all a => .generalize (.pass (push (a := weaken (.all a.negative))
      (.fresh (p := a.negative) .given) .given) (stable a))
  | _,_,.witness _ => collapse _
  | _,_,.every a => .arbitrary (.pass (push (a := raise (.every a.negative))
      (.freshQ (p := a.negative) .given) .given) (stable a))
  | _,_,.someQ _ => collapse _

end Proof
end ReasonProblem.Questions
